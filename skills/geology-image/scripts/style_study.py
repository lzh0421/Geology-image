"""Refresh a descriptive style profile or compare a PNG with similar figures.

No requests, model training or copying of artwork. Data from all batches are
deduplicated jointly, including checks across previous baseline catalogues.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse
from collections import Counter
import csv
import json
import math
import re
import numpy as np
from inspect_figures import measure, duplicate

KINDS = {
    "well": "单井与垂向柱状",
    "section": "地质剖面与连井",
    "map": "平面与地图",
    "slice": "切片与层位属性",
    "scatter": "散点与交会",
    "model": "三维模型与块体",
    "seismic": "地震与物探剖面",
    "mechanism": "机理与过程",
    "series": "曲线、频数与时序",
    "photo": "岩心、野外与显微影像",
    "mixed": "混合与其他",
}
METRICS = ("aspect", "paper", "chroma", "edge", "dark", "span_x", "span_y")
REFERENCE = Path(__file__).resolve().parent.parent / "references" / "profile.json"


def accepted(paths):
    rows = []
    used = set()
    for f in paths:
        with Path(f).open(newline="", encoding="utf-8-sig") as stream:
            for n, r in enumerate(csv.DictReader(stream), 2):
                if r.get("duplicate"):
                    continue
                if (
                    not r["id"]
                    or r["id"] in used
                    or r["kind"] not in KINDS
                    or not re.fullmatch(r"10\.\d{4,9}/\S+", r["doi"])
                    or not r["journal"].strip()
                    or int(r["figure"]) < 1
                ):
                    raise ValueError(
                        f"{f.name} row {n}: check id, DOI, figure number, journal and reviewed kind"
                    )
                for k, w in [("sha256", 64), ("phash", 16), ("dhash", 16)]:
                    if not re.fullmatch("[0-9a-f]{" + str(w) + "}", r[k]):
                        raise ValueError(f"Invalid {k} in {r['id']}")
                for k in METRICS:
                    v = float(r[k])
                    if not math.isfinite(v) or v < 0 or (k != "aspect" and v > 1):
                        raise ValueError(f"Invalid {k}")
                if abs(int(r["width"]) / int(r["height"]) - float(r["aspect"])) > 1e-5:
                    raise ValueError(f"Aspect mismatch in {r['id']}")
                why, match = duplicate(r, rows)
                if why:
                    raise ValueError(
                        f"{r['id']} and {match} match by {why}. Review before pooling"
                    )
                rows.append(r)
                used.add(r["id"])
    if not rows:
        raise ValueError("No unique figures")
    return rows


def quartiles(rows):
    return {
        k: [round(float(v), 5) for v in np.percentile([float(r[k]) for r in rows], [25, 50, 75])]
        for k in METRICS
    }


def describe(rows):
    def one(b):
        return dict(figures=len(b), articles=len(set(r["doi"].casefold() for r in b)))

    stats = {}
    for k, zh in KINDS.items():
        z = [r for r in rows if r["kind"] == k]
        if z:
            stats[k] = dict(label=zh, **one(z), q25_median_q75=quartiles(z))

    def grouped(k):
        return {
            j: one([r for r in rows if r.get(k) == j])
            for j in sorted({r.get(k) for r in rows if r.get(k)})
        }

    return dict(
        schema=1,
        **one(rows),
        venues=grouped("journal"),
        groups=grouped("group"),
        year_counts=dict(sorted(Counter(r.get("year") for r in rows if r.get("year")).items())),
        categories=stats,
        interpretation="Descriptive, overlapping article counts. Not journal limits or acceptance scores.",
    )


def compare(path, kind, profile):
    b = profile["categories"][kind]
    m = measure(path)
    out = {}
    for k in METRICS:
        lo, mid, hi = b["q25_median_q75"][k]
        pos = "below_q25" if m[k] < lo else ("above_q75" if m[k] > hi else "middle_half")
        out[k] = dict(value=m[k], q25=lo, median=mid, q75=hi, position=pos)
    return dict(
        kind=kind,
        reference_figures=b["figures"],
        measurement_sha256=m["sha256"],
        metrics=out,
        interpretation="Check the layout at final size. Do not manufacture detail, alter values or mask noise to match a percentile.",
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="job", required=True)
    ag = sub.add_parser("summarize")
    ag.add_argument("catalogues", nargs="+", type=Path)
    ag.add_argument("--out", type=Path)
    ag.add_argument(
        "--verify", type=Path, help="Require exact match to a previously published JSON profile"
    )
    co = sub.add_parser("compare")
    co.add_argument("image", type=Path)
    co.add_argument("--kind", choices=list(KINDS), required=True)
    co.add_argument("--profile", type=Path, default=REFERENCE)
    co.add_argument("--out", type=Path)
    a = parser.parse_args(argv)
    if a.job == "summarize":
        result = describe(accepted(a.catalogues))
        if a.verify:
            if result != json.loads(a.verify.read_text(encoding="utf-8")):
                raise ValueError("Profile mismatch")
            print("Verified", result["figures"], "unique figures,", result["articles"], "articles")
            if not a.out:
                return
    else:
        result = compare(a.image, a.kind, json.loads(a.profile.read_text(encoding="utf8")))
    raw = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with a.out.open("x", encoding="utf-8") as f:
            f.write(raw)
        print(a.out)
    else:
        print(raw, end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, ZeroDivisionError) as exc:
        sys.exit(f"Style study — {exc}")
