"""A parametric conceptual plan view. Dimensions are graphical, never reservoir distances."""
import numpy as np
from matplotlib.patches import Rectangle, Polygon, Ellipse, Circle
from paper import Plate, INK, SOFT
from specio import check

BLUE = "#0E63AD"
AMBER = "#C45409"
PIPE = "#064F59"
RIM = "#007268"
FILL = "#BEE4D8"


def create_spec(stages=3, outlet="left"):
    check(type(stages) is int and 1 <= stages <= 6, "Draw 1–6 fracture intersections")
    check(outlet in ("left", "right"), "Choose an outlet direction")
    s = dict(kind="mechanism", synthetic=None, stages=stages, outlet=outlet)
    q = dict(
        kind="mechanism",
        schema=1,
        synthetic=None,
        conceptual=True,
        observations=False,
        stages=stages,
        outlet=outlet,
        warnings=[],
    )
    return s, {}, q


def caption(p):
    zh = p.s["outlet"] == "left"
    where = p.T("左" if zh else "右", "left" if zh else "right")
    return p.T(
        f"致密砂岩气藏压裂水平井产气流向示意。俯视图，{p.s['stages']} 处水力裂缝与井筒连通。"
        f"假定生产工况，{where}侧为出口，另一端封闭。蓝色箭头表示气体由基质供入裂缝，"
        "橙色箭头指示缝内汇流，白色箭头指向井筒出口。井端轮廓只表示管口或封头。"
        "概念图不按比例，箭头长度、条数与裂缝绘制宽度均不表示实测量。\n",
        f"Conceptual plan view of a producing horizontal well in tight sandstone. "
        f"The {p.s['stages']} fractures feed the well. The {where} end is the outlet. The opposite end is sealed. "
        "Blue arrows show matrix inflow, orange arrows denote transport in fractures and white arrows indicate wellbore flow. "
        "The drawing is not to scale. Arrow length, count and graphical widths have no quantitative meaning.\n",
    )


def plot(s, d, q, lang, width):
    p = Plate(s, d, q, lang, width, 114)
    a = p.box(0, 0, 180, 114)
    a.set(xlim=(0, 180), ylim=(114, 0))
    a.set_axis_off()
    n = s["stages"]
    mid = 56
    left = s["outlet"] == "left"
    x0, x1 = 6.0, 174.0
    gap = (x1 - x0) / (n + 1)
    xs = np.arange(1, n + 1) * gap + x0
    a.add_patch(Rectangle((2, 15), 176, 82, facecolor="#FCF6E8", edgecolor="none"))
    rng = np.random.default_rng(50)
    a.scatter(
        rng.uniform(2.6, 177.4, 1200),
        rng.uniform(15.6, 96.4, 1200),
        s=0.57,
        marker="o",
        color="#C6AA7A",
        alpha=0.57,
        linewidths=0,
        zorder=1,
    )
    arrows = []

    def arrow(x, y, xe, ye, c, tail=0.29, head=1.05, hlen=2.45, role=None):
        v = np.array([xe - x, ye - y])
        v = v / np.linalg.norm(v)
        w = np.array([v[1], -v[0]])
        start = np.array([x, y])
        end = np.array([xe, ye])
        neck = end - hlen * v
        vs = [
            start + w * tail,
            neck + w * tail,
            neck + w * head,
            end,
            neck - w * head,
            neck - w * tail,
            start - w * tail,
        ]
        a.add_patch(Polygon(vs, facecolor=c, edgecolor="none", zorder=7))
        if role:
            arrows.append(dict(role=role, start=[float(x), float(y)], end=[float(xe), float(ye)]))

    for i, x in enumerate(xs):
        for side in (-1, 1):
            t = np.linspace(0, 1, 103)
            z = mid + side * 37 * t
            r = (
                3.85
                * (1 - t**2) ** 0.82
                * (1 + 0.067 * np.sin(t * 23 + i * 3) - 0.053 * np.cos(t * 35))
            )
            centre = x + 0.19 * np.sin(t * 14 + i) * np.sin(np.pi * t)
            a.fill_betweenx(
                z, centre - r, centre + r, edgecolor=RIM, facecolor=FILL, lw=0.78, zorder=3
            )
            for dy in (8, 16.4, 24.8):
                v = np.interp(dy / 37, t, r)
                for wing in (-1, 1):
                    end = v + 1.6
                    start = min(14.0, 0.46 * gap)
                    arrow(
                        x + wing * start,
                        mid + side * dy,
                        x + wing * end,
                        mid + side * dy,
                        BLUE,
                        role="matrix",
                    )
            arrow(x, mid + side * 20.3, x, mid + side * 4.5, AMBER, 0.48, 1.72, 3.2, "fracture")
    out = x0 if left else x1
    cap = x1 if left else x0
    a.add_patch(Rectangle((x0, mid - 3), x1 - x0, 6, facecolor=PIPE, edgecolor="none", zorder=5))
    a.add_patch(Circle((cap, mid), 3, facecolor=PIPE, edgecolor="none", zorder=5))
    a.add_patch(
        Ellipse((out, mid), 2.44, 5.38, facecolor="white", edgecolor=PIPE, lw=1.15, zorder=8)
    )
    direction = -1 if left else 1
    path = [out, *list(xs if left else xs[::-1])]
    for u, v in zip(path, path[1:]):
        cx = (u + v) * 0.5
        half = min(6.75, gap * 0.245)
        arrow(
            cx - direction * half,
            mid,
            cx + direction * half,
            mid,
            "white",
            0.42,
            1.45,
            3.08,
            "wellbore",
        )
    target = xs[(n - 1) // 2]
    for x, name, x2, y2, knee in [
        (25, p.T("致密砂岩基质", "Tight sandstone matrix"), 14, 25, 18),
        (90, p.T("水力裂缝", "Hydraulic fracture"), target, 25, target + 0.6),
        (154, p.T("水平井筒", "Horizontal wellbore"), 170, 54, 170),
    ]:
        p.txt(x, 6.2, name, weight="bold", size=8.65)
        a.plot([x, knee, x2], [9.7, 13, y2], color=SOFT, lw=0.66, zorder=8)
        a.plot(x2, y2, "o", mfc=SOFT, mec="none", ms=3.1, zorder=8)
    y = 105.5
    for x, c, name in [
        (15, BLUE, p.T("基质供气", "Matrix inflow")),
        (69, AMBER, p.T("缝内流动", "Fracture flow")),
        (123, PIPE, p.T("井筒产出", "Wellbore flow")),
    ]:
        if c == PIPE:
            a.add_patch(
                Rectangle((x - 1, y - 3), 17.0, 6.0, facecolor=c, edgecolor="none", zorder=4)
            )
            arrow(
                x + 7.5 - direction * 5.9,
                y,
                x + 7.5 + direction * 5.9,
                y,
                "white",
                0.42,
                1.45,
                3.08,
            )
        elif c == AMBER:
            arrow(x + 1, y, x + 14, y, c, 0.48, 1.72, 3.2)
        else:
            arrow(x + 1, y, x + 14, y, c)
        p.txt(x + 18.5, y, name, size=8.0, ha="left")
    q.update(
        geometry_mm=dict(
            centre_y=mid, fractures_x=xs.tolist(), open_ellipse_x=out, rounded_cap_x=cap
        ),
        arrows=arrows,
        no_title=True,
        legend="separate",
    )
    return p
