"""Synthetic sedimentary basin. Every view shares the same analytic horizons."""
import csv
import json
from pathlib import Path

import numpy as np

KINDS = ("well", "section", "map", "slice", "scatter", "model", "seismic")
FAULT = 5.4
WELLS = [("T-01", 1.15), ("T-02", 3.35), ("T-03", 4.82), ("T-04", 6.73), ("T-05", 8.25)]
EXTRA = [("T-06", 2.47, 4.88), ("T-07", 6.45, 1.41)]
LAYERS = [
    ("顶板泥岩", "Cap mudstone", "mud"),
    ("上砂层", "Upper sandstone", "sand"),
    ("粉砂质泥岩", "Silty mudstone", "silt"),
    ("下砂层", "Lower sandstone", "fine"),
    ("底板泥岩", "Basal mudstone", "mud"),
]
CAPTIONS = {
    "well": (
        "T-02 井综合柱状图。孔隙度道的空心点表示独立列出的合成岩心值，曲线空白为缺测。",
        "Composite log of T-02. Hollow symbols denote simulated core values. Gaps indicate missing data.",
    ),
    "section": (
        "A—A′ 连井地质剖面。各井为垂直井，剖面沿局部网格东向，断层两侧独立连接。",
        "Well correlation along A–A′. Vertical wells, local easting and separate fault blocks.",
    ),
    "map": (
        "上砂层厚度平面图。A—A′ 为连井剖面线。坐标为局部千米网格，北向已指定。",
        "Upper sandstone thickness. A–A′ marks the section trace on a local, north-up kilometre grid.",
    ),
    "slice": (
        "合成地震体的水平等时切片。同一波场使用统一的对称色标，时间为双程时。",
        "Time slices through the synthetic seismic volume. All panels share a symmetric amplitude scale.",
    ),
    "scatter": (
        "合成砂岩样本孔隙度与渗透率的关系。推断只针对本组合成样本。",
        "Porosity versus permeability for synthetic sandstone samples. Inference is confined to this example.",
    ),
    "model": (
        "砂泥岩层状构造模型。移去顶板，顶面为上砂层顶界，下部露出两个断块。",
        "Layered structural model with cap removed. Upper sandstone top and two fault blocks are exposed.",
    ),
    "seismic": (
        "沿 A—A′ 的合成叠后地震剖面。恒速 2500 m/s，反射系数与 35 Hz 雷克子波褶积，正峰为正反射。",
        "Synthetic post-stack section along A–A′. Constant velocity 2500 m/s, 35 Hz Ricker wavelet and positive peak polarity.",
    ),
}


def horizons(x, y, east=None):
    """Depth below mean sea level in metres, positive downward, local x/y in km."""
    x, y = np.broadcast_arrays(np.asarray(x), np.asarray(y))
    east = np.asarray(x >= FAULT if east is None else east, dtype=float)
    fold = 83 * np.exp(-(((x - 3.3) / 2.25) ** 2) - ((y - 3.15) / 2.4) ** 2)
    z1 = 2465 - fold + 9 * np.cos(1.44 * y + x * 0.66) + east * 65 + 4 * x
    centre = 2.65 + 0.76 * np.sin(1.14 * x - 0.4) + 0.085 * x
    lens = 19 * np.exp(-(((y - centre) / 0.65) ** 2)) * (0.84 + 0.16 * np.sin(2 * x))
    lobe = 15 * np.exp(-(((x - 6.25) / 2.1) ** 2) - ((y - 3.78) / 1.46) ** 2)
    t1 = 12.5 + lens + lobe + 3 * np.cos(x * 1.55 - y * 0.61) + 2 * np.sin(y * 2.8 + 0.9 * x)
    z2 = z1 + t1
    z3 = z2 + 15 + 7 * np.cos(x * 0.94 + y * 0.81)
    z4 = (
        z3
        + 28
        + 16 * np.exp(-(((y - 3.5 - 0.85 * np.cos(x)) / 1.15) ** 2))
        + 7 * np.sin(x * 1.5 - y)
    )
    z5 = z4 + 42 + 10 * np.sin(x + 1.7 * y)
    z0 = z1 - 39 + 5 * np.sin(x + y)
    return np.stack([z0, z1, z2, z3, z4, z5], axis=-1)


def amplitude(x, y, t):
    """Analytic band-limited synthetic signal evaluated at t in TWT milliseconds."""
    z = horizons(x, y)
    r = [0.14, -0.27, 0.22, -0.185, 0.15, -0.08]
    signal = 0.0
    for k, a in enumerate(r):
        u = (np.pi * 0.035 * (t - 0.8 * z[..., k])) ** 2
        signal = signal + a * (1 - 2 * u) * np.exp(-u)
    return signal


def formatted(item):
    if isinstance(item, (float, np.floating)):
        return f"{item:.6f}" if np.isfinite(item) else ""
    return item


def emit(directory, kind, columns, rows, **kwargs):
    path = directory / (kind + ".csv")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([formatted(v) for v in row])
    zh, en = CAPTIONS[kind]
    config = dict(
        schema=1, kind=kind, synthetic=True, data=path.name, caption=dict(zh=zh, en=en), **kwargs
    )
    f = path.with_suffix(".json")
    f.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    return f


