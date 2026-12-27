"""Compare figure-weighted and article-balanced descriptive medians.

This is a sensitivity check, not an independent held-out validation or a test
of differences between journals. All panels of a numbered figure count once.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import csv
import io
import statistics
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "evidence/figures.csv"
PROFILE = ROOT / "skills/geology-image/references/profile.json"
TARGET = ROOT / "evidence/sensitivity.csv"
FIELDS = ("aspect", "paper", "chroma", "edge")
median = statistics.median


def values(rows, k):
    return [float(a[k]) for a in rows]


def summarize():
    base = json.loads(PROFILE.read_text(encoding="utf-8"))
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for kind in base["categories"]:
        for group in ["ALL", "CN", "INT"]:
            r = [x for x in rows if x["kind"] == kind and (group == "ALL" or x["group"] == group)]
            articles = defaultdict(list)
            for x in r:
                articles[x["doi"].casefold()].append(x)
            if not r:
                continue
            journals = {x["journal"] for x in r}
            rec = {
                "kind": kind,
                "region": group,
                "figures": len(r),
                "articles": len(articles),
                "journals": len(journals),
            }
            for k in FIELDS:
                rec[k + "_by_figure"] = round(median(values(r, k)), 5)
                rec[k + "_by_article"] = round(
                    median(median(values(z, k)) for z in articles.values()), 5
                )
                # This range gauges concentration, it is not a confidence interval.
                cuts = (
                    [median(values([x for x in r if x["journal"] != j], k)) for j in journals]
                    if len(journals) > 1
                    else []
                )
                rec[k + "_omit_one_min"] = round(min(cuts), 5) if cuts else ""
                rec[k + "_omit_one_max"] = round(max(cuts), 5) if cuts else ""
            out.append(rec)
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, list(out[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(out)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    opts = p.parse_args()
    data = summarize()
    if opts.check:
        if TARGET.read_text(encoding="utf-8") != data:
            sys.exit("Sensitivity table changed")
        print("Verified article weighting and leave-one-journal-out ranges")
    else:
        TARGET.write_text(data, encoding="utf-8", newline="\n")
        print(TARGET.name)
