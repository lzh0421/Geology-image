"""Import a local non-wrapped LAS 2 well, or bind an XLSX/CSV table to a figure.
Use 'python prepare.py inspect input.las' to see field names before binding.
No external links, formulas, coordinate transforms or implicit unit conversions.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse
import csv
import math
import json
import re
import tempfile
from contextlib import contextmanager

from specio import read_spec, file_hash, check
from paper import COLOURS


def parse_las(file, encoding="utf-8-sig"):
    """Strict subset of CWLS LAS 2.0 for flat, depth-indexed, space-separated logs."""
    section = None
    meta = {}
    curves = []
    data = []
    with file.open(encoding=encoding) as stream:
        for n, line in enumerate(stream, 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("~"):
                section = s[1:].lstrip()[:1].upper()
                if section == "A" and data:
                    raise ValueError("One LAS data section per import")
                continue
            if section == "A":
                fields = s.split()
                check(len(fields) == len(curves), f"Wrong number of data values on LAS line {n}")
                try:
                    row = list(map(float, fields))
                except ValueError as exc:
                    raise ValueError(f"Non-numeric LAS values on line {n}") from exc
                check(all(math.isfinite(v) for v in row), f"Non-finite LAS values on line {n}")
                data.append(row)
            elif section in ("W", "V", "C"):
                head = s.partition(":")[0]
                m = re.fullmatch(r"\s*([^\s.]+)\s*\.(\S*)\s*(.*)", head)
                check(m, f"Unrecognised LAS header on line {n}")
                name, unit, value = m.groups()
                name = name.upper()
                if section == "C":
                    check(
                        name not in [c[0] for c in curves],
                        "Resolve duplicate LAS mnemonics before import",
                    )
                    curves.append((name, unit))
                elif name in ("VERS", "WRAP", "NULL", "DLM", "STRT", "STOP", "STEP"):
                    check(name not in meta, f"Duplicate LAS header {name}")
                    meta[name] = value.strip()
    check(
        float(meta.get("VERS", 0)) == 2.0 and meta.get("WRAP", "").upper() == "NO",
        "Expected LAS 2.0 with WRAP.NO (one full sample per line)",
    )
    check(
        meta.get("DLM", "SPACE").upper() in ("SPACE", "TAB"),
        "Only whitespace-separated LAS is supported",
    )
    check("NULL" in meta and math.isfinite(float(meta["NULL"])), "The LAS NULL code is required")
    check(
        len(curves) >= 2 and curves[0][0] in ("DEPT", "DEPTH", "MD", "TVD", "TVDSS"),
        "First LAS curve must be depth",
    )
    check(
        curves[0][1].upper() in ("M", "FT", "F"),
        "Depth unit must be explicit in the LAS curve section",
    )
    check(len(data) > 1, "No LAS data")
    null = float(meta["NULL"])
    check(all(row[0] != null for row in data), "Null depth detected")
    if "STRT" in meta and "STOP" in meta:
        for key, value in [("STRT", data[0][0]), ("STOP", data[-1][0])]:
            check(
                math.isclose(float(meta[key]), value, abs_tol=1e-5), f"{key} differs from LAS data"
            )
    reverse = data[-1][0] < data[0][0]
    if reverse:
        data.reverse()
    check(all(a[0] < b[0] for a, b in zip(data, data[1:])), "Mixed or duplicate LAS depths")
    return curves, data, null, reverse


def xlsx_module():
    # CPython may be forbidden to read MIME associations on managed Windows.
    # openpyxl uses only the built-in MIME table for local spreadsheets.
    if sys.platform == "win32":
        import mimetypes

        if not mimetypes.inited:
            try:
                mimetypes.init()
            except PermissionError:
                pass
    import openpyxl

    return openpyxl


@contextmanager
def table(file, sheet=None, header=1, encoding="utf-8-sig"):
    check(header >= 1, "Header row starts at 1")
    wb = stream = None
    try:
        if file.suffix.lower() == ".xlsx":
            wb = xlsx_module().load_workbook(
                file, read_only=True, data_only=False, keep_links=False
            )
            if not sheet:
                check(len(wb.sheetnames) == 1, "Select --sheet from " + ", ".join(wb.sheetnames))
                sheet = wb.sheetnames[0]
            check(sheet in wb.sheetnames, "Unknown worksheet")
            rows = wb[sheet].iter_rows(values_only=True)
        else:
            check(
                file.suffix.lower() == ".csv", "Use a comma-separated .csv or a flat .xlsx table"
            )
            stream = file.open(encoding=encoding, newline="")
            rows = csv.reader(stream)
        for _ in range(header - 1):
            next(rows, None)
        names = [str(v).strip() if v is not None else "" for v in next(rows, [])]
        while names and not names[-1]:
            names.pop()
        check(
            names and all(names) and len(set(names)) == len(names),
            "Header names must be nonempty and unique",
        )
        yield names, rows, sheet
    finally:
        if wb:
            wb.close()
        if stream:
            stream.close()


def assignments(items):
    result = {}
    for item in items:
        key, sep, value = item.partition("=")
        key = key.strip()
        check(
            sep and key and value.strip() and key not in result,
            "Use unique name=value assignments",
        )
        result[key] = value.strip()
    return result


def limits(data, islog):
    lo, hi = min(data), max(data)
    if islog:
        check(lo > 0, "Nonpositive readings in log track. Set the correct NULL or choose linear")
        a = math.floor(math.log10(lo))
        b = max(a + 1, math.ceil(math.log10(hi)))
        return [float(10.0**a), float(10.0**b)]
    spread = hi - lo or max(abs(lo) * 0.1, 1.0)
    step = 10.0 ** math.floor(math.log10(spread / 5))
    a = math.floor((lo - 0.04 * spread) / step) * step
    b = math.ceil((hi + 0.04 * spread) / step) * step
    return [float(f"{a:.10g}"), float(f"{b:.10g}")]


def write_input(out, spec, columns, values, provenance):
    kind = spec["kind"]
    check(not out.exists(), "Choose a new destination for a prepared dataset")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".prepare-") as name:
        root = Path(name)
        child = root / "validated"
        child.mkdir()
        location = child / (kind + ".csv")
        check(location.resolve().parent == child.resolve(), "Invalid figure type")
        spec.update(schema=1, data=location.name)
        with location.open("x", newline="", encoding="utf8") as f:
            wr = csv.writer(f)
            wr.writerow(columns)
            wr.writerows(values)
        jf = location.with_suffix(".json")
        jf.write_text(
            json.dumps(spec, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf8"
        )
        _, _, q = read_spec(jf)
        provenance.update(csv_sha256=q["csv_sha256"], rows=q["row_count"], missing=q["missing"])
        (child / "import.json").write_text(
            json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        child.rename(out)
    return out / jf.name


def import_las(args):
    curves, data, null, reverse = parse_las(args.file, args.encoding)
    names, units = zip(*curves)
    selected = [v.upper() for v in args.tracks]
    log = {v.upper() for v in args.log}
    check(
        len(set(selected)) == len(selected)
        and 1 <= len(selected) <= 6
        and set(selected) <= set(names[1:])
        and log <= set(selected),
        "Select 1–6 available log curves. --log must be a subset",
    )
    indexes = [names.index(n) for n in selected]
    cfg = []
    for k, i in enumerate(indexes):
        values = [row[i] for row in data if row[i] != null]
        check(
            values and units[i],
            f"No data or missing unit for {names[i]}. Supply an explicit CSV schema instead",
        )
        islog = names[i] in log
        cfg.append(
            dict(
                column=names[i],
                short=names[i],
                name=names[i],
                unit=units[i],
                scale="log" if islog else "linear",
                limits=limits(values, islog),
                color=COLOURS[k],
            )
        )
    if names[0] in ("MD", "TVD", "TVDSS"):
        check(
            names[0] == args.datum.split()[0].upper(),
            "The declared datum conflicts with the LAS depth curve",
        )
    spec = dict(
        kind="well",
        caption=args.caption,
        well=args.well,
        datum=args.datum,
        tracks=cfg,
        synthetic=args.synthetic,
        unit="m" if units[0].upper() == "M" else "ft",
    )
    if args.source:
        spec["source"] = args.source
    rows = ([row[0]] + [row[i] if row[i] != null else "" for i in indexes] for row in data)
    return write_input(
        args.out,
        spec,
        ["depth", *selected],
        rows,
        dict(
            input_sha256=file_hash(args.file),
            format="LAS 2.0",
            reversed=reverse,
            tracks=selected,
            null=null,
            range_policy="rounded to include all non-null values",
            transform="no unit conversion",
        ),
    )


def import_table(args):
    spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    check(spec.get("schema") == 1, "Expected a reviewed schema-1 figure specification")
    check(
        not (args.source and spec.get("synthetic") is True),
        "Do not attach example overlays to a real file. Use templates --empty and declare the actual metadata",
    )
    spec.update(synthetic=args.synthetic, caption=args.caption)
    if args.source:
        spec["source"] = args.source
    else:
        spec.pop("source", None)
    rename = assignments(args.bind)
    null = assignments(args.null)
    check(set(null) <= set(rename), "Declare nulls by the target column name")
    with table(args.file, args.sheet, args.header, args.encoding) as (names, rows, sheet):
        check(set(rename.values()) <= set(names), "Column not found. Run inspect to list names")
        indices = [names.index(name) for name in rename.values()]

        def transform():
            for n, row in enumerate(rows, args.header + 1):
                if not any(v is not None and str(v).strip() for v in row):
                    continue
                if len(row) < max(indices) + 1:
                    raise ValueError(f"Short data row {n}")
                out = []
                for key, i in zip(rename, indices):
                    cell = "" if row[i] is None else str(row[i]).strip()
                    check(
                        not cell.startswith("="),
                        f"Formula on row {n}. Provide calculated values explicitly",
                    )
                    if key in null:
                        sentinel = null[key]
                        if cell == sentinel:
                            cell = ""
                        elif cell:
                            try:
                                if float(cell) == float(sentinel):
                                    cell = ""
                            except ValueError:
                                pass
                    out.append(cell)
                yield out

        return write_input(
            args.out,
            spec,
            list(rename),
            transform(),
            dict(
                input_sha256=file_hash(args.file),
                format=args.file.suffix.lower(),
                header=args.header,
                sheet=sheet,
                mapping=rename,
                nulls=null,
                transform="no unit conversion",
            ),
        )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    for mode in ("inspect", "las", "table"):
        p = sub.add_parser(mode)
        p.add_argument("file", type=Path)
        p.add_argument("--encoding", default="utf-8-sig")
        if mode != "las":
            p.add_argument("--sheet")
            p.add_argument("--header", type=int, default=1)
        if mode == "inspect":
            continue
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--caption", required=True)
        who = p.add_mutually_exclusive_group(required=True)
        who.add_argument("--source")
        who.add_argument("--synthetic", action="store_true")
        if mode == "las":
            p.add_argument("--well", required=True)
            p.add_argument("--datum", required=True)
            p.add_argument("--tracks", nargs="+", required=True)
            p.add_argument("--log", nargs="+", default=[])
        else:
            p.add_argument("--spec", type=Path, required=True)
            p.add_argument("--bind", nargs="+", required=True, help="target=source column")
            p.add_argument("--null", nargs="+", default=[], help="target=null_sentinel")
    a = ap.parse_args(argv)
    if a.action == "inspect":
        if a.file.suffix.lower() == ".las":
            c, d, n, r = parse_las(a.file, a.encoding)
            result = dict(curves=c, rows=len(d), null=n, descending=r)
        else:
            with table(a.file, a.sheet, a.header, a.encoding) as (names, rows, sheet):
                result = dict(columns=names, sheet=sheet, rows=sum(bool(row) for row in rows))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(import_las(a) if a.action == "las" else import_table(a))


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, IndexError, ImportError) as exc:
        sys.exit(f"Geology Image — {exc}")
