"""Create synthetic LAS, CSV and XLSX inputs for the bilingual import tutorials."""
from pathlib import Path
import argparse
import csv
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/geology-image/scripts"))
from demo_data import make_demo
from prepare import xlsx_module


def make_practice(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"Choose an unused practice directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "practice"
        well, scatter = make_demo(root / "source", ["well", "scatter"])
        with well.with_suffix(".csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        with (root / "T-02.las").open("w", encoding="ascii") as stream:
            stream.write(
                "~Version Information\nVERS. 2.0 : LAS version\nWRAP. NO : One record per row\n"
                "~Well Information\n"
                f"STRT.M {rows[0]['depth']} : Start depth\n"
                f"STOP.M {rows[-1]['depth']} : Stop depth\n"
                "STEP.M 0.25 : Depth step\nNULL. -999.25 : Missing value\n"
                "WELL. T-02 : Synthetic example only\n"
                "~Curve Information\nTVDSS.M : Subsea vertical depth positive down\n"
                "GR.API : Gamma ray\nRT.OHMM : Resistivity\nPHI.% : Porosity\n"
                "SW.% : Water saturation\n~ASCII\n"
            )
            for row in rows:
                values = [row[k] or "-999.25" for k in ("depth", "gr", "rt", "phi", "sw")]
                stream.write(" ".join(values) + "\n")

        library = xlsx_module()
        wb = library.Workbook()
        sheet = wb.active
        sheet.title = "Samples"
        sheet.append(["Synthetic training table / 合成练习数据"])
        headers = ["Porosity_pct", "Permeability_mD", "UnitCode"]
        sheet.append(headers)
        sheet.freeze_panes = "A3"
        for letter, width in zip("ABC", [26, 23, 16]):
            sheet.column_dimensions[letter].width = width
        with scatter.with_suffix(".csv").open(encoding="utf-8", newline="") as source, (
            root / "cores.csv"
        ).open("w", encoding="utf-8", newline="") as dst:
            csv_out = csv.writer(dst)
            csv_out.writerow(headers)
            for item in csv.DictReader(source):
                csv_out.writerow([item["x"], item["y"], item["group"]])
                sheet.append([float(item["x"]), float(item["y"]), item["group"]])
        wb.save(root / "cores.xlsx")
        wb.close()
        root.rename(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    try:
        print("Synthetic files:", make_practice(parser.parse_args().out))
    except (OSError, ImportError, ValueError) as exc:
        sys.exit(str(exc))
