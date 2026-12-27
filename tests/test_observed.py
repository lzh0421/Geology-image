"""Transfer checks on two independently sourced PANGAEA data sets."""
from contextlib import redirect_stdout
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples/observed/inputs"
sys.path.insert(0, str(ROOT / "skills/geology-image/scripts"))
from geofig import render
from specio import read_spec
from review_exports import verify


class ObservationTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder = Path(d.name)

    def draw(self, path, lang="zh"):
        with redirect_stdout(io.StringIO()):
            q = render(
                path, self.folder, lang, dpi=140, formats=("png", "svg"), profile="cn", strict=True
            )
        verify(self.folder / (q["kind"] + ".audit.json"))
        return q

    def test_dove_coverage(self):
        f = DATA / "well.json"
        s, d, raw = read_spec(f)
        self.assertIs(s["synthetic"], False)
        self.assertNotIn("beds", s)
        self.assertEqual(raw["row_count"], 3850)
        self.assertEqual(
            [raw["missing"][k] for k in ("gr", "u", "k", "th", "vp", "atr")],
            [0, 0, 0, 0, 2400, 2920],
        )
        self.assertEqual([d["gr"][0], d["gr"][-1]], [52.47084, 77.27972])
        q = self.draw(f)
        self.assertEqual(q["marked_null_ranges"], {"vp": [[0.42, 44.4]], "atr": [[0.42, 56.36]]})
        self.assertEqual(q["track_segments"]["atr"], 1)
        self.assertEqual((self.folder / "well.svg").read_text(encoding="utf-8").count("无读数"), 2)

    def test_bakken_one_pressure(self):
        f = DATA / "scatter.json"
        with f.with_suffix(".csv").open(encoding="utf-8") as h:
            rows = list(csv.DictReader(h))
        self.assertEqual(len(rows), 17)
        self.assertEqual(len(set(r["sample"] for r in rows)), 17)
        self.assertEqual(set(float(r["pressure_MPa"]) for r in rows), {3.4})
        self.assertTrue(all(r["sample"].endswith("_" + r["group"]) for r in rows))
        q = self.draw(f, "en")
        self.assertIs(q["synthetic"], False)
        self.assertTrue(q["sparse_symbols"])
        self.assertEqual(q["legend_columns"], 5)
        self.assertEqual(q["groups"], {"LLP": 4, "UBS": 1, "MB": 5, "LBS": 2, "TF": 5})
        self.assertEqual(q["data_bounds"]["y"], [0.000391, 85.6])
        self.assertNotIn("fit", q)
        self.assertNotIn("marginal_bins", q)

    def test_singleton_and_nulls(self):
        s = json.loads((DATA / "well.json").read_text(encoding="utf-8"))
        s.update(
            synthetic=True, well="Test", tracks=s["tracks"][:1], depth_step=2, caption="Test log"
        )
        s.pop("source")
        f = self.folder / "well.json"
        f.write_text(json.dumps(s), encoding="utf-8")
        a = ["30", "50", "", "", "", "", "", "65", "", "", "", "", "", "80", "90"]
        (self.folder / "well.csv").write_text(
            "depth,gr\n" + "".join(f"{i},{t}\n" for i, t in enumerate(a)), encoding="utf-8"
        )
        q = self.draw(f, "en")
        self.assertEqual(q["track_segments"], {"gr": 3})
        self.assertEqual(q["isolated_readings"], {"gr": [7.0]})
        self.assertEqual(q["marked_null_ranges"], {"gr": [[2, 6], [8, 12]]})
        self.assertIn(
            "Isolated log readings", (self.folder / "well.caption.txt").read_text(encoding="utf-8")
        )

    def test_samples_have_priority_over_missing_label(self):
        s = json.loads((DATA / "well.json").read_text(encoding="utf-8"))
        s.update(
            synthetic=True,
            well="Demo",
            tracks=s["tracks"][:1],
            depth_step=1,
            caption="Demonstration",
        )
        s.pop("source")
        s["tracks"][0]["samples"] = {"name": "Separate series", "values": [[3, 40]]}
        f = self.folder / "well.json"
        f.write_text(json.dumps(s), encoding="utf-8")
        (self.folder / "well.csv").write_text(
            "depth,gr\n0,32\n1,33\n2,\n3,\n4,\n5,69\n6,70\n", encoding="utf-8"
        )
        q = self.draw(f, "en")
        self.assertNotIn("marked_null_ranges", q)
        self.assertEqual(q["sample_counts"]["gr"], 1)


if __name__ == "__main__":
    unittest.main()
