"""Field names, physical checks and geometry for the seven data views."""
import csv
import math
import hashlib
import json
from pathlib import Path

import numpy as np

from demo_data import KINDS

LITH = {
    "mud": ("#BCCCD1", "---"),
    "sand": ("#E7B367", "..."),
    "silt": ("#B4C9BF", "-."),
    "fine": ("#F5D8A1", ".."),
    "limestone": ("#8BCBC5", "++"),
    "coal": ("#465560", ""),
    "other": ("#E5E7E6", ""),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def grid(data, col, uniform=True):
    x, ix = np.unique(data["x"], return_inverse=True)
    y, iy = np.unique(data["y"], return_inverse=True)
    check(min(len(x), len(y)) >= 2, "Grid requires at least 2 rows and 2 columns")
    check(
        len(x) * len(y) == len(ix) and len(np.unique(iy * len(x) + ix)) == len(ix),
        "Grid is incomplete or has duplicate (x,y). Use explicit blank cells for no data",
    )
    if uniform:
        for points in (x, y):
            check(
                np.allclose(np.diff(points), np.diff(points)[0], rtol=1e-4, atol=2e-6),
                "Grid cells must be regular. Provide a documented grid instead of resampling silently",
            )
    z = np.empty((len(y), len(x)))
    z[iy, ix] = data[col]
    return x, y, z


def blocks(spec, d):
    layers = spec["layers"]
    units = []
    for v in dict.fromkeys(d["block"]):
        part = {k: a[d["block"] == v] for k, a in d.items()}
        if spec["kind"] == "model":
            matrices = [grid(part, "z" + str(i), False) for i in range(len(layers) + 1)]
            x, y = matrices[0][:2]
            z = np.stack([m[2] for m in matrices])
        else:
            x, y = part["x"], part["y"]
            check(
                len(x) >= 2 and np.all(np.diff(x) > 0),
                "Section x (distance) must increase inside every block",
            )
            z = np.stack([part[f"z{i}"] for i in range(len(layers) + 1)])
        check(
            np.all(np.isfinite(z)) and np.all(z[1:] >= z[:-1]),
            "Surfaces cross or are missing. Depth must increase downwards. Use repeated depths at pinch-outs",
        )
        units.append((x, y, z))
    units.sort(key=lambda a: a[0][0])
    for a, b in zip(units, units[1:]):
        check(a[0][-1] <= b[0][0], "Fault blocks overlap in x; this renderer handles strips only")
        if spec["kind"] == "model":
            check(np.array_equal(a[1], b[1]), "Grid y coordinates must match between blocks")
    return units


def present(x):
    if isinstance(x, dict):
        return bool(x) and all(present(t) for t in x.values())
    return isinstance(x, str) and bool(x.strip())


def validate_coordinates(v, name):
    a = np.asarray(v, dtype=float)
    check(
        a.ndim == 2 and a.shape[1] == 2 and len(a) >= 2 and np.isfinite(a).all(),
        f"Supply at least two finite coordinate pairs for {name}",
    )
    check(np.all(np.any(np.diff(a, axis=0) != 0, axis=1)), f"Repeated vertex in {name}")
    return a


def read_spec(path):
    f = Path(path).resolve()
    s = json.loads(f.read_text(encoding="utf-8-sig"))
    check(s.get("schema") == 1, "Expected schema=1")
    kind = s["kind"]
    check(kind in KINDS, "Unknown figure type")
    check(type(s.get("synthetic")) is bool, "Declare synthetic explicitly")
    check(
        present(s.get("caption")) and (s["synthetic"] or present(s.get("source"))),
        "A caption and a real-data source statement are required",
    )
    if kind in ("section", "model", "map", "slice", "seismic"):
        check(
            s.get("horizontal_unit") == "km",
            "Explicit horizontal_unit='km' required. Convert projected coordinates first",
        )
    if kind in ("section", "model"):
        check(s.get("depth_unit") == "m", "Explicit depth_unit='m' required")
    if kind == "model":
        check(
            present(s.get("crs")) and type(s.get("north_up")) is bool,
            "Specify model CRS and north_up",
        )
    for tag in ("ends", "directions"):
        if tag in s:
            check(
                isinstance(s[tag], list) and len(s[tag]) == 2 and all(present(i) for i in s[tag]),
                f"Supply a pair of labels for {tag}",
            )
    for tag in ("diverging", "marginals", "group_marginals"):
        check(tag not in s or type(s[tag]) is bool, f"Use a boolean for {tag}")
    data = (f.parent / s["data"]).resolve()
    check(
        data.suffix.lower() == ".csv" and data.is_relative_to(f.parent),
        "Use a local CSV under the specification directory",
    )
    with data.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        columns = [x.strip() for x in next(reader, [])]
        check(
            len(set(columns)) == len(columns) and all(columns),
            "Invalid or duplicate column headers",
        )
        rows = [r for r in reader if r]
    check(
        len(rows) > 1 and all(len(r) == len(columns) for r in rows),
        "Empty CSV or inconsistent field count",
    )
    required = {
        "section": ["block", "x", "y"],
        "map": ["x", "y", "value"],
        "well": ["depth"],
        "slice": ["x", "y"],
        "model": ["block", "x", "y"],
        "scatter": ["x", "y", "group"],
        "seismic": ["x", "y", "value"],
    }[kind].copy()
    if kind == "scatter" and "errors" in s:
        errs = s["errors"]
        check(
            any(k in errs for k in ("x", "y")) and present(errs.get("meaning")),
            "Error bars require x or y column and an explicit meaning",
        )
        required.extend(errs[k] for k in ("x", "y") if k in errs)
        check(len(set(required)) == len(required), "Duplicate error column")
    if kind == "well":
        required.extend(t["column"] for t in s["tracks"])
    if kind in ("section", "model"):
        required.extend(f"z{i}" for i in range(len(s["layers"]) + 1))
    if kind == "slice":
        required.extend(f"s{i}" for i in range(len(s["levels"])))
    check(
        set(required) <= set(columns),
        "Missing columns: " + str(sorted(set(required) - set(columns))),
    )
    d = {}
    for c in required:
        index = columns.index(c)
        a = [r[index].strip() for r in rows]
        if c in ("block", "group"):
            check(all(a), "Missing block or group code")
            d[c] = np.array(a, dtype=str)
        else:
            try:
                d[c] = np.array(
                    [float(v) if v not in ("", "NA", "NaN", "nan") else np.nan for v in a]
                )
            except ValueError as exc:
                raise ValueError(
                    f"Invalid numeric value in column {c}. Check decimal separators and units"
                ) from exc
            check(
                not np.any(np.isinf(d[c])) and np.isfinite(d[c]).any(),
                f"Invalid, infinite or entirely missing values in {c}",
            )
            if c in ("x", "y", "depth"):
                check(np.isfinite(d[c]).all(), "Coordinate values must be finite")
    q = {
        "schema": 1,
        "kind": kind,
        "synthetic": s["synthetic"],
        "csv_sha256": file_hash(data),
        "spec_sha256": file_hash(f),
        "row_count": len(rows),
        "warnings": [],
        "data_bounds": {
            k: [float(np.nanmin(v)), float(np.nanmax(v))]
            for k, v in d.items()
            if v.dtype.kind == "f"
        },
        "missing": {k: int(np.isnan(v).sum()) for k, v in d.items() if v.dtype.kind == "f"},
    }
    if kind == "well":
        check(
            all(present(s.get(k)) for k in ("datum", "unit", "well")),
            "Well id, depth reference and unit are required",
        )
        z = d["depth"]
        check(np.all(np.diff(z) > 0), "Depths must be unique and increasing")
        check(1 <= len(s["tracks"]) <= 6, "Use 1–6 curves; split denser panels")
        check(len(set(required)) == len(required), "Duplicate track column")
        for t in s["tracks"]:
            vals = d[t["column"]]
            check(
                all(present(t.get(k)) for k in ("unit", "short", "name")),
                "Track name, mnemonic and unit are required",
            )
            scale = t.get("scale", "linear")
            lo, hi = map(float, t["limits"])
            check(
                scale in ("linear", "log")
                and np.isfinite([lo, hi]).all()
                and lo < hi
                and (scale != "log" or lo > 0),
                "Invalid track limits or scale",
            )
            if scale == "log":
                check(
                    np.nanmin(vals) > 0, f"{t['column']} contains nonpositive samples on log scale"
                )
            t["limits"] = [lo, hi]
            check(
                float(np.nanmin(vals)) >= lo and float(np.nanmax(vals)) <= hi,
                f"{t['column']} would be clipped. Review units, null sentinel and track limits",
            )
            if "samples" in t:
                samp = t["samples"]
                a = np.asarray(samp.get("values", []), dtype=float)
                check(
                    present(samp.get("name"))
                    and a.ndim == 2
                    and a.shape[1] == 2
                    and len(a) > 0
                    and np.isfinite(a).all(),
                    "Name the samples and supply finite [depth, value] pairs in the corresponding track units",
                )
                check(
                    z[0] <= np.min(a[:, 0]) <= np.max(a[:, 0]) <= z[-1]
                    and lo <= np.min(a[:, 1]) <= np.max(a[:, 1]) <= hi,
                    "Sample outside track limits",
                )
                q.setdefault("sample_counts", {})[t["column"]] = len(a)
        last = -np.inf
        if "depth_step" in s:
            step = float(s["depth_step"])
            check(np.isfinite(step) and step > 0 and np.ptp(z) / step <= 150, "Invalid depth_step")
            s["depth_step"] = step
        for b in s.get("beds", []):
            check(
                last <= b["top"] < b["base"]
                and np.isfinite([b["top"], b["base"]]).all()
                and present(b.get("name"))
                and b["lith"] in LITH,
                "Beds overlap, reverse or have unknown lithology",
            )
            last = b["base"]
        gap_limit = float(s.get("gap_limit", 4 * np.median(np.diff(z))))
        check(np.isfinite(gap_limit) and gap_limit > 0, "gap_limit must be positive")
        q["gap_limit"] = gap_limit
        q["gap_breaks"] = int((np.diff(z) > gap_limit).sum())
    elif kind in ("section", "model"):
        check(present(s.get("datum")) and len(s["layers"]) >= 1, "Set a vertical datum and layers")
        check(
            all(i.get("lith") in LITH and i.get("name") for i in s["layers"]),
            "Unknown lithology or missing layer label",
        )
        check(
            type(s.get("expose", 0)) is int and 0 <= int(s.get("expose", 0)) < len(s["layers"]),
            "Invalid first visible layer",
        )
        bb = blocks(s, d)
        check(
            max(u[2][-1].max() for u in bb) > min(u[2][0].min() for u in bb),
            "Section has zero total depth range",
        )
        check(
            all(np.any(u[2][-1] > u[2][int(s.get("expose", 0))]) for u in bb),
            "An exposed block has no thickness",
        )
        if kind == "section":
            check(
                np.allclose(d["y"], d["y"][0]),
                "Use a single along-line reference y for the full section",
            )
        if kind == "model":
            check(
                np.isfinite(float(s.get("ve", 8))) and float(s.get("ve", 8)) > 0,
                "Model VE must be positive",
            )
            from paper import scaled_range

            scaled_range([u[2][s.get("expose", 0)] for u in bb], False, s.get("limits"))
        q["blocks"] = len(bb)
        q["contact_count"] = int(sum(a[0][-1] == b[0][0] for a, b in zip(bb, bb[1:])))
        if kind == "model" and "section_y" in s:
            check(
                np.min(d["y"]) <= s["section_y"] <= np.max(d["y"]) and "ends" in s,
                "Define a constant-y trace within the model and supply both ends",
            )
        if kind == "section" and "well_curve" in s:
            w = s["well_curve"]
            check(
                all(present(w.get(t)) for t in ("unit", "short", "name")) and w.get("series"),
                "Identify the well trace and its unit",
            )
            check(
                w["gap_limit"] > 0 and math.isfinite(w["gap_limit"]),
                "Identify the maximum gap to connect",
            )
            lo, hi = w["limits"]
            check(np.isfinite([lo, hi]).all() and lo < hi, "Invalid inset log limits")
            locations = {p["id"]: p["x"] for p in s.get("wells", [])}
            check(set(w["series"]) <= set(locations), "Tie each curve to a well on this section")
            q["inset_log_samples"] = {}
            for name, rows in w["series"].items():
                a = validate_coordinates(rows, "well curve")
                check(
                    np.all(np.diff(a[:, 0]) > 0)
                    and lo <= np.min(a[:, 1]) <= np.max(a[:, 1]) <= hi,
                    "Well curves need increasing depths and finite in-range log values",
                )
                bb0 = [u for u in bb if u[0][0] <= locations[name] <= u[0][-1]]
                check(len(bb0) == 1, "Well curve outside a block or directly on a fault")
                xx, _, zz = bb0[0]
                check(
                    np.interp(locations[name], xx, zz[0]) <= a[0, 0]
                    and a[-1, 0] <= np.interp(locations[name], xx, zz[-1]),
                    "Sample outside correlated depth interval. Check depth reference",
                )
                q["inset_log_samples"][name] = len(a)
        if q["contact_count"]:
            check(
                present(s.get("fault"))
                or (
                    isinstance(s.get("faults"), list)
                    and len(s["faults"]) == q["contact_count"]
                    and all(present(l) for l in s["faults"])
                ),
                "Touching blocks require explicit fault labels. Merge continuous segments instead",
            )
            if q["contact_count"] > 1:
                check(
                    len(s.get("faults", [])) == q["contact_count"],
                    "Label every fault from left to right",
                )
        for loc in s.get("wells", []):
            check(
                sum(x[0] <= loc["x"] <= x[-1] for x, y, z in bb) == 1,
                "A well is outside a block or directly on a fault",
            )
    elif kind in ("slice", "map", "seismic"):
        check(
            present(s.get("field")) and present(s.get("unit")),
            "Provide attribute and unit. Use '1' for dimensionless",
        )
        if kind in ("slice", "map"):
            check(
                present(s.get("crs")) and type(s.get("north_up")) is bool,
                "Supply grid reference and declare whether y points north",
            )
        if kind == "slice":
            check(
                1 <= len(s["levels"]) <= 4 and len(set(s["levels"])) == len(s["levels"]),
                "One to four distinct slice levels required",
            )
            check(
                present(s.get("level_name")) and present(s.get("level_unit")),
                "Specify vertical domain and unit",
            )
            check(
                s.get("slice_mode") in ("time", "depth", "horizon", "stratal"),
                "Specify slice_mode: time, depth, horizon or stratal",
            )
            if s["slice_mode"] in ("horizon", "stratal"):
                check(
                    present(s.get("reference")), "Name the reference horizon or stratal interval"
                )
            if s["slice_mode"] == "depth":
                check(present(s.get("datum")), "Name the depth reference")
            q["slice_mode"] = s["slice_mode"]
            if s["slice_mode"] in ("time", "depth"):
                check(
                    all(type(v) in (int, float) and math.isfinite(v) for v in s["levels"]),
                    "Numeric slice levels required",
                )
        if kind == "seismic":
            check(
                s.get("palette", "standard") in ("standard", "gray"), "Unsupported seismic palette"
            )
            check(
                present(s.get("yname")) and present(s.get("yunit")) and present(s.get("polarity")),
                "Supply seismic domain, unit and polarity convention",
            )
        x, y, _ = grid(d, "s0" if kind == "slice" else "value")
        q["grid_nx_ny"] = [len(x), len(y)]
        arrays = [d[f"s{i}"] for i in range(len(s["levels"]))] if kind == "slice" else [d["value"]]
        from paper import scaled_range

        scaled_range(arrays, s.get("diverging", kind == "seismic"), s.get("limits"))
        if kind == "seismic" and s.get("picks"):
            check(len(s["picks"]) <= 4, "Use at most four interpretive boundaries per pair")
            for pick in s["picks"]:
                check(
                    present(pick.get("name")) and present(pick.get("basis")) and pick.get("parts"),
                    "Label every interpretation and state its source",
                )
                check(
                    pick.get("style", "solid") in ("solid", "dashed", "dashdot", "dotted"),
                    "Invalid pick linestyle",
                )
                end = -np.inf
                for part in pick["parts"]:
                    arr = validate_coordinates(part, "pick")
                    check(
                        arr[0, 0] >= end
                        and np.all(np.diff(arr[:, 0]) > 0)
                        and arr[0, 0] >= x[0]
                        and arr[-1, 0] <= x[-1]
                        and np.min(arr[:, 1]) >= y[0]
                        and np.max(arr[:, 1]) <= y[-1],
                        "Interpretation x must increase within the same section bounds, and y must match its vertical domain",
                    )
                    end = arr[-1, 0]
            q["interpreted_segments"] = [len(p["parts"]) for p in s["picks"]]
        if kind in ("map", "slice"):
            if "section" in s:
                validate_coordinates(s["section"], "section")
            if kind == "slice":
                check(
                    not s.get("faults"),
                    "Specify interpreted faults on a map. Do not assume a single trace across slices",
                )
            for fault in s.get("faults", []):
                check(present(fault.get("id")), "Missing fault name")
                validate_coordinates(fault["path"], fault["id"])
            if "contour_step" in s:
                check(
                    np.isfinite(s["contour_step"]) and s["contour_step"] > 0,
                    "Invalid contour step",
                )
            points = list(s.get("section", [])) + [
                p for f in s.get("faults", []) for p in f["path"]
            ]
            check(
                all(x.min() <= a <= x.max() and y.min() <= b <= y.max() for a, b in points),
                "Overlay outside map bounds",
            )
    elif kind == "scatter":
        check(
            all(present(s.get(k)) for k in ("xlabel", "ylabel", "xunit", "yunit")),
            "Label both axes including units",
        )
        check(
            not s.get("group_marginals") or s.get("marginals"),
            "Grouped histograms require marginals",
        )
        check(
            isinstance(s.get("groups"), dict)
            and all(present(e) for e in s["groups"].values())
            and set(s["groups"]) == set(d["group"])
            and len(s["groups"]) <= 6,
            "Map all observed group codes, and only those, to labels (max 6)",
        )
        check(s.get("yscale", "linear") in ("linear", "log"), "Unsupported y scale")
        check(s.get("yscale") != "log" or np.min(d["y"]) > 0, "Nonpositive y on log scale")
        if "errors" in s:
            for axis in ("x", "y"):
                if axis not in s["errors"]:
                    continue
                er = d[s["errors"][axis]]
                check(
                    np.isfinite(er).all() and np.min(er) >= 0,
                    "Uncertainties must be finite and nonnegative",
                )
                if axis == "y" and s.get("yscale") == "log":
                    check(np.min(d["y"] - er) > 0, "Error bar would cross zero on log y")
            q["error_bars"] = s["errors"]
        if s.get("fit"):
            check(
                s["fit"] in ("ols", "ols-log10")
                and len(d["x"]) >= 4
                and np.ptp(d["x"]) > 0
                and np.ptp(d["y"]) > 0,
                "Fit requires a supported method, at least four observations and variation on both axes",
            )
            check(
                (s.get("yscale") == "log") == (s["fit"] == "ols-log10"),
                "Use ols-log10 with log y, or ols with linear y",
            )
    locs = s.get("wells", [])
    check(len({l["id"] for l in locs}) == len(locs), "Duplicate well id")
    for loc in locs:
        check(present(loc.get("id")), "Missing well id")
        check(d["x"].min() <= loc["x"] <= d["x"].max(), "Well x outside plot")
        if kind in ("map", "model", "slice"):
            check(d["y"].min() <= loc["y"] <= d["y"].max(), "Well y outside plot")
    return s, d, q
