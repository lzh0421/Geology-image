"""Release-level tests of blank forms, style evidence and reopened files."""
from contextlib import redirect_stdout
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "geology-image"
sys.path.insert(0, str(SKILL / "scripts"))
from demo_data import make_demo, KINDS
from empty_specs import blanks
import prepare
from geofig import render
from review_exports import verify
from style_study import describe, accepted, compare, REFERENCE


class ReleaseTests(unittest.TestCase):
    def test_empty_no_contamination(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            paths = blanks(root / "blank", KINDS)
            self.assertEqual(len(paths), 7)
            for f in paths:
                s = json.loads(f.read_text())
                self.assertFalse(s["synthetic"])
                self.assertNotIn("wells", s)
                self.assertIsNone(s["source"])
                self.assertNotIn("fit", s)
                self.assertEqual(len(f.with_suffix(".csv").read_text().splitlines()), 1)
            data = make_demo(root / "example", ["scatter"])[0]
            with self.assertRaisesRegex(ValueError, "example overlays"):
                prepare.main(
                    [
                        "table",
                        str(data.with_suffix(".csv")),
                        "--spec",
                        str(data),
                        "--source",
                        "real",
                        "--caption",
                        "test",
                        "--bind",
                        "x=x",
                        "y=y",
                        "group=group",
                        "--out",
                        str(root / "bad"),
                    ]
                )
            self.assertFalse((root / "bad").exists())

    def test_evidence(self):
        x = accepted([ROOT / "evidence" / "figures.csv"])
        self.assertGreaterEqual(len(x), 1000)
        self.assertEqual(describe(x), json.loads(REFERENCE.read_text(encoding="utf8")))
        self.assertEqual(len(set((k["doi"].casefold(), k["figure"]) for k in x)), len(x))

    def test_reopen_and_detect_changes(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            with redirect_stdout(io.StringIO()):
                render(
                    (3, "right"),
                    out,
                    "en",
                    dpi=120,
                    formats=("png", "pdf", "svg", "tif"),
                    strict=True,
                )
            file = out / "mechanism.audit.json"
            self.assertEqual(len(verify(file)), 5)
            m = compare(
                out / "mechanism.png",
                "mechanism",
                json.loads(REFERENCE.read_text(encoding="utf8")),
            )
            self.assertGreater(m["reference_figures"], 0)
            (out / "mechanism.caption.txt").write_text("modified")
            with self.assertRaisesRegex(ValueError, "changed after export"):
                verify(file)

    def test_well_ids_in_pdf(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("Use the pypdf dependency for font verification")
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            f = make_demo(out / "input", ["map"])[0]
            with redirect_stdout(io.StringIO()):
                render(
                    f, out, "en", dpi=130, formats=("pdf", "svg"), profile="nature", strict=True
                )
            result = verify(out / "map.audit.json", True)
            self.assertIn("fonts embedded", result["map.pdf"])


if __name__ == "__main__":
    unittest.main()
