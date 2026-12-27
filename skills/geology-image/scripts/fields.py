"""Metric plan views and explicitly calibrated time/depth sections."""
import math
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from matplotlib import ticker
from paper import Plate, INK, SOFT, RUST, HALO, RELIEF, SEISMIC, nice_floor, scaled_range, tidy_num
from specio import grid, check


def axis_names(p):
    if p.s["north_up"]:
        return p.T("东向距离 (km)", "Easting (km)"), p.T("北向距离 (km)", "Northing (km)")
    return "x (km)", "y (km)"


def north(a, at=(0.94, 0.83)):
    x, y = at
    a.text(
        x,
        y + 0.093,
        "N",
        transform=a.transAxes,
        va="bottom",
        ha="center",
        size=7.1,
        weight="bold",
        path_effects=HALO,
        zorder=10,
    )
    for s, c in [(-1, INK), (1, "white")]:
        a.add_patch(
            Polygon(
                [[x, y + 0.078], [x + 0.013 * s, y], [x, y + 0.02]],
                facecolor=c,
                edgecolor=INK,
                lw=0.55,
                transform=a.transAxes,
                zorder=9,
            )
        )


def scale_bar(a, p, x, y):
    dx, dy = np.ptp(x), np.ptp(y)
    size = nice_floor(dx * 0.235)
    start = x[0] + 0.048 * dx
    z = y[0] + 0.06 * dy
    for i, col in enumerate([INK, "white"]):
        a.add_patch(
            Rectangle(
                (start + size * i / 2, z),
                size / 2,
                0.011 * dy,
                facecolor=col,
                edgecolor=INK,
                lw=0.55,
                zorder=7,
            )
        )
    for pos, v in enumerate(["0", f"{size:g} km"]):
        a.text(
            start + size * pos,
            z + 0.019 * dy,
            v,
            size=6.5,
            ha="center",
            va="bottom",
            path_effects=HALO,
            zorder=9,
        )
    p.q.update(scale_bar_km=size, bar_fraction_x=size / dx)


def field_image(a, x, y, z, lo, hi, cmap, down=False):
    dx = (x[1] - x[0]) / 2
    dy = (y[1] - y[0]) / 2
    ext = [x.min() - dx, x.max() + dx, y.min() - dy, y.max() + dy]
    im = a.imshow(
        z,
        extent=ext,
        origin="lower",
        cmap=cmap.with_extremes(bad="#CBD1D5"),
        vmin=lo,
        vmax=hi,
        interpolation="nearest",
        aspect="auto" if down else "equal",
    )
    a.set_xlim(x[0], x[-1])
    a.set_ylim(*(y[[0, -1]][::-1] if down else y[[0, -1]]))
    return im


