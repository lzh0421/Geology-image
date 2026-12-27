"""Shared page geometry, type, scalable symbols, colours and physical checks."""
import math
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib import colors, ticker, patheffects
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Rectangle
from matplotlib.text import Text

from specio import LITH, check

INK = "#182D38"
SOFT = "#526573"
RULE = "#81939A"
HAIR = "#D5DFE1"
TEAL = "#007574"
RUST = "#BC502F"
COLOURS = [TEAL, RUST, "#384B86", "#A36D00", "#7D4E79", "#566E31"]
MARKS = ["o", "^", "s", "D", "v", "P"]
HALO = [patheffects.withStroke(linewidth=1.6, foreground="#ffffff")]
RELIEF = colors.LinearSegmentedColormap.from_list(
    "basin", ["#FAF6DC", "#F2D28F", "#B0CEAC", "#62B7AA", "#228E98", "#145671", "#102E4C"]
)
SEISMIC = colors.LinearSegmentedColormap.from_list(
    "polar",
    [
        "#133660",
        "#236699",
        "#78AFC9",
        "#D1E4E9",
        "#FBFAF7",
        "#F6DAC1",
        "#E69460",
        "#B4472B",
        "#741D2B",
    ],
    N=257,
)


def fonts(lang):
    names = {f.name for f in fm.fontManager.ttflist}

    def first(opts):
        return next((n for n in opts if n in names), None)

    latin = first(["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"])
    han = first(
        [
            "Noto Sans CJK SC",
            "Microsoft YaHei",
            "Noto Sans SC",
            "Source Han Sans CN",
            "PingFang SC",
            "SimHei",
            "WenQuanYi Zen Hei",
        ]
    )
    if lang == "zh" and not han:
        raise RuntimeError("Install a CJK font such as Noto Sans CJK SC or use --lang en")
    return list(dict.fromkeys(n for n in [latin, han, "DejaVu Sans"] if n))


def configure(lang):
    mpl.rcParams.update(
        {
            "font.family": fonts(lang),
            "font.size": 7.3,
            "axes.labelsize": 7.8,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "legend.fontsize": 7.2,
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "text.color": INK,
            "axes.edgecolor": INK,
            "axes.labelcolor": INK,
            "axes.linewidth": 0.58,
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.major.size": 2.6,
            "ytick.major.size": 2.6,
            "xtick.major.pad": 2.7,
            "ytick.major.pad": 2.7,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "xtick.minor.size": 1.5,
            "ytick.minor.size": 1.5,
            "xtick.minor.width": 0.35,
            "ytick.minor.width": 0.35,
            "lines.solid_capstyle": "round",
            "hatch.linewidth": 0.36,
            "path.simplify": False,
            "mathtext.fontset": "dejavusans",
            "axes.formatter.useoffset": False,
            "svg.hashsalt": "geology-image",
            "legend.frameon": False,
            "savefig.facecolor": "white",
            "text.parse_math": False,
        }
    )


def tidy_num(value):
    return f"{value:g}".replace("-", "−")


def nice_floor(value):
    m = 10 ** math.floor(math.log10(value))
    return max(v * m for v in (1, 2, 2.5, 5) if v * m <= value * (1 + 1e-10))


def nice_ceil(value):
    m = 10 ** math.floor(math.log10(value))
    return min(
        v * m
        for v in (1, 1.5, 2, 2.5, 3, 4, 4.5, 5, 6, 7.5, 8, 9, 10)
        if v * m >= value * (1 - 1e-10)
    )


