"""One depth reference per well; no horizon joins across faults."""
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib import ticker

from paper import Plate, INK, SOFT, HAIR, RULE, RUST, HALO, bed_key, bed_style, tidy_num, nice_ceil
from specio import blocks


def well(s, d, q, lang, width):
    p = Plate(s, d, q, lang, width, 148)
    curves = s["tracks"]
    beds = s.get("beds", [])
    left = 18.0
    top = 19.0
    bottom = 139.0
    right = 177.5
    depth = d["depth"]
    z0 = min(float(depth.min()), min((t["top"] for t in beds), default=np.inf))
    z1 = max(float(depth.max()), max((t["base"] for t in beds), default=-np.inf))
    step = s.get("depth_step", nice_ceil((z1 - z0) / 10))
    ticks = np.arange(np.ceil(z0 / step), np.floor(z1 / step) + 1) * step
    if beds:
        p.txt(left + 1.4, 5.2, s["well"], size=8.8, weight="bold", ha="left")
    lw = 31 if beds else 0
    cw = (right - left - lw) / len(curves)
    p.rule(left, 1.8, right, 1.8, INK, 0.7)
    p.rule(left, top, right, top, INK, 0.65)
    p.rule(left, bottom, right, bottom, INK, 0.7)
    p.rule(left, 1.8, left, bottom, INK)
    p.rule(right, 1.8, right, bottom, INK)
    x = left
    axes = []
    if beds:
        p.txt(left + 1.5, 12.8, p.T("层段  /  岩性", "Unit  /  Lithology"), size=7, ha="left")
        ax = p.box(x, top, lw, bottom - top)
        axes.append(ax)
        ax.set_xlim(0, 1)
        ax.set_xticks([])
        for i, bed in enumerate(beds):
            face, hat = bed_style(bed)
            a, b = bed["top"], bed["base"]
            ax.add_patch(Rectangle((0, a), 1, b - a, facecolor=face, edgecolor="none", alpha=0.34))
            ax.add_patch(
                Rectangle(
                    (0.62, a), 0.38, b - a, facecolor=face, edgecolor="#4E5F62", lw=0.5, hatch=hat
                )
            )
            ax.axhline(a, color=SOFT, lw=0.48)
            ax.axhline(b, color=SOFT, lw=0.48)
            if (b - a) / (z1 - z0) * (bottom - top) >= 4:
                name = p.label(bed["name"])
                if lang == "en" and len(name) > 11:
                    name = name.replace(" ", "\n", 1)
                ax.text(0.31, (a + b) / 2, name, ha="center", va="center", fontsize=6.8)
            else:
                q["warnings"].append(f"Thin bed {i+1}: name in specification only")
        x += lw
    else:
        p.txt(18, 144.0, s["well"], ha="left", size=7.5, weight="bold")
    gaps = np.where(np.diff(depth) > q["gap_limit"])[0] + 1
    q["track_segments"] = {}
    key = []
    for i, t in enumerate(curves):
        a = p.box(x, top, cw, bottom - top)
        axes.append(a)
        color = t.get("color", INK)
        lo, hi = t["limits"]
        log = t.get("scale") == "log"
        if log:
            a.set_xscale("log")
        a.set_xlim(lo, hi)
        a.set_xticks([])
        a.xaxis.set_minor_locator(ticker.NullLocator())
        p.rule(x, 1.8, x, bottom, SOFT, 0.48)
        p.txt(x + cw / 2, 5.2, p.label(t["name"]), size=7.3, weight="bold", color=color)
        head = p.unit(t["short"], t["unit"]) + ("   log₁₀" if log else "")
        p.txt(x + cw / 2, 10.0, head, size=6.9, color=SOFT)
        p.rule(x + 1.7, 13.45, x + cw - 1.7, 13.45, color, 1.05)
        vals = np.geomspace(lo, hi, 5) if log else np.linspace(lo, hi, 5)
        if log:
            lines = [
                10**n
                for n in range(int(np.floor(np.log10(lo))), int(np.ceil(np.log10(hi))) + 1)
                if lo < 10**n < hi
            ]
            for v in lines:
                a.axvline(v, color=HAIR, lw=0.5, zorder=0)
                u = np.log(v / lo) / np.log(hi / lo)
                if 0.23 < u < 0.77:
                    p.txt(x + cw * u, 16.25, tidy_num(v), size=6.15, color=SOFT)
        else:
            for v in vals[1:-1]:
                a.axvline(v, color=HAIR, lw=0.4, zorder=0)
            p.txt(x + cw / 2, 16.25, tidy_num((lo + hi) / 2), size=6.3, color=SOFT)
        p.txt(x + 1.2, 16.25, tidy_num(lo), ha="left", size=6.4)
        p.txt(x + cw - 1.2, 16.25, tidy_num(hi), ha="right", size=6.4)
        for z in ticks:
            a.axhline(z, color=HAIR, lw=0.38, zorder=0)
        for bed in beds[1:]:
            a.axhline(bed["top"], color=RULE, lw=0.50, ls=(0, (3, 2)), zorder=1)
        vals = d[t["column"]]
        pieces = 0
        for xx, yy in zip(np.split(vals, gaps), np.split(depth, gaps)):
            valid = np.isfinite(xx)
            runs = np.diff(np.r_[0, valid.astype(int), 0])
            starts, stops = np.flatnonzero(runs == 1), np.flatnonzero(runs == -1)
            pieces += len(starts)
            a.plot(xx, yy, c=color, lw=0.66, zorder=3)
            # A one-sample segment has no line. Preserve it as a dot at its true value.
            alone = starts[stops - starts == 1]
            if len(alone):
                a.plot(
                    xx[alone],
                    yy[alone],
                    marker="o",
                    ms=2.2,
                    mec="none",
                    color=color,
                    ls="none",
                    zorder=4,
                )
                q.setdefault("isolated_readings", {}).setdefault(t["column"], []).extend(
                    yy[alone].tolist()
                )
            # Label long, explicit null runs only. Never infer missing values across
            # a depth jump, draw across observations, or hide a separate sample.
            absent = np.diff(np.r_[0, (~valid).astype(int), 0])
            for start, end in zip(np.flatnonzero(absent == 1), np.flatnonzero(absent == -1)):
                za, zb = float(yy[start]), float(yy[end - 1])
                if end - start < 3 or (zb - za) * (bottom - top) * p.factor / (z1 - z0) < 12:
                    continue
                if any(za <= point[0] <= zb for point in t.get("samples", {}).get("values", [])):
                    continue
                a.text(
                    0.5,
                    (za + zb) / 2,
                    p.T("无读数", "No readings"),
                    ha="center",
                    va="center",
                    transform=a.get_yaxis_transform(),
                    fontsize=6.5,
                    color=SOFT,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
                    zorder=2,
                )
                q.setdefault("marked_null_ranges", {}).setdefault(t["column"], []).append([za, zb])
        q["track_segments"][t["column"]] = pieces
        if "samples" in t:
            arr = np.asarray(t["samples"]["values"])
            a.scatter(
                arr[:, 1],
                arr[:, 0],
                s=10.8,
                marker="o",
                facecolors="white",
                edgecolors=INK,
                linewidth=0.72,
                zorder=5,
            )
            key.append(
                Line2D(
                    [0],
                    [0],
                    lw=0,
                    marker="o",
                    markersize=3.3,
                    mfc="white",
                    mec=INK,
                    label=p.label(t["samples"]["name"]),
                )
            )
        x += cw
    for i, a in enumerate(axes):
        a.set_ylim(z1, z0)
        a.set_yticks(ticks)
        a.tick_params(axis="y", left=(i == 0), labelleft=(i == 0))
        for sp in a.spines.values():
            sp.set_visible(False)
    axes[0].set_ylabel(p.unit(p.name("datum"), s["unit"]), labelpad=3.2)
    if len(beds) > 1:
        key.insert(
            0,
            Line2D([0], [0], lw=0.6, color=RULE, ls=(0, (3, 2)), label=p.T("层界线", "Bed boundary")),
        )
    p.legend(key, 144.0, fontsize=6.8)
    q.update(
        depth_limits=[z0, z1],
        depth_increases_down=True,
        track_scales=[t.get("scale", "linear") for t in curves],
    )
    return p