def map_view(s, d, q, lang, width):
    x, y, z = grid(d, "value")
    aspect = np.ptp(x) / np.ptp(y)
    w = min(137, 142 * aspect)
    h = w / aspect
    p = Plate(s, d, q, lang, width, h + 31, w + 43)
    left = 15
    top = 5
    a = p.box(left, top, w, h)
    diverge = bool(s.get("diverging", False))
    lo, hi = scaled_range([z], diverge, s.get("limits"))
    im = field_image(a, x, y, z, lo, hi, SEISMIC if diverge else RELIEF)
    q.update(color_limits=[lo, hi], axis_ratio=1, north_up=s["north_up"])
    step = s.get("contour_step")
    if step is not None:
        check(
            step > 0 and (hi - lo) / step < 60, "Choose a positive and readable contour interval"
        )
        levels = np.arange(np.ceil(np.nanmin(z) / step), np.floor(np.nanmax(z) / step) + 1) * step
        if len(levels):
            cs = a.contour(
                x,
                y,
                z,
                levels=levels,
                colors="#233C44",
                alpha=0.74,
                linewidths=0.38,
                linestyles="solid",
            )
            labels = a.clabel(cs, cs.levels[::2], fmt="%g", fontsize=6.35, inline=False)
            suppressed = 0
            for tag in labels:
                pos = tag.get_position()
                xf, yf = (pos[0] - x[0]) / np.ptp(x), (pos[1] - y[0]) / np.ptp(y)
                # Keep curves intact while removing labels inside reserved symbol zones.
                busy = (
                    min(xf, 1 - xf, yf, 1 - yf) < 0.043
                    or (xf < 0.33 and yf < 0.145)
                    or (xf > 0.84 and yf > 0.80 and s["north_up"])
                )
                for r in s.get("wells", []):
                    dx = (pos[0] - r["x"]) * w / np.ptp(x)
                    dy = (pos[1] - r["y"]) * h / np.ptp(y)
                    if abs(dx) < 9.5 and -4 < dy < 9:
                        busy = True
                if "section" in s:
                    line = np.asarray(s["section"])
                    for a0, a1 in zip(line, line[1:]):
                        uv = a1 - a0
                        dist = np.linalg.norm(
                            a0 + uv * np.clip(np.dot(pos - a0, uv) / (uv @ uv), 0, 1) - pos
                        )
                        if dist * w / np.ptp(x) < 4:
                            busy = True
                if busy:
                    tag.set_visible(False)
                    suppressed += 1
                else:
                    tag.set_color(INK)
                    tag.set_alpha(1)
                    tag.set_path_effects(HALO)
            q["suppressed_contour_labels"] = suppressed
            q["contour_interval"] = step
    xlabel, ylabel = axis_names(p)
    a.set(xlabel=xlabel, ylabel=ylabel)
    a.xaxis.set_major_locator(ticker.MaxNLocator(10))
    a.yaxis.set_major_locator(ticker.MaxNLocator(7))
    handles = []
    if s.get("wells"):
        for r in s["wells"]:
            a.plot(r["x"], r["y"], "o", ms=4.9, mfc="white", mec=INK, mew=0.85, zorder=8)
            p.reserve(a, r["x"], r["y"], 3.15, r["id"])
            a.annotate(
                r["id"],
                (r["x"], r["y"]),
                xytext=r.get("offset", [0, 6]),
                textcoords="offset points",
                fontsize=6.85,
                ha="center",
                va="bottom",
                path_effects=HALO,
                zorder=10,
            )
        handles.append(
            Line2D(
                [0],
                [0],
                lw=0,
                marker="o",
                markersize=4.9,
                mew=0.85,
                mec=INK,
                mfc="white",
                color=INK,
                label=p.T("井位", "Well"),
            )
        )
    for f in s.get("faults", []):
        path = np.asarray(f["path"])
        a.plot(*path.T, lw=1.5, color=RUST, zorder=6, path_effects=HALO)
        a.annotate(
            f["id"],
            path[-1],
            xytext=(4, -9),
            textcoords="offset points",
            color=RUST,
            fontsize=7.5,
            weight="bold",
            path_effects=HALO,
        )
    if s.get("faults"):
        handles.append(Line2D([0], [0], color=RUST, lw=1.5, label=p.T("断层", "Fault")))
    if "section" in s:
        line = np.asarray(s["section"])
        ends = s.get("ends", ["A", "A′"])
        a.plot(*line.T, lw=0.95, c=INK, ls=(0, (5, 2.5)), path_effects=HALO, zorder=7)
        for u, e, offset, ha in zip([line[0], line[-1]], ends, [4, -4], ["left", "right"]):
            a.annotate(
                e,
                u,
                xytext=(offset, 4),
                textcoords="offset points",
                fontsize=8,
                weight="bold",
                ha=ha,
                path_effects=HALO,
                zorder=10,
            )
        handles.append(
            Line2D(
                [0], [0], color=INK, lw=0.95, ls=(0, (5, 2.5)), label=p.T("剖面线", "Section trace")
            )
        )
    if s["north_up"]:
        north(a)
    scale_bar(a, p, x, y)
    p.cbar(im, left + w + 4, top, 3.4, h, p.unit(p.name("field"), s["unit"]))
    p.legend(handles, top + h + 20, x=left + w / 2)
    return p


def slices(s, d, q, lang, width):
    levels = s["levels"]
    x, y, _ = grid(d, "s0")
    zlist = [grid(d, f"s{i}")[2] for i in range(len(levels))]
    div = s.get("diverging", False)
    lo, hi = scaled_range(zlist, div, s.get("limits"))
    q.update(
        color_limits=[lo, hi],
        shared_scale=True,
        zero_centred=bool(div),
        axis_ratio=1,
        levels=levels,
        north_up=s["north_up"],
    )
    nc = 2 if len(levels) in (2, 4) else len(levels)
    nr = math.ceil(len(levels) / nc)
    gap = 6
    ratio = np.ptp(y) / np.ptp(x)
    w = min((158 - (nc - 1) * gap) / nc, 137 / nr / ratio)
    h = w * ratio
    total = nc * w + (nc - 1) * gap
    ph = nr * (h + 13) + 28
    pw = total + 22
    p = Plate(s, d, q, lang, width, ph, pw)
    left = 16
    name = p.name("level_name")
    xlab, ylab = axis_names(p)
    q["level_captions"] = [f"{name}  {lev} {s['level_unit']}" for lev in levels]
    for i, (z, lev) in enumerate(zip(zlist, levels)):
        col, row = i % nc, i // nc
        xx = left + col * (w + gap)
        yy = 9 + row * (h + 13)
        ax = p.box(xx, yy, w, h)
        im = field_image(ax, x, y, z, lo, hi, SEISMIC if div else RELIEF)
        p.panel(xx, yy - 4, i)
        p.txt(xx + w * 0.5, yy - 3.8, q["level_captions"][i], size=7.5)
        ax.xaxis.set_major_locator(ticker.MaxNLocator(5, steps=[1, 1.5, 3, 5, 10]))
        ax.yaxis.set_major_locator(ticker.MaxNLocator(4, steps=[1, 2, 2.5, 5, 10]))
        ax.tick_params(labelleft=(col == 0), labelbottom=(row == nr - 1))
        if not col:
            ax.set_ylabel(ylab)
        if row == nr - 1:
            ax.set_xlabel(xlab)
        if i == 0:
            if s["north_up"]:
                north(ax, (0.942, 0.81))
            if w > 52 and h > 30:
                scale_bar(ax, p, x, y)
        if "section" in s:
            line = np.asarray(s["section"])
            ax.plot(*line.T, lw=0.57, c=INK, ls=(0, (4.1, 2.5)), path_effects=HALO, zorder=6)
            if i == 0:
                ends = s.get("ends", ["A", "A′"])
                for pt, endpoint, off, align in zip(
                    [line[0], line[-1]], ends, [3, -3], ["left", "right"]
                ):
                    ax.annotate(
                        endpoint,
                        pt,
                        xytext=(off, -3.7),
                        textcoords="offset points",
                        fontsize=6.9,
                        ha=align,
                        va="top",
                        weight="bold",
                        path_effects=HALO,
                        zorder=9,
                    )
            q["section_trace"] = s["section"]
        for r in s.get("wells", []):
            ax.plot(r["x"], r["y"], "o", ms=3.2, mfc="white", mec=INK, mew=0.75, zorder=8)
            p.reserve(ax, r["x"], r["y"], 2, r["id"])
            if i == 0:
                ax.annotate(
                    r["id"],
                    (r["x"], r["y"]),
                    xytext=r.get("offset", [0, 3.7]),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=6.3,
                    path_effects=HALO,
                )
    p.cbar(
        im,
        left + total * 0.17,
        ph - 17,
        total * 0.66,
        3.2,
        p.unit(p.name("field"), s["unit"]),
        ticks=np.linspace(lo, hi, 7) if div else None,
        orient="horizontal",
    )
    return p


