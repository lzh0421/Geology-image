"""Geology Image — local data figures. Run 'python geofig.py -h' for help."""
import sys

sys.dont_write_bytecode = True
import argparse
import json
import re
from pathlib import Path
import tempfile
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))

from demo_data import KINDS, make_demo
from specio import read_spec, check, file_hash
import paper
from fields import map_view, slices, seismic
from stratigraphy import well, section
from crossplot import scatter
from block import model
import mechanism

PLOTTERS = dict(
    well=well,
    section=section,
    map=map_view,
    slice=slices,
    scatter=scatter,
    model=model,
    seismic=seismic,
    mechanism=mechanism.plot,
)
VERSION = "1.0.0"


def caption(p):
    s, q, T = p.s, p.q, p.T
    if q.get("conceptual"):
        return mechanism.caption(p)
    lines = []
    if s["synthetic"]:
        lines.append(
            T("合成数据，仅用于演示，不能作为观测证据。", "Synthetic example only. These are not observations.")
        )
    else:
        lines.append(T("数据来源为", "Data source is ") + p.name("source"))
    lines.append(p.name("caption"))
    if s.get("datum"):
        lines.append(
            T("深度基准为", "Vertical reference is ")
            + p.name("datum")
            + T("，向下为正。", ". Positive down.")
        )
    if "vertical_exaggeration" in q:
        lines.append(
            T("垂向放大倍数为 ", "Vertical exaggeration is ") + f"{q['vertical_exaggeration']:.2f}×."
        )
    if s["kind"] == "well":
        for t in s["tracks"]:
            lo, hi = t["limits"]
            scale = T("对数", "log") if t.get("scale") == "log" else T("线性", "linear")
            lines.append(f"{p.label(t['name'])} ({t['short']})   {lo}–{hi} {t['unit']}   {scale}")
        lines.append(
            T("曲线在空值及大于下列采样间隔处断开 ", "Curves break at nulls and gaps above ")
            + f"{q['gap_limit']:.5g} {s['unit']}."
        )
        if q.get("isolated_readings"):
            lines.append(
                T(
                    "曲线上孤立的有效读数用同色实心点标出。",
                    "Isolated log readings are shown as solid dots in the track colour.",
                )
            )
        if q.get("marked_null_ranges"):
            for k, ranges in q["marked_null_ranges"].items():
                mnemonic = next(t["short"] for t in s["tracks"] if t["column"] == k)
                lines.append(
                    mnemonic
                    + T(" 标出的长缺测段为 ", " marked null intervals are ")
                    + ", ".join(f"{start:g}–{end:g} {s['unit']}" for start, end in ranges)
                    + T("。", ".")
                )
    if "well_curve" in s:
        curve = s["well_curve"]
        lines.append(
            p.label(curve["name"])
            + " ("
            + curve["short"]
            + ") "
            + T(
                "沿井右侧从左向右增大。井位对应道左缘，曲线道宽仅代表量程。",
                "increases to the right of each well. The left edge ties the well. Track width is a graphical scale.",
            )
        )
    if "crs" in s:
        lines.append(T("坐标参考为", "Grid reference is ") + p.name("crs"))
    if "contour_interval" in q:
        lines.append(
            T("等值距为 ", "Contour interval is ") + str(q["contour_interval"]) + " " + s["unit"] + "."
        )
    if "polarity" in s:
        lines.append(T("极性约定为 ", "Polarity convention is ") + p.name("polarity"))
    if "color_limits" in q:
        lines.append(
            p.unit(p.name("field"), s["unit"])
            + T("的显示范围为 ", " display range is ")
            + " – ".join(f"{v:g}" for v in q["color_limits"])
        )
    if q["kind"] in ("slice", "map", "seismic") and any(q["missing"].values()):
        lines.append(T("浅灰色表示无数据。", "Light grey denotes no data."))
    if q.get("positive_dark"):
        lines.append(T("灰阶中振幅越大越暗。", "Darker tones denote higher amplitudes."))
    if "section_trace" in q or "section_y" in q:
        lines.append(
            T(
                "虚线为剖面位置，圆点为井位。" if s.get("wells") else "虚线为剖面位置。",
                "Dashed line, section trace. Circles, wells."
                if s.get("wells")
                else "Dashes mark the section trace.",
            )
        )
    if s.get("picks"):
        ids = " / ".join(q["panel_labels"])
        lines.append(
            ids
            + T(
                " 依次为未叠加解释线的剖面、同一剖面的解释版。各界面在断层或缺口处分段。",
                " show the unpicked section and its interpretation using identical axes and amplitudes. Picks are segmented at discontinuities.",
            )
        )
        for pick in s["picks"]:
            lines.append(p.label(pick["name"]) + " – " + p.label(pick["basis"]))
    if "reference" in s:
        lines.append(T("切片参照为", "Slice reference is ") + p.name("reference"))
    if "errors" in s:
        lines.append(T("误差棒含义为", "Error bars denote ") + p.label(s["errors"]["meaning"]))
        if "fit" in q:
            lines.append(
                T("误差棒仅用于显示，拟合未按其加权。", "The fit is unweighted. Bars are for display only.")
            )
    if "fit" in q:
        f = q["fit"]
        y = f["response"]
        lines.append(
            f"{y} = {f['slope']:.5g} x {f['intercept']:+.5g}     R² = {f['R2']:.4f}     n = {f['n']}"
        )
        lines.append(
            T(
                "普通最小二乘拟合合并各组。阴影为回归空间条件均值的逐点 95% 置信带。区间依赖独立、同方差及正态误差假设，不用于个体预测。R² 在回归空间计算。",
                "Pooled ordinary least squares. Shading is the pointwise 95% confidence band for the conditional mean in regression space. The interval assumes independent normal errors with constant variance. It is not an individual prediction interval. R² is on the fitted response scale.",
            )
        )
    if q.get("group_marginals"):
        lines.append(
            T("边际直方图按主图分组堆叠，各组使用相同分箱边界。", "Marginal bars stack groups with common bin edges.")
        )
    if "marginal_bins" in q:
        lines.append(
            T("边际柱高或长度表示计数。纵变量分箱所在空间为 ", "Marginal histograms show counts. Vertical bins use ")
            + q["histogram_y_domain"]
            + "."
        )
    return "\n".join(lines) + "\n"


