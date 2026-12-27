"""Small, original samples for validating the optional local import workflow."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "geology-image" / "scripts")
)
import prepare
from geofig import render
from specio import read_spec

LAS = """~Version Information
VERS. 2.0 : File
WRAP. NO : Single line
~Well Information
STRT.M 1205.0 :
STOP.M 1204.0 :
STEP.M -0.25 :
NULL. -999.25 :
WELL. SAMPLE 1 :
~Curve
DEPT.M : Depth
GR.GAPI : Gamma
RT.OHMM : Resistivity
~A DEPT GR RT
1205.00 77 5
1204.75 72 4
1204.50 80 -999.25
1204.25 92 2
1204.00 62 1
"""


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.las = self.root / "mock.las"
        self.las.write_text(LAS, encoding="utf8")
        self.cfg = self.root / "s.json"
        self.cfg.write_text(
            json.dumps(
                dict(
                    schema=1,
                    kind="scatter",
                    groups={"a": "S1"},
                    xlabel="Permeability",
                    ylabel="Porosity",
                    xunit="mD",
                    yunit="%",
                )
            ),
            encoding="utf8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def use(self, *cmd):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            prepare.main([str(c) for c in cmd])
        return buffer.getvalue().strip()

    def test_las(self):
        info = json.loads(self.use("inspect", self.las))
        self.assertTrue(info["descending"])
        self.assertEqual(info["null"], -999.25)
        path = Path(
            self.use(
                "las",
                self.las,
                "--well",
                "S-1",
                "--datum",
                "MD",
                "--tracks",
                "GR",
                "RT",
                "--log",
                "RT",
                "--synthetic",
                "--caption",
                "Test log",
                "--out",
                self.root / "res",
            )
        )
        s, d, q = read_spec(path)
        self.assertEqual(d["depth"][0], 1204.0)
        self.assertEqual(d["GR"][0], 62.0)
        self.assertEqual(q["missing"]["RT"], 1)
        self.assertEqual(s["tracks"][1]["scale"], "log")
        with redirect_stdout(io.StringIO()):
            r = render(path, self.root / "log", "en", dpi=100, formats=("svg",), strict=True)
        self.assertEqual(2, r["track_segments"]["RT"])
        self.assertTrue(json.loads((path.parent / "import.json").read_text())["reversed"])

    def test_bad_las(self):
        for key, val in [
            ("WRAP. NO", "WRAP. YES"),
            ("STRT.M 1205", "STRT.M 1206"),
            ("NULL. -999.25 :", ""),
            ("DEPT.M :", "TIME.MS :"),
            ("1204.50 80 -999.25", "1204.75 80 -999.25"),
            ("1204.50 80", "1204.50"),
        ]:
            with self.subTest(key=key):
                self.las.write_text(LAS.replace(key, val), encoding="utf8")
                with self.assertRaises(ValueError):
                    self.use("inspect", self.las)

    def convert(self, f, folder="ready", *etc):
        return Path(
            self.use(
                "table",
                f,
                "--spec",
                self.cfg,
                "--bind",
                "x=K",
                "y=Φ",
                "group=Unit",
                "--synthetic",
                "--caption",
                "Test",
                "--out",
                self.root / folder,
                *etc,
            )
        )

    def test_csv(self):
        c = self.root / "demo.csv"
        c.write_text("Unit,Φ,K\na,5,0.2\na,15,23.0\n", encoding="utf8")
        f = self.convert(c)
        s, d, q = read_spec(f)
        self.assertEqual(23.0, d["x"][1])
        self.assertEqual(15.0, d["y"][1])
        with self.assertRaises(ValueError):
            self.convert(c)
        with self.assertRaises(ValueError):
            self.convert(c, "other", "--null", "x=23")
        self.assertFalse((self.root / "other").exists())

    def test_excel(self):
        try:
            Workbook = prepare.xlsx_module().Workbook
        except ImportError:
            self.skipTest("Excel support is optional")
        w = Workbook()
        a = w.active
        a.title = "demo"
        a.append(["synthetic"])
        a.append(["Unit", "Φ", "K"])
        a.append(["a", 15, 3.5])
        a.append(["a", 16, 4])
        f = self.root / "t.xlsx"
        w.save(f)
        p = self.convert(f, "good", "--header", "2", "--sheet", "demo")
        self.assertEqual(read_spec(p)[1]["y"][0], 15.0)
        a["B4"] = "=5+5"
        w.save(f)
        w.close()
        with self.assertRaisesRegex(ValueError, "Formula on row 4"):
            self.convert(f, "fail", "--header", "2", "--sheet", "demo")
        self.assertFalse((self.root / "fail").exists())


if __name__ == "__main__":
    unittest.main()