def seismic(s, d, q, lang, width):
    x, t, z = grid(d, "value")
    picks = s.get("picks", [])
    paired = bool(picks)
    p = Plate(s, d, q, lang, width, 166 if paired else 96)
    div = s.get("diverging", True)
    lo, hi = scaled_range([z], div, s.get("limits"))
    palette = SEISMIC if div else RELIEF
    if s.get("palette") == "gray":
        from matplotlib import colormaps

        palette = colormaps["gray_r"]
        q["positive_dark"] = True
    q.update(
        color_limits=[lo, hi],
        vertical_increases_down=True,
        polarity=s["polarity"],
        amplitude_panels=2 if paired else 1,
        shared_scale=True,
    )
    top = 11
    h = 58 if paired else 69
    w = 136
    left = 18
    axes = []
    handles = []
    for i in range(2 if paired else 1):
        y = top + i * (h + 10)
        ax = p.box(left, y, w, h)
        axes.append(ax)
        im = field_image(ax, x, t, z, lo, hi, palette, True)
        ax.xaxis.set_major_locator(ticker.MaxNLocator(10))
        ax.yaxis.set_major_locator(ticker.MaxNLocator(8, steps=[1, 2, 2.5, 5, 10]))
        ax.set_ylabel(p.unit(p.name("yname"), s["yunit"]))
        if i or not paired:
            ax.set_xlabel(p.T("沿线距离 (km)", "Distance along section (km)"))
        else:
            ax.tick_params(labelbottom=False)
        if paired:
            p.panel(2.5, y - 4.5, i)
        for xx, name, ha in zip((left, left + w), s.get("ends", ["", ""]), ["left", "right"]):
            p.txt(xx, y - 5, name, ha=ha, size=8.5, weight="bold")
        for loc in s.get("wells", []):
            u = loc["x"]
            if i or not paired:
                ax.axvline(u, c=INK, ls=(0, (3.2, 2.5)), lw=0.46, alpha=0.8)
            ax.plot(u, t[0], marker="v", ms=4, clip_on=False, color=INK)
            p.txt(left + (u - x[0]) / np.ptp(x) * w, y - 4.8, loc["id"], size=7.1)
        if i:
            for n, pick in enumerate(picks):
                col = ("#15272E", "#215343", "#673864", "#633C23")[n]
                style = pick.get("style", "solid")
                for part in pick["parts"]:
                    a = np.array(part)
                    ax.plot(
                        a[:, 0], a[:, 1], color=col, ls=style, lw=0.85, zorder=4, path_effects=HALO
                    )
                handles.append(
                    Line2D([0], [0], lw=1.05, ls=style, color=col, label=p.label(pick["name"]))
                )
    ticks = np.linspace(lo, hi, 7 if abs(hi * 10 - round(hi * 10)) > 0.001 else 5) if div else None
    p.cbar(
        im,
        left + w + 4.3,
        top + (h * 0.38 if paired else 0),
        3.5,
        h + (24 if paired else 0),
        p.unit(p.name("field"), s["unit"]),
        ticks=ticks,
    )
    if handles:
        p.legend(handles, 157, cols=min(4, len(handles)), x=left + w / 2)
    return p