def save_svg(p, out, dpi):
    # Keep haloed labels as genuine text. Matplotlib otherwise outlines text effects.
    marked = []
    for tx in p.f.findobj(paper.Text):
        if tx.get_path_effects():
            marked.append((tx, tx.get_path_effects(), tx.get_gid()))
            tx.set_gid("geo-label-" + str(len(marked)))
            tx.set_path_effects([])
    try:
        p.f.savefig(out, dpi=dpi, metadata={"Date": None, "Creator": "Geology Image"})
        text = out.read_text(encoding="utf8")
        text = re.sub(
            r'(<g id="geo-label-\d+")>',
            r'\1 style="paint-order:stroke fill;stroke:white;stroke-width:1.6;stroke-linejoin:round">',
            text,
        )
        out.write_text(text, encoding="utf8")
    finally:
        for tx, fx, gid in marked:
            tx.set_path_effects(fx)
            tx.set_gid(gid)


def save_pdf(p, out, dpi):
    # Effects normally turn Matplotlib text into outlines. Keep only the white
    # backing as geometry, then draw the live Unicode label once on top.
    from copy import copy

    backups = []
    try:
        for tx in p.f.findobj(paper.Text):
            if not tx.get_path_effects() or not tx.get_visible():
                continue
            backing = copy(tx)
            backing.set_color("white")
            backing.set_zorder(tx.get_zorder() - 0.001)
            (tx.axes if tx.axes is not None else p.f).add_artist(backing)
            backups.append((tx, tx.get_path_effects(), backing))
            tx.set_path_effects([])
        p.f.savefig(out, dpi=dpi, metadata={"Creator": "Geology Image", "CreationDate": None})
    finally:
        for tx, orig, backing in backups:
            tx.set_path_effects(orig)
            backing.remove()


