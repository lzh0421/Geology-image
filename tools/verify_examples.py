"""Re-open shipped examples and verify the documented cross-figure ties.

Run in the full repository. Pass --plates with a high resolution directory
containing zh, en and observed to check a separate print package as well.
"""
from pathlib import Path
from collections import Counter
import argparse
import csv
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/geology-image/scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
from review_exports import verify
from specio import read_spec
from style_study import accepted, describe, REFERENCE, compare
from scipy.stats import linregress
import numpy as np


def require(a, message):
    if not a:
        raise ValueError(message)


def get(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def check_set(root, lang, observed=False, pdf=True):
    directory = root / lang
    inputs = (root if observed else directory) / "inputs"
    audits = sorted(directory.glob("*.audit.json"))
    n = 2 if observed else 8
    require(len(audits) == n, f"Missing plates in {lang}")
    summaries = {}
    for audit in audits:
        q = get(audit)
        verify(audit, pdf)
        k = q["kind"]
        require(
            q["lang"] == lang and q["profile"] == ("cn" if lang == "zh" else "nature"),
            "Language or profile changed",
        )
        if k == "mechanism":
            require(q["conceptual"] and not q["observations"], "Schematic metadata changed")
            require(
                q["stages"] == 3
                and q["legend"] == "separate"
                and q["outlet"] == "left"
                and q["no_title"],
                "Flow geometry changed",
            )
        else:
            s, d, r = read_spec(inputs / (k + ".json"))
            for key in r:
                if key != "warnings":
                    require(q[key] == r[key], f"{lang} {k} {key} differs from its input")
            require(q["synthetic"] is not observed, "Provenance changed")
        summaries[k] = q
    require(len(summaries) == n, "Duplicate kind")
    return summaries


def cross_checks(root, lang, data):
    d = root / lang / "inputs"

    def table(k):
        with (d / (k + ".csv")).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def xy(r):
        return float(r["x"]), float(r["y"])

    well = get(d / "well.json")
    section = get(d / "section.json")
    maps = get(d / "map.json")
    cells = get(d / "slice.json")
    model = get(d / "model.json")
    wells = section["wells"]
    require(
        wells == maps["wells"][:5] == model["wells"] == cells["wells"], "Well positions differ"
    )
    require(
        maps["section"] == cells["section"] == [[0, 3], [9, 3]] and model["section_y"] == 3,
        "Section location changed",
    )
    logs = table("well")
    pairs = section["well_curve"]["series"][well["well"]]
    require(len(pairs) == len(logs) == 724, "T-02 sampling changed")
    np.testing.assert_allclose(
        pairs, [[float(r["depth"]), float(r["gr"])] for r in logs], rtol=0, atol=1e-6
    )
    bed = well["beds"][1]
    depth = bed["base"] - bed["top"]
    mapped = next(float(r["value"]) for r in table("map") if xy(r) == (3.35, 3.0))
    require(math.isclose(depth, mapped, abs_tol=1e-5), "T-02 thickness differs")

    def fault(k):
        return {
            int(r["block"]): [float(r["z" + str(i)]) for i in range(6)]
            for r in table(k)
            if xy(r) == (5.4, 3.0)
        }

    throws = fault("model")
    require(throws == fault("section") and set(throws) == {0, 1}, "Fault ties differ")
    np.testing.assert_allclose(np.array(throws[1]) - throws[0], 65, atol=1e-5, rtol=0)
    amp = {xy(r): float(r["value"]) for r in table("seismic")}
    ties = []
    for r in table("slice"):
        x, y = xy(r)
        if y != 3:
            continue
        for i, t in enumerate(cells["levels"]):
            if (x, t) in amp:
                require(float(r["s" + str(i)]) == amp[(x, t)], f"Mismatch at {x} km and {t} ms")
                ties.append((t, x))
    require(
        Counter(t for t, _ in ties) == Counter({t: 91 for t in [1912, 1952, 1992, 2032]}),
        "Wrong tie count",
    )
    require(
        data["seismic"]["color_limits"] == data["slice"]["color_limits"] == [-0.45, 0.45],
        "Amplitude limits differ",
    )
    points = table("scatter")
    fit = linregress([float(r["x"]) for r in points], np.log10([float(r["y"]) for r in points]))
    qfit = data["scatter"]["fit"]
    require(len(points) == 128 and qfit["n"] == len(points), "Scatter count differs")
    np.testing.assert_allclose(
        [qfit["intercept"], qfit["slope"], qfit["R2"]],
        [fit.intercept, fit.slope, fit.rvalue**2],
        rtol=1e-10,
    )
    print(
        lang,
        "T-02 GR",
        len(pairs),
        "thickness",
        round(mapped, 5),
        "m, F1 65 m, tie points",
        len(ties),
        "R2",
        round(fit.rvalue**2, 6),
    )


def validation():
    rows = accepted([ROOT / "evidence/figures.csv"])
    profile = get(REFERENCE)
    require(describe(rows) == profile, "Reference profile changed")
    require(
        max(Counter(row["doi"].lower() for row in rows).values()) <= 8, "Per-paper cap exceeded"
    )
    require(
        len(set(int(row["review_index"]) for row in rows)) == len(rows), "Duplicate review number"
    )
    print("Verified", len(rows), "numbered figures from", profile["articles"], "papers")
    n = 0
    for kind, stages in get(ROOT / "evidence/comparison.json").items():
        for name, record in stages.items():
            p = (ROOT / record["source"]).resolve()
            require(p.is_relative_to(ROOT), "Unsafe path")
            z = compare(p, kind, profile)
            require(z["measurement_sha256"] == record["measurement_sha256"], "A proof changed")
            for key, row in z["metrics"].items():
                original = record["metrics"][key]
                # Permit minor differences caused by local image resampling libraries.
                require(
                    abs(original["value"] - row["value"]) < 0.0002, f"Review {kind} {name} {key}"
                )
                require(original["median"] == row["median"], "Check median")
            n += 1
    require(n == 37, "Expected 35 data proofs and two concept versions")
    print("Re-measured", n, "comparison images")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plates", type=Path)
    ap.add_argument(
        "--skip-pdf",
        action="store_true",
        help="Do not inspect font embedding. PDF file digests still checked.",
    )
    args = ap.parse_args()
    validation()
    for root in [ROOT / "examples"] + ([args.plates] if args.plates else []):
        for lang in ("zh", "en"):
            generated = check_set(root, lang, False, not args.skip_pdf)
            observed = check_set(root / "observed", lang, True, not args.skip_pdf)
            require(
                observed["well"]["row_count"] == 3850 and observed["scatter"]["row_count"] == 17,
                "Observations changed",
            )
            require("fit" not in observed["scatter"], "Unexpected pooled fit in observed cores")
            cross_checks(root, lang, generated)
            print(root.name, lang, "checked 8 plates and 2 observational examples")
    if args.skip_pdf:
        print("PDF fonts not checked")


if __name__ == "__main__":
    main()