def scaled_range(values, diverging, limits=None):
    lo = min(float(np.nanmin(a)) for a in values)
    hi = max(float(np.nanmax(a)) for a in values)
    if limits is not None:
        a, b = map(float, limits)
        check(
            a <= lo <= hi <= b and a < b and math.isfinite(a + b),
            "Color limits clip values or are invalid",
        )
        check(
            not diverging or math.isclose(a, -b), "A signed zero-centred scale must be symmetric"
        )
        return a, b
    check(hi > lo, "Constant field. Specify a meaningful fixed range before drawing")
    if diverging:
        v = nice_ceil(max(abs(lo), abs(hi)))
        return -v, v
    step = nice_floor((hi - lo) / 4)
    return math.floor(lo / step) * step, math.ceil(hi / step) * step


def item(name, lang):
    if isinstance(name, dict):
        return name[lang]
    return str(name)


def bed_style(t):
    fc, hatch = LITH[t["lith"]]
    return t.get("color", fc), t.get("hatch", hatch)


def bed_key(t, lang):
    c, h = bed_style(t)
    return Patch(facecolor=c, edgecolor="#54626A", lw=0.47, hatch=h, label=item(t["name"], lang))


class Plate:
    """Layout in nominal millimetres from upper left. Never auto-crop exports."""

    def __init__(self, s, d, q, lang, width, h, w=180):
        self.s, self.d, self.q, self.lang = s, d, q, lang
        self.w, self.h = w, h
        self.reserved = []
        self.profile = q.get("profile", "research")
        self.panels = []
        width = w if width is None else float(width)
        self.factor = width / w
        check(78 <= width <= 300, "Use a width of 78–300 mm")
        self.f = plt.figure(figsize=(w * self.factor / 25.4, h * self.factor / 25.4), dpi=144)
        q.update(
            lang=lang,
            width_mm=round(w * self.factor, 3),
            height_mm=round(h * self.factor, 3),
            fonts=list(mpl.rcParams["font.family"]),
        )
        if self.factor < 0.83:
            q["warnings"].append(
                "Narrow format. Check labels at final size and split crowded panels."
            )
        if s["synthetic"]:
            self.txt(w - 2, h - 2.5, self.T("合成示例", "SYNTHETIC"), size=6.1, color=SOFT, ha="right")

    def T(self, zh, en):
        return zh if self.lang == "zh" else en

    def label(self, t):
        return item(t, self.lang)

    def name(self, k):
        return self.label(self.s[k])

    def unit(self, title, unit):
        return title if unit in ("", "1") else f"{title} ({unit})"

    def box(self, x, y, w, h, **kwargs):
        return self.f.add_axes(
            [x / self.w, 1 - (y + h) / self.h, w / self.w, h / self.h], **kwargs
        )

    def txt(self, x, y, txt, size=7.3, ha="center", va="center", **kwargs):
        return self.f.text(x / self.w, 1 - y / self.h, txt, ha=ha, va=va, fontsize=size, **kwargs)

    def panel(self, x, y, i):
        self.panels.append(self.txt(x, y, chr(97 + i), ha="left", size=8.7, weight="bold"))

    def rule(self, x0, y0, x1, y1, c=RULE, lw=0.5, **kwargs):
        self.f.add_artist(
            Line2D(
                [x0 / self.w, x1 / self.w],
                [1 - y0 / self.h, 1 - y1 / self.h],
                color=c,
                lw=lw,
                transform=self.f.transFigure,
                **kwargs,
            )
        )

    def legend(self, handles, y, cols=None, x=None, **kwargs):
        if handles:
            return self.f.legend(
                handles=handles,
                ncol=cols or len(handles),
                loc="center",
                bbox_to_anchor=((x or self.w / 2) / self.w, 1 - y / self.h),
                borderaxespad=0,
                borderpad=0,
                handlelength=1.65,
                handletextpad=0.5,
                columnspacing=1.55,
                **kwargs,
            )

    def cbar(self, im, x, y, w, h, label, ticks=None, orient="vertical"):
        axis = self.box(x, y, w, h)
        bar = self.f.colorbar(im, cax=axis, orientation=orient, ticks=ticks)
        bar.set_label(label, labelpad=4.1)
        bar.outline.set_linewidth(0.42)
        bar.ax.tick_params(labelsize=6.8, length=2.1, pad=2)
        if bar.solids is not None:
            bar.solids.set_rasterized(False)
            bar.solids.set_edgecolor("face")
        return bar

    def reserve(self, axis, x, y, radius_pt, description):
        self.reserved.append((axis, x, y, radius_pt, description))

    def finish(self):
        self.f.canvas.draw()
        if self.profile in ("nature", "gsa", "cn"):
            # Apply publication-scale typography to all labels, ticks and legends.
            for tx in self.f.findobj(Text):
                if tx in self.panels:
                    tx.set_fontsize({"nature": 8, "gsa": 13, "cn": 9}[self.profile])
                    if self.profile == "gsa":
                        tx.set_text(tx.get_text().upper())
                elif self.profile == "nature":
                    tx.set_fontsize(min(7, max(5, 0.93 * tx.get_fontsize())))
                    tx.set_color("black")
                else:
                    tx.set_fontsize(
                        min(12, max(7.5 if self.profile == "cn" else 7, tx.get_fontsize()))
                    )
            if self.profile == "nature":
                for legend in self.f.legends:
                    for t in legend.get_texts():
                        t.set_color("black")
            self.f.canvas.draw()
        self.q["panel_labels"] = [t.get_text() for t in self.panels]
        self.q["panel_font_pt"] = [t.get_fontsize() for t in self.panels]
        r = self.f.canvas.get_renderer()
        border = self.f.bbox
        clipped = []
        entries = []
        sizes = []
        for tx in self.f.findobj(Text):
            if not tx.get_visible() or not tx.get_text().strip() or tx.get_alpha() == 0:
                continue
            if tx.axes is not None and not tx.axes.get_visible():
                continue
            if any(
                tx in [t.label1, t.label2]
                and not (
                    min(axis.get_view_interval()) - 1e-8
                    <= t.get_loc()
                    <= max(axis.get_view_interval()) + 1e-8
                )
                for ax in self.f.axes
                for axis in (ax.xaxis, ax.yaxis)
                for t in axis.majorTicks + axis.minorTicks
            ):
                continue
            b = tx.get_window_extent(renderer=r)
            if b.width < 1 or b.height < 1:
                continue
            entries.append((tx.get_text(), b))
            if tx not in self.panels:
                sizes.append(tx.get_fontsize())
            if b.x0 < -0.9 or b.y0 < -0.9 or b.x1 > border.x1 + 0.9 or b.y1 > border.y1 + 0.9:
                clipped.append(tx.get_text())
        overlaps = []
        for i, (t, a) in enumerate(entries):
            for u, b in entries[i + 1 :]:
                x = max(0, min(a.x1, b.x1) - max(a.x0, b.x0))
                y = max(0, min(a.y1, b.y1) - max(a.y0, b.y0))
                if (x * y) > 0.15 * min(a.width * a.height, b.width * b.height):
                    overlaps.append([t, u])
        conflicts = []
        for axis, x, y, radius, what in self.reserved:
            px, py = axis.transData.transform((x, y))
            for txt, b in entries:
                dx = max(b.x0 - px, px - b.x1, 0)
                dy = max(b.y0 - py, py - b.y1, 0)
                if dx * dx + dy * dy < (radius * self.f.dpi / 72) ** 2:
                    conflicts.append([what, txt])
        self.q["symbol_conflicts"] = conflicts
        if conflicts:
            self.q["warnings"].append("Text may obscure a symbol.")
        self.q.update(
            min_font_pt=round(min(sizes), 2) if sizes else None,
            max_font_pt=round(max(sizes), 2) if sizes else None,
            overflow=clipped,
            label_overlap_candidates=overlaps,
        )
        if clipped:
            self.q["warnings"].append("Text outside page. Reflow before submission.")
        if overlaps:
            self.q["warnings"].append("Inspect candidate label overlaps at publication size.")
        return self.f