def render(
    path,
    out,
    lang="zh",
    width=None,
    dpi=600,
    formats=("png", "svg", "pdf"),
    profile="research",
    strict=False,
):
    s, d, q = mechanism.create_spec(*path) if isinstance(path, tuple) else read_spec(path)
    check(96 <= dpi <= 1200, "Choose a resolution between 96 and 1200 dpi")
    check(lang in ("zh", "en"), "Use --lang zh or en")
    check(
        bool(formats) and set(formats) <= {"png", "svg", "pdf", "tif"},
        "Choose png, svg, pdf and/or tif",
    )
    check(len(set(formats)) == len(formats), "Repeated formats")
    check(profile in ("research", "nature", "gsa", "cn"), "Unknown text profile")
    if width is None and profile != "research":
        width = {"nature": 183, "gsa": 185, "cn": 180}[profile]
    paper.configure(lang)
    kind = s["kind"]
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    filenames = [kind + "." + ext for ext in (*formats, "caption.txt", "audit.json")]
    for name in filenames:
        if (out / name).exists():
            raise FileExistsError(
                f"Refusing to overwrite {out/name}. Select a new output directory"
            )
    q.update(renderer=VERSION, render_dpi=dpi, profile=profile)
    q["well_ids"] = [s["well"]] if kind == "well" else [u["id"] for u in s.get("wells", [])]
    with tempfile.TemporaryDirectory(dir=out, prefix=".geo-") as tmp:
        temp = Path(tmp)
        try:
            with warnings.catch_warnings(record=True) as warn:
                warnings.simplefilter("always", UserWarning)
                p = PLOTTERS[kind](s, d, q, lang, width)
                fig = p.finish()
                check(
                    q["width_mm"] * q["height_mm"] * (dpi / 25.4) ** 2 < 120e6,
                    "Requested raster is too large",
                )
                for ext in formats:
                    dest = temp / f"{kind}.{ext}"
                    if ext == "svg":
                        save_svg(p, dest, dpi)
                    elif ext == "pdf":
                        save_pdf(p, dest, dpi)
                    elif ext == "tif":
                        fig.savefig(
                            dest, dpi=dpi, format="tiff", pil_kwargs={"compression": "tiff_lzw"}
                        )
                    else:
                        fig.savefig(dest, dpi=dpi, metadata={"Software": "Geology Image"})
                for msg in dict.fromkeys(str(t.message) for t in warn):
                    if "Glyph" in msg or "Missing" in msg or "identical " in msg:
                        raise ValueError(msg)
                    q["warnings"].append(msg)
                if strict:
                    check(not q["warnings"], "Layout review needed: " + " / ".join(q["warnings"]))
                (temp / f"{kind}.caption.txt").write_text(caption(p), encoding="utf-8")
                q["outputs"] = {n: file_hash(temp / n) for n in filenames[:-1]}
                q["review"] = (
                    "inspect"
                    if q["warnings"]
                    else "layout checks clear; review scientific content"
                )
                (temp / filenames[-1]).write_text(
                    json.dumps(q, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf8",
                )
            for name in filenames:
                (temp / name).rename(out / name)
        finally:
            paper.plt.close("all")
    print(f"{kind}   {q['width_mm']} × {q['height_mm']} mm   {q['review']}   {out}")
    return q


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    doctor = sub.add_parser("doctor", help="Report fonts and libraries. No network.")
    doctor.add_argument("--lang", choices=["zh", "en"], default="zh")
    validate = sub.add_parser("check", help="Validate a local CSV and JSON specification")
    validate.add_argument("spec", type=Path)
    for mode in ["demo", "render", "templates", "mechanism"]:
        task = sub.add_parser(mode)
        if mode == "render":
            task.add_argument("spec", type=Path)
        elif mode == "mechanism":
            task.add_argument("--stages", type=int, default=3)
            task.add_argument("--outlet", choices=("left", "right"), default="left")
        else:
            task.add_argument("--kind", nargs="+", choices=KINDS, default=KINDS)
        task.add_argument("--out", type=Path, required=True)
        if mode == "templates":
            task.add_argument(
                "--empty",
                action="store_true",
                help="Create blank schemas without any example values or interpretations",
            )
        if mode != "templates":
            task.add_argument("--lang", choices=["zh", "en"], default="zh")
            task.add_argument("--dpi", type=int, default=600)
            task.add_argument(
                "--profile",
                choices=("research", "nature", "gsa", "cn"),
                default="research",
                help="Final-size typography preset only. Check current venue rules separately",
            )
            task.add_argument(
                "--strict",
                action="store_true",
                help="Stop before export if layout warnings remain",
            )
            task.add_argument(
                "--width-mm", type=float, help="Width of the full figure at final print size"
            )
            task.add_argument(
                "--formats",
                choices=["svg", "png", "pdf", "tif"],
                nargs="+",
                default=["png", "svg", "pdf"],
            )
    args = ap.parse_args()
    if args.action == "doctor":
        import scipy, numpy, PIL

        print(
            json.dumps(
                dict(
                    version=VERSION,
                    python=sys.version.split()[0],
                    numpy=numpy.__version__,
                    scipy=scipy.__version__,
                    matplotlib=paper.mpl.__version__,
                    pillow=PIL.__version__,
                    fonts=paper.fonts(args.lang),
                ),
                ensure_ascii=False,
            )
        )
    elif args.action == "check":
        print(json.dumps(read_spec(args.spec)[2], ensure_ascii=False, indent=2))
    else:
        if args.action == "templates":
            from empty_specs import blanks

            builder = blanks if args.empty else make_demo
            print(*builder(args.out, args.kind), sep="\n")
            return
        if args.action == "mechanism":
            paths = [(args.stages, args.outlet)]
        else:
            paths = (
                [args.spec]
                if args.action == "render"
                else make_demo(args.out / "inputs", args.kind)
            )
        for f in paths:
            render(
                f,
                args.out,
                args.lang,
                args.width_mm,
                args.dpi,
                args.formats,
                args.profile,
                args.strict,
            )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, RuntimeError, TypeError, IndexError) as exc:
        sys.exit(f"Geology Image — {exc}")