def section(s, d, q, lang, width):
    units = blocks(s, d)
    names = s["layers"]
    wells = s.get("wells", [])
    p = Plate(s, d, q, lang, width, 100)
    left, top, w, h = 18, 11, 158, 65
    a = p.box(left, top, w, h)
    x0, x1 = d["x"].min(), d["x"].max()
    z0 = min(u[2].min() for u in units)
    z1 = max(u[2].max() for u in units)
    step = ticker.MaxNLocator(nbins=8, steps=[1, 2, 2.5, 5, 10]).tick_values(z0, z1)
    step = float(step[1] - step[0])
    zmin = np.floor((z0 - 0.03 * (z1 - z0)) / step) * step
    zmax = np.ceil((z1 + 0.015 * (z1 - z0)) / step) * step
    ve = (h / w) * (x1 - x0) * 1000 / (zmax - zmin)
    q.update(
        vertical_exaggeration=round(float(ve), 4),
        depth_increases_down=True,
        section_limits=[float(x0), float(x1), float(zmin), float(zmax)],
    )
    a.set(xlim=(x0, x1), ylim=(zmax, zmin))
    a.yaxis.set_major_locator(ticker.MultipleLocator(step))
    a.xaxis.set_major_locator(ticker.MaxNLocator(10))
    a.set_ylabel(p.unit(p.name("datum"), "m"))
    a.set_xlabel(p.T("沿线距离 (km)", "Distance along section (km)"))
    a.grid(axis="y", color=HAIR, lw=0.4, zorder=0)
    a.set_axisbelow(True)
    for x, y, z in units:
        for i, t in enumerate(names):
            fc, hat = bed_style(t)
            a.fill_between(
                x, z[i], z[i + 1], facecolor=fc, edgecolor="#566871", lw=0.37, hatch=hat, zorder=2
            )
        for line in z:
            a.plot(x, line, color="#354C55", lw=0.52, zorder=3)
    legend = []
    for i, t in enumerate(names):
        matches = [u for u in names if bed_style(u) == bed_style(t)]
        if t is not matches[0]:
            continue
        key = bed_key(t, lang)
        if len(matches) > 1:
            key.set_label(p.T("、", " / ").join(p.label(u["name"]) for u in matches))
        legend.append(key)
    ends = s.get("ends", ["", ""])
    dirs = s.get("directions", ["", ""])
    for j, (xx, ha) in enumerate(((left, "left"), (left + w, "right"))):
        p.txt(
            xx,
            6.1,
            ("  ".join(t for t in (ends[j], dirs[j]) if t)),
            ha=ha,
            weight="bold",
            size=8.2,
        )
    track = s.get("well_curve", {})
    for pos in wells:
        xx = pos["x"]
        x, y, z = next(u for u in units if u[0][0] <= xx <= u[0][-1])
        lo = np.interp(xx, x, z[-1])
        if pos["id"] in track.get("series", {}):
            # Curve width is a graphical track scale. Its left edge ties the well location.
            cols = np.array(track["series"][pos["id"]])
            left_edge, right_edge = track["limits"]
            available = min([x1] + [wi["x"] for wi in wells if wi["x"] > xx] + [float(x[-1])]) - xx
            width = min((x1 - x0) * 6.5 / w, 0.80 * available)
            if width * w / (x1 - x0) < 3:
                q["warnings"].append("Well trace too narrow. Split the section.")
            a.add_patch(
                Rectangle(
                    (xx, cols[0, 0]),
                    width,
                    cols[-1, 0] - cols[0, 0],
                    facecolor="white",
                    ec=SOFT,
                    lw=0.37,
                    alpha=0.75,
                    zorder=3.15,
                )
            )
            for part in np.split(
                cols, np.flatnonzero(np.diff(cols[:, 0]) > track["gap_limit"]) + 1
            ):
                val = (part[:, 1] - left_edge) / (right_edge - left_edge)
                a.plot(xx + width * val, part[:, 0], color="#125D55", lw=0.44, zorder=4)
            q.setdefault("track_width_mm", {})[pos["id"]] = round(
                width * w * p.factor / (x1 - x0), 3
            )
        a.plot([xx, xx], [zmin, lo], color="white", lw=2.1, zorder=4)
        a.plot([xx, xx], [zmin, lo], color=INK, lw=0.86, zorder=5)
        a.plot(xx, zmin, marker="v", markersize=3.8, clip_on=False, color=INK, zorder=7)
        p.txt(left + w * (xx - x0) / (x1 - x0), 6.3, pos["id"], size=7.1, weight="bold")
    nf = 0
    for u, v in zip(units, units[1:]):
        if u[0][-1] != v[0][0]:
            continue
        xx = u[0][-1]
        lo = min(u[2][0, -1], v[2][0, 0])
        hi = max(u[2][-1, -1], v[2][-1, 0])
        a.plot([xx, xx], [lo, hi], lw=1.5, color=RUST, zorder=5)
        label = s["faults"][nf] if s.get("faults") else s["fault"]
        a.text(
            xx,
            lo - 0.025 * (zmax - zmin),
            label,
            ha="center",
            va="bottom",
            color=RUST,
            fontsize=7.3,
            weight="bold",
            path_effects=HALO,
        )
        nf += 1
    if nf:
        legend.append(Line2D([0], [0], lw=1.5, color=RUST, label=p.T("断层", "Fault")))
    if track:
        lo, hi = track["limits"]
        name = f"{track['short']}  {lo:g}–{hi:g} {track['unit']}"
        legend.append(Line2D([0], [0], lw=0.85, color="#125D55", label=name))
    p.legend(legend, 93, cols=min(6, len(legend)), fontsize=6.85)
    q["fault_count"] = nf
    p.txt(left + w, 84.7, p.T("垂向放大 ", "VE ") + f"{ve:.1f}×", ha="right", size=6.8, color=SOFT)
    return p
