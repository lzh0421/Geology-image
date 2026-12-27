"""Recreate the two public-data examples with local PANGAEA text exports.

No data collection here. See examples/observed/README.md for DOI, credit,
permissions and field definitions. Outputs are deterministic UTF-8 files.
"""
import argparse
import csv
import io
import hashlib
from pathlib import Path


def require(value, msg):
    if not value:
        raise ValueError(msg)


def records(source, doi, size):
    raw = source.read_bytes()
    print(doi, "SHA-256", hashlib.sha256(raw).hexdigest())
    text = raw.decode("utf-8-sig")
    header, data = text.split("*/", 1)
    require(doi in header and "CC-BY-4.0" in header, "Verify the DOI and source license")
    names, *rows = csv.reader(io.StringIO(data.strip("\r\n")), delimiter="\t")
    require(len(rows) == size and all(len(p) == len(names) for p in rows), "Source changed")
    return names, rows


def select(bakken, dove):
    header, rows = records(bakken, "10.1594/PANGAEA.933114", 136)
    require(
        header == ["Sample ID", "Pc [Mpa]", "Poros [% vol]", "Permeab [mD]"], "Column mismatch"
    )
    ids = {r[0] for r in rows}
    require(len(ids) == 17 and len({(r[0], r[1]) for r in rows}) == 136, "Check repeats")
    pair = [r for r in rows if r[2] and r[3]]
    require(
        len(pair) == 111 and sum(float(r[3]) == 0 for r in pair) == 5,
        "Check censored and missing rows",
    )
    single = [r for r in rows if float(r[1]) == 3.4]
    require(len(single) == len(ids) and {r[0] for r in single} == ids, "Missing sample at 3.4 MPa")
    require(all(r[2] and r[3] and float(r[3]) > 0 for r in single), "Reconsider log scale")
    scatter = [["sample", "pressure_MPa", "x", "y", "group"]]
    scatter += [[*r, r[0].rsplit("_", 1)[1]] for r in single]

    header, rows = records(dove, "10.1594/PANGAEA.995769", 3850)
    use = [0, 5, 6, 7, 8, 9, 2]
    expected = [
        "Depth sed [m]",
        "Gamma [gAPI] (Sum)",
        "K [%]",
        "U [mg/kg]",
        "Th [mg/kg]",
        "Vp [m/s]",
        "ATR [Ohm m]",
    ]
    require(
        all(header[i].startswith(name) for i, name in zip(use, expected)), "Check names and units"
    )
    well = [["depth", "gr", "k", "u", "th", "vp", "atr"]]
    well += [[r[i] for i in use] for r in rows]
    require(
        all(abs(float(r[0]) - (0.42 + n * 0.02)) < 1e-8 for n, r in enumerate(rows)),
        "Depth spacing changed",
    )
    require(
        [sum(not r[i] for r in rows) for i in use] == [0, 0, 0, 0, 0, 2400, 2920], "Recheck nulls"
    )
    return {"scatter": scatter, "well": well}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bakken", type=Path)
    parser.add_argument("dove", type=Path)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path, help="New directory for the two CSVs")
    target.add_argument("--verify", type=Path, help="Compare with an existing inputs directory")
    args = parser.parse_args()
    data = select(args.bakken, args.dove)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    for k, rows in data.items():
        buf = io.StringIO(newline="")
        csv.writer(buf, lineterminator="\n").writerows(rows)
        blob = buf.getvalue().encode("utf-8")
        name = k + ".csv"
        if args.out:
            (args.out / name).write_bytes(blob)
        else:
            require(
                (args.verify / name).read_bytes() == blob,
                f"Values or formatting changed in {name}",
            )
        print(name, len(rows) - 1, "rows", hashlib.sha256(blob).hexdigest())


if __name__ == "__main__":
    main()