def make_demo(directory, kinds=KINDS):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    specs = []
    logs = [dict(id=name, x=x, y=3.0) for name, x in WELLS]
    for kind in kinds:
        if (directory / (kind + ".json")).exists() or (directory / (kind + ".csv")).exists():
            raise FileExistsError(f"Use a fresh input directory: {directory}")
    datum = dict(zh="海平面以下垂深", en="TVDSS")

    def log_at(index):
        rng = np.random.default_rng(9205 + index)
        z = horizons(WELLS[index][1], 3.0)
        depth = np.arange(np.ceil(z[0]), np.floor(z[-1]), 0.25)
        interval = np.searchsorted(z, depth, side="right") - 1
        noise = np.convolve(rng.normal(size=len(depth)), np.ones(11) / 3.32, mode="same")
        v = depth - depth[0]
        lam = (
            5 * np.sin(v * 0.84)
            + 3 * np.cos(v * 1.6)
            + 8 * np.sin(v * 0.31)
            + 12 * np.exp(-(((v - 46) / 2.3) ** 2))
            - 8 * np.exp(-(((v - 111) / 1.3) ** 2))
        )

        def groups(seq):
            return np.take(seq, interval)

        gr = groups([112, 45, 103, 57, 121]) + lam + noise * 6 + rng.normal(0, 3.8, len(v))
        return rng, z, depth, noise, v, lam, groups, gr

    if "well" in kinds:
        rng, z, depth, noise, v, lam, groups, gr = log_at(1)
        phi = groups([5, 15, 6, 12, 4]) - 0.056 * lam + 1.2 * noise + rng.normal(0, 0.52, len(v))
        rt = np.exp(
            groups([1.2, 4.3, 1.03, 3.48, 1.5])
            - 0.032 * lam
            - 0.18 * noise
            + rng.normal(0, 0.075, len(v))
        )
        sw = np.clip(groups([86, 34, 90, 46, 88]) + 0.65 * lam + 3.3 * noise, 5, 100)
        rt[(v > 72) & (v < 79)] = np.nan
        sw[(v > 72) & (v < 79)] = np.nan
        tracks = [
            dict(
                column="gr",
                name={"zh": "自然伽马", "en": "Gamma ray"},
                short="GR",
                unit="API",
                limits=[0, 160],
                color="#175D55",
            ),
            dict(
                column="rt",
                name={"zh": "真电阻率", "en": "Resistivity"},
                short="Rt",
                unit="Ω·m",
                limits=[0.3, 500],
                scale="log",
                color="#9A421F",
            ),
            dict(
                column="phi",
                name={"zh": "孔隙度", "en": "Porosity"},
                short="PHI",
                unit="%",
                limits=[0, 24],
                color="#17689A",
            ),
            dict(
                column="sw",
                name={"zh": "含水饱和度", "en": "Water saturation"},
                short="Sw",
                unit="%",
                limits=[0, 100],
                color="#514585",
            ),
        ]
        picks = np.arange(20, len(depth) - 12, 41)
        plugs = phi[picks] + np.random.default_rng(83).normal(0, 0.55, len(picks))
        tracks[2]["samples"] = dict(
            name={"zh": "岩心孔隙度", "en": "Core porosity"},
            values=[[float(depth[i]), round(float(ph), 3)] for i, ph in zip(picks, plugs)],
        )
        beds = [
            dict(
                top=round(float(lo), 5),
                base=round(float(hi), 5),
                name={"zh": cn, "en": en},
                lith=lith,
            )
            for lo, hi, (cn, en, lith) in zip(z, z[1:], LAYERS)
        ]
        specs.append(
            emit(
                directory,
                "well",
                ["depth", "gr", "rt", "phi", "sw"],
                zip(depth, gr, rt, phi, sw),
                well="T-02",
                datum=datum,
                unit="m",
                tracks=tracks,
                beds=beds,
            )
        )
    for kind in ("section", "model"):
        if kind not in kinds:
            continue

        def model_rows():
            for side, (start, end) in enumerate([(0.0, FAULT), (FAULT, 9.0)]):
                xs = np.linspace(
                    start, end, 91 if kind == "section" else (37 if side == 0 else 25)
                )
                ys = [3.0] if kind == "section" else np.linspace(0, 6, 41)
                for y in ys:
                    for x, z in zip(xs, horizons(xs, y, side)):
                        yield [side, x, y, *z]

        layers = [dict(name={"zh": cn, "en": en}, lith=lith) for cn, en, lith in LAYERS]
        extras = (
            dict(ends=["A", "A′"], directions=["W", "E"])
            if kind == "section"
            else dict(expose=1, north_up=True)
        )
        if kind == "section":
            extras["well_curve"] = dict(
                name={"zh": "自然伽马", "en": "Gamma ray"},
                short="GR",
                unit="API",
                limits=[0, 160],
                gap_limit=1.0,
                series={},
            )
            for j, (name, _) in enumerate(WELLS):
                _, _, di, _, _, _, _, gi = log_at(j)
                extras["well_curve"]["series"][name] = [
                    [float(h), round(float(v), 6)] for h, v in zip(di, gi)
                ]
        if kind == "model":
            extras.update(section_y=3.0, ends=["A", "A′"])
        specs.append(
            emit(
                directory,
                kind,
                ["block", "x", "y", *[f"z{i}" for i in range(6)]],
                model_rows(),
                datum=datum,
                wells=logs,
                layers=layers,
                fault="F1",
                horizontal_unit="km",
                depth_unit="m",
                crs={"zh": "局部千米网格", "en": "Local kilometre grid"},
                **extras,
            )
        )
    if "map" in kinds or "slice" in kinds:
        x, y = np.meshgrid(np.linspace(0, 9, 181), np.linspace(0, 6, 121))
        z = horizons(x, y)
        coords = {"zh": "局部千米网格", "en": "Local kilometre grid"}
        if "map" in kinds:
            specs.append(
                emit(
                    directory,
                    "map",
                    ["x", "y", "value"],
                    zip(x.flat, y.flat, (z[..., 2] - z[..., 1]).flat),
                    horizontal_unit="km",
                    field={"zh": "上砂层厚度", "en": "Upper sandstone thickness"},
                    unit="m",
                    wells=logs + [dict(id=n, x=x1, y=y1) for n, x1, y1 in EXTRA],
                    north_up=True,
                    crs=coords,
                    section=[[0.0, 3.0], [9.0, 3.0]],
                    ends=["A", "A′"],
                    faults=[{"id": "F1", "path": [[FAULT, 0], [FAULT, 6.0]]}],
                    contour_step=5,
                )
            )
        if "slice" in kinds:
            times = [1912, 1952, 1992, 2032]
            vals = [amplitude(x, y, t) for t in times]
            specs.append(
                emit(
                    directory,
                    "slice",
                    ["x", "y", *[f"s{i}" for i in range(4)]],
                    zip(x.flat, y.flat, *[v.flat for v in vals]),
                    crs=coords,
                    north_up=True,
                    levels=times,
                    level_name="TWT",
                    level_unit="ms",
                    slice_mode="time",
                    diverging=True,
                    limits=[-0.45, 0.45],
                    horizontal_unit="km",
                    polarity="positive peak",
                    wells=logs,
                    section=[[0.0, 3.0], [9.0, 3.0]],
                    ends=["A", "A′"],
                    field={"zh": "相对振幅", "en": "Relative amplitude"},
                    unit="1",
                )
            )
    if "scatter" in kinds:
        rng = np.random.default_rng(52307)
        rows = []
        for j, (mu, std, n) in enumerate([(13.2, 2.44, 72), (9.65, 2.6, 56)]):
            ph = np.clip(rng.normal(mu, std, n), 2, 21)
            logk = -3.35 + 0.24 * ph - 0.24 * j + rng.normal(0, 0.32, n)
            rows.extend(zip(ph, 10**logk, [str(j)] * n))
        specs.append(
            emit(
                directory,
                "scatter",
                ["x", "y", "group"],
                rows,
                xlabel={"zh": "孔隙度", "en": "Porosity"},
                xunit="%",
                ylabel={"zh": "渗透率", "en": "Permeability"},
                yunit="mD",
                yscale="log",
                groups={"0": LAYERS_DICT(1), "1": LAYERS_DICT(3)},
                fit="ols-log10",
                marginals=True,
                group_marginals=True,
            )
        )
    if "seismic" in kinds:
        x, t = np.meshgrid(np.linspace(0, 9, 451), np.arange(1840.0, 2201.0, 2.0))
        a = amplitude(x, 3.0, t)
        specs.append(
            emit(
                directory,
                "seismic",
                ["x", "y", "value"],
                zip(x.flat, t.flat, a.flat),
                wells=logs,
                ends=["A", "A′"],
                yname="TWT",
                yunit="ms",
                diverging=True,
                horizontal_unit="km",
                limits=[-0.45, 0.45],
                picks=demo_picks(),
                field={"zh": "相对振幅", "en": "Relative amplitude"},
                unit="1",
                polarity="positive peak",
            )
        )
    return specs


def demo_picks():
    """Exact interfaces in the assumed constant-velocity model, never auto-picks."""
    picks = []
    for i, layer in [(1, 1), (4, 3)]:
        parts = []
        for side, (start, end) in enumerate([(0.0, FAULT), (FAULT, 9.0)]):
            xs = np.linspace(start, end, 91)
            ts = horizons(xs, 3.0, side)[:, i] * 0.8
            parts.append([[round(float(x), 5), round(float(t), 4)] for x, t in zip(xs, ts)])
        picks.append(
            dict(
                name={
                    "zh": LAYERS[layer][0] + ("顶界" if i == 1 else "底界"),
                    "en": ("Top of upper sand" if i == 1 else "Base of lower sand"),
                },
                parts=parts,
                style="solid" if i == 1 else "dashed",
                basis={"zh": "恒速模型界面", "en": "Constant-velocity model horizon"},
            )
        )
    return picks


def LAYERS_DICT(i):
    return {"zh": LAYERS[i][0], "en": LAYERS[i][1]}
