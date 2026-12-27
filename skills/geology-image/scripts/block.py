"""Orthographic block cut from continuous gridded horizons, with vertical faults."""
import math
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon
from scipy.interpolate import RegularGridInterpolator

from paper import Plate, INK, SOFT, RULE, HALO, RUST, RELIEF, bed_style, bed_key, scaled_range
from specio import blocks, check


def model(s, d, q, lang, width):
    p = Plate(s, d, q, lang, width, 116)
    blocks3d = blocks(s, d)
    xmin, xmax = d["x"].min(), d["x"].max()
    ymin, ymax = d["y"].min(), d["y"].max()
    cut = int(s.get("expose", 0))
    layers = s["layers"]
    zmin = np.min(d[f"z{cut}"])
    zmax = np.max(d[f"z{len(layers)}"])
    scale = max(xmax - xmin, ymax - ymin)
    ve = float(s.get("ve", 8))
    check(ve > 0 and math.isfinite(ve), "Positive model vertical exaggeration required")
    theta, elev = np.radians([31.0, 28.0])
    c, t, st, ct = np.cos(theta), np.sin(theta), np.sin(elev), np.cos(elev)

    def project(x, y, z):
        x = x - xmin
        y = y - ymin
        return (x * c + y * t, (y * c - x * t) * st - ct * ve * (z - zmin) / 1000)

    q.update(
        vertical_exaggeration=ve,
        projection="orthographic",
        azimuth_parameter_deg=31,
        elevation_deg=28,
        exposed_horizon=cut,
        mesh_shape=[[len(y), len(x)] for x, y, z in blocks3d],
    )
    a = p.box(2.5, 2.0, 150, 99)
    a.axis("off")
    a.set_aspect("equal")
    lo, hi = scaled_range([z[cut] for x, y, z in blocks3d], False, s.get("limits"))
    q["depth_color_limits"] = [lo, hi]
    artists = []
    wellspots = []
    visible = []
    nf = 0
    for b, (x, y, z) in enumerate(blocks3d):
        xx, yy = np.meshgrid(x, y)
        u, v = project(xx, yy, z[cut])
        # Depth order is expressed by a z-order block for this viewing direction.
        order = 5 + b * 6
        for face in ("x", "y"):
            if face == "x":
                xu, yu, ze = xx[:, -1], yy[:, -1], z[:, :, -1]
            else:
                xu, yu, ze = xx[0], yy[0], z[:, 0, :]
            for i in range(cut, len(layers)):
                top = np.column_stack(project(xu, yu, ze[i]))
                bot = np.column_stack(project(xu, yu, ze[i + 1]))
                visible.extend([top, bot])
                polygon = np.vstack((top, bot[::-1]))
                fc, hatch = bed_style(layers[i])
                a.add_patch(
                    Polygon(polygon, fc=fc, ec="#4A5B63", lw=0.45, hatch=hatch, zorder=order)
                )
                if face == "x":
                    a.add_patch(
                        Polygon(polygon, fc=INK, ec="none", alpha=0.11, zorder=order + 0.1)
                    )
        im = a.pcolormesh(
            u,
            v,
            z[cut],
            cmap=RELIEF,
            vmin=lo,
            vmax=hi,
            rasterized=True,
            shading="gouraud",
            zorder=order + 1,
        )
        artists.append(im)
        visible.append(np.column_stack([u.flat, v.flat]))
        for g, h in [(u, v), (u.T, v.T)]:
            stride = max(1, round(len(g) / 17))
            for n in range(0, len(g), stride):
                a.plot(g[n], h[n], lw=0.28, color=INK, alpha=0.32, zorder=order + 2)
            for n in [0, -1]:
                a.plot(g[n], h[n], lw=0.62, color=INK, zorder=order + 2)
        if b < len(blocks3d) - 1 and x[-1] == blocks3d[b + 1][0][0]:
            a.plot(u[:, -1], v[:, -1], color=RUST, lw=1.4, zorder=order + 3)
            loc = project(x[-1], y[0], z[cut, 0, -1])
            a.plot(
                [loc[0], loc[0]],
                [loc[1], project(x[-1], y[0], z[-1, 0, -1])[1]],
                c=RUST,
                lw=1.25,
                zorder=order + 3,
            )
            a.text(
                u[-1, -1] - 0.10 * scale / 9,
                v[-1, -1] + 0.025 * scale,
                s["faults"][nf] if s.get("faults") else s["fault"],
                color=RUST,
                size=7.3,
                weight="bold",
                ha="center",
                path_effects=HALO,
                zorder=order + 4,
            )
            nf += 1
        surface = RegularGridInterpolator((y, x), z[cut])
        if "section_y" in s:
            yy = np.full(len(x), s["section_y"])
            depth = surface(np.column_stack([yy, x]))
            ru, rv = project(x, yy, depth)
            a.plot(
                ru, rv, color=INK, lw=0.8, ls=(0, (5, 2.5)), path_effects=HALO, zorder=order + 4
            )
            for at, index, delta, ha in [(0, 0, -4, "right"), (len(blocks3d) - 1, -1, 4, "left")]:
                if b == at:
                    a.annotate(
                        s["ends"][index],
                        (ru[index], rv[index]),
                        xytext=(delta, 1.2),
                        textcoords="offset points",
                        fontsize=7.3,
                        ha=ha,
                        va="center",
                        weight="bold",
                        path_effects=HALO,
                        zorder=order + 4,
                    )
            q["section_y"] = s["section_y"]
        for r in s.get("wells", []):
            if x[0] <= r["x"] <= x[-1]:
                depth = float(surface([[r["y"], r["x"]]])[0])
                wellspots.append((r["id"], *project(r["x"], r["y"], depth)))
    pts = np.vstack(visible)
    base_order = 10 + len(blocks3d) * 6
    for name, x, y in wellspots:
        a.plot(x, y, "o", ms=3.7, mec=INK, mfc="white", mew=0.85, zorder=base_order)
        a.plot(
            [x, x],
            [y + 0.009 * scale, y + 0.046 * scale],
            lw=0.62,
            c=INK,
            path_effects=HALO,
            zorder=base_order,
        )
        a.text(
            x,
            y + 0.051 * scale,
            name,
            size=6.8,
            ha="center",
            va="bottom",
            path_effects=HALO,
            zorder=base_order,
        )
    for direction in ("x", "y"):
        if direction == "x":
            dx, dy = c, -t * st
            value = xmax - xmin
            start = np.asarray(project(xmin, ymin, zmax))
            normal = np.array([dy, -dx])
        else:
            dx, dy = t, c * st
            value = ymax - ymin
            start = np.asarray(project(xmax, ymin, zmax))
            normal = np.array([dy, -dx])
        normal = normal / np.linalg.norm(normal)
        start = start + normal * 0.04 * scale
        end = start + np.array([dx, dy]) * value
        a.plot([start[0], end[0]], [start[1], end[1]], lw=0.56, c=SOFT)
        for point in [start, end]:
            aa, bb = point - 0.009 * scale * normal, point + 0.009 * scale * normal
            a.plot([aa[0], bb[0]], [aa[1], bb[1]], lw=0.6, color=SOFT)
        mid = (start + end) / 2
        a.text(
            *mid,
            f"{value:g} km",
            ha="center",
            va="center",
            rotation=np.degrees(np.arctan2(dy, dx)),
            color=SOFT,
            fontsize=7.2,
            bbox=dict(fc="white", ec="none", pad=1.3),
        )
    a.set_xlim(pts[:, 0].min() - 0.033 * scale, pts[:, 0].max() + 0.071 * scale)
    a.set_ylim(pts[:, 1].min() - 0.102 * scale, pts[:, 1].max() + 0.077 * scale)
    a.set_anchor("C")
    # Projected orientation triad in an independent margin.
    at = p.box(5, 4, 22, 22)
    at.set(xlim=(-1, 1), ylim=(-1, 1))
    at.axis("off")
    at.set_aspect("equal")
    for label, uv in [
        (("E" if s.get("north_up") else "x"), (c, -t * st)),
        (("N" if s.get("north_up") else "y"), (t, c * st)),
        ("z", (0, -ct)),
    ]:
        v = np.array(uv) * 0.95
        anchor = np.array([-0.54, 0.195])
        at.annotate(
            "",
            anchor + v,
            anchor,
            arrowprops=dict(
                arrowstyle="-|>", color=SOFT, lw=0.8, mutation_scale=6, shrinkA=0, shrinkB=0
            ),
        )
        at.text(*(anchor + v * 1.23), label, fontsize=7, ha="center", va="center", color=INK)
    bar = p.cbar(artists[0], 156.5, 17, 3.4, 68, p.unit(p.T("顶界深度", "Surface depth"), "m"))
    bar.ax.invert_yaxis()
    q["depth_increases_down"] = True
    p.txt(158, 92, p.T("垂向放大 ", "VE ") + f"{ve:g}×", size=7.15, color=SOFT)
    legend = [bed_key(it, lang) for it in layers[cut:]]
    q.update(fault_count=nf, plotted_wells=len(wellspots))
    if nf:
        legend.append(Line2D([0], [0], color=RUST, lw=1.3, label=p.T("断层", "Fault")))
    if "section_y" in s:
        legend.append(
            Line2D(
                [0], [0], color=INK, lw=0.8, ls=(0, (5, 2.5)), label=p.T("剖面线", "Section trace")
            )
        )
    p.legend(legend, 107, cols=min(6, len(legend)), fontsize=6.9)
    return p
