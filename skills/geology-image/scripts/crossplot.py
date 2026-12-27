"""Point-first cross-plot with optional, explicitly specified OLS."""
import numpy as np
from scipy.stats import t as student_t
from matplotlib import ticker
from matplotlib.lines import Line2D
from paper import Plate, INK, SOFT, HAIR, MARKS, COLOURS


def scatter(s, d, q, lang, width):
    marginal = bool(s.get("marginals", False))
    p = Plate(s, d, q, lang, width, 115 if marginal else 98, w=128)
    x, y = d["x"], d["y"]
    log = s.get("yscale") == "log"
    ty = np.log10(y) if log else y
    err = s.get("errors", {})
    ex0 = d[err["x"]] if "x" in err else 0
    ey0 = d[err["y"]] if "y" in err else 0
    yb = np.r_[(y - ey0).min(), (y + ey0).max()]
    if log:
        yb = np.log10(yb)
    xb = np.r_[(x - ex0).min(), (x + ex0).max()]
    pad = 0.066
    xr = xb + np.array([-1, 1]) * pad * (np.ptp(xb) or 1)
    yr = yb + np.array([-1, 1]) * pad * (np.ptp(yb) or 1)
    lim = 10**yr if log else yr
    left = 18
    top = 20 if marginal else 5
    w = 89 if marginal else 104
    h = 68
    ax = p.box(left, top, w, h)
    ax.set(
        xlim=xr,
        yscale="log" if log else "linear",
        ylim=lim,
        xlabel=p.unit(p.name("xlabel"), s["xunit"]),
        ylabel=p.unit(p.name("ylabel"), s["yunit"]),
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", lw=0.38, c=HAIR)
    ax.set_axisbelow(True)
    if log:
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, pos: f"{v:g}"))
    if marginal:
        hist_x = p.box(left, 3, w, 14)
        hist_y = p.box(left + w + 3, top, 14, h)
        nb = min(26, max(7, int(np.ceil(np.sqrt(len(x))))))
        nx, ex = np.histogram(x, bins=nb, range=xr)
        ny, ey = np.histogram(ty, bins=nb, range=yr)
        stacked = s.get("group_marginals", False)
        q["group_marginals"] = stacked
        ax0 = np.zeros_like(nx)
        ay0 = np.zeros_like(ny)
        for i, k in enumerate(s["groups"] if stacked else [None]):
            sel = (d["group"] == k) if stacked else np.ones(len(x), bool)
            hx = np.histogram(x[sel], bins=ex)[0]
            hy = np.histogram(ty[sel], bins=ey)[0]
            kw = {
                "color": COLOURS[i] if stacked else "#AEC8CC",
                "linewidth": 0.25,
                "edgecolor": "white",
                "alpha": 0.82 if stacked else 1,
                "hatch": ["", "///", "..", "xx", "--", "++"][i],
            }
            hist_x.bar((ex[:-1] + ex[1:]) / 2, hx, width=np.diff(ex) * 0.86, bottom=ax0, **kw)
            hist_y.barh((ey[:-1] + ey[1:]) / 2, hy, height=np.diff(ey) * 0.86, left=ay0, **kw)
            ax0 += hx
            ay0 += hy
            q.setdefault("histogram_counts", {})[k or "all"] = {"x": hx.tolist(), "y": hy.tolist()}
        hist_x.set_xlim(xr)
        hist_y.set_ylim(yr)
        hist_x.set_yticks([0, int(nx.max())])
        hist_x.set_xticks([])
        hist_y.set_xticks([0, int(ny.max())])
        hist_y.set_yticks([])
        hist_x.spines[["right", "top", "bottom"]].set_visible(False)
        hist_y.spines[["right", "top", "left"]].set_visible(False)
        for a in [hist_x, hist_y]:
            a.tick_params(length=2, labelsize=6.15, labelcolor=SOFT)
        p.txt(114.5, 10.5, p.T("频数", "Count"), size=6.9, color=SOFT)
        q.update(marginal_bins=nb, histogram_y_domain="log10(y)" if log else "y")
    labels = []
    # Give small data sets enough symbol area to distinguish groups after printing.
    sparse = len(x) <= 30
    if sparse:
        q["sparse_symbols"] = True
    q["groups"] = {}
    for i, (code, name) in enumerate(s["groups"].items()):
        mask = d["group"] == code
        count = int(mask.sum())
        q["groups"][code] = count
        col, mark = COLOURS[i], MARKS[i]
        if err:
            ax.errorbar(
                x[mask],
                y[mask],
                xerr=ex0[mask] if "x" in err else None,
                yerr=ey0[mask] if "y" in err else None,
                fmt="none",
                ecolor=col,
                elinewidth=0.56,
                capsize=1.35,
                capthick=0.5,
                alpha=0.8,
                zorder=3,
            )
        ax.scatter(
            x[mask],
            y[mask],
            c=col,
            marker=mark,
            s=(25 if mark == "o" else 33) if sparse else (13 if mark == "o" else 17),
            edgecolor="white",
            linewidth=0.4,
            alpha=0.89,
            zorder=5,
        )
        labels.append(
            Line2D(
                [], [], lw=0, color=col, marker=mark, ms=4, label=p.label(name) + f" (n = {count})"
            )
        )
    if s.get("fit"):
        xc = x - x.mean()
        den = xc @ xc
        slope = float((xc @ (ty - ty.mean())) / den)
        beta = float(ty.mean() - slope * x.mean())
        err = ty - (slope * x + beta)
        rsq = float(1 - err @ err / np.sum((ty - ty.mean()) ** 2))
        xx = np.linspace(x.min(), x.max(), 160)
        yh = slope * xx + beta
        margin = student_t.ppf(0.975, len(x) - 2) * np.sqrt(
            (err @ err) / (len(x) - 2) * (1 / len(x) + (xx - x.mean()) ** 2 / den)
        )

        def back(z):
            return 10**z if log else z

        ax.fill_between(
            xx, back(yh - margin), back(yh + margin), color="#C3CED6", alpha=0.57, zorder=1
        )
        ax.plot(xx, back(yh), c=INK, lw=1.02, zorder=2)
        q["fit"] = {
            "method": s["fit"],
            "intercept": beta,
            "slope": slope,
            "R2": rsq,
            "response": "log10(y)" if log else "y",
            "n": len(x),
            "confidence": 0.95,
            "interval": "pointwise conditional mean in regression space",
            "display_range": [float(x.min()), float(x.max())],
        }
        term = "log₁₀(y)" if log else "y"
        # Occupancy is assessed in transformed coordinates, not raw log values.
        nxp = (x - xr[0]) / np.ptp(xr)
        nyp = (ty - yr[0]) / np.ptp(yr)
        free = [
            (0.037, 0.947, "left", np.sum((nxp < 0.55) & (nyp > 0.84))),
            (0.96, 0.947, "right", np.sum((nxp > 0.45) & (nyp > 0.84))),
            (0.96, 0.112, "right", np.sum((nxp > 0.45) & (nyp < 0.18))),
            (0.037, 0.112, "left", np.sum((nxp < 0.55) & (nyp < 0.18))),
        ]
        px, py, align, used = min(free, key=lambda u: u[3])
        q["fit_label_inside"] = bool(not used)
        if not used:
            ax.text(
                px,
                py,
                f"n = {len(x)}   ·   R² [{term}] = {rsq:.3f}",
                ha=align,
                va="top",
                transform=ax.transAxes,
                fontsize=7.4,
            )
        labels.append(Line2D([], [], lw=1.1, color=INK, label=p.T("总体拟合", "Pooled OLS")))
        from matplotlib.patches import Patch

        labels.append(Patch(fc="#D7E1E5", label=p.T("95% 置信带", "95% CI")))
    if len(labels) <= 4:
        p.legend(labels, p.h - 10.7, cols=len(labels), fontsize=6.6)
    else:
        # Try one row. If it would exceed the page, balance the two rows.
        size = {"cn": 7.5, "gsa": 7}.get(p.profile, 6.6)
        for ncol in dict.fromkeys([len(labels), (len(labels) + 1) // 2, 3, 2]):
            leg = p.legend(labels, p.h - 10.7, cols=ncol, fontsize=size)
            box = leg.get_window_extent(renderer=p.f.canvas.get_renderer())
            if (
                box.width <= 0.95 * p.f.bbox.width and box.height <= 0.18 * p.f.bbox.height
            ) or ncol == 2:
                q["legend_columns"] = ncol
                break
            leg.remove()
    return p
