"""Checks use files on disk, comparing independent physics/geometry invariants."""
from contextlib import redirect_stdout
import csv
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

import numpy as np
from scipy.stats import linregress

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "geology-image" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from geofig import render
from demo_data import make_demo, KINDS
from specio import read_spec, grid, blocks, file_hash
from inspect_figures import measure, duplicate


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name)
        cls.inputs = cls.base / "data"
        make_demo(cls.inputs)
        cls.results = {}
        with redirect_stdout(io.StringIO()):
            for kind in KINDS:
                cls.results[kind] = render(
                    cls.inputs / (kind + ".json"),
                    cls.base / "out",
                    "en",
                    dpi=116,
                    formats=("png", "svg"),
                    strict=True,
                )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def spec(self, kind, change=None, mutate=None):
        src = self.inputs / (kind + ".json")
        if not change and not mutate:
            return src
        work = self.base / self._testMethodName
        work.mkdir(exist_ok=True)
        data = src.with_suffix(".csv")
        out = work / src.name
        o = json.loads(src.read_text(encoding="utf8"))
        if change:
            change(o)
        out.write_text(json.dumps(o), encoding="utf8")
        if mutate:
            with data.open(newline="", encoding="utf8") as f:
                rows = list(csv.reader(f))
            mutate(rows)
            with (work / data.name).open("w", newline="", encoding="utf8") as f:
                csv.writer(f).writerows(rows)
        else:
            shutil.copyfile(data, work / data.name)
        return out

    def reject(self, kind, msg, change=None, mutate=None):
        with self.assertRaisesRegex(ValueError, msg):
            read_spec(self.spec(kind, change, mutate))

    def test_all_files_editable(self):
        for k, q in self.results.items():
            with self.subTest(kind=k):
                self.assertEqual(q["warnings"], [])
                self.assertTrue(q["synthetic"])
                self.assertGreaterEqual(q["min_font_pt"], 6)
                for fname, h in q["outputs"].items():
                    self.assertEqual(file_hash(self.base / "out" / fname), h)
                root = ET.parse(self.base / "out" / (k + ".svg"))
                ts = root.findall(".//{http://www.w3.org/2000/svg}text")
                self.assertGreater(len(ts), 4)
                self.assertIn("SYNTHETIC", " ".join(t.text or "" for t in ts))
                self.assertFalse(any(a.tag.endswith("}script") for a in root.iter()))

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            make_demo(self.inputs)
        with self.assertRaises(FileExistsError):
            render(self.spec("well"), self.base / "out", "en")

    def test_reference_integrity(self):
        self.reject("well", "real-data source", lambda o: o.update(synthetic=False))
        self.reject("well", "source", lambda o: o.update(synthetic=False, source="  "))
        self.reject("well", "synthetic", lambda o: o.update(synthetic=0))
        self.reject("well", "local CSV", lambda o: o.update(data="../escape.csv"))
        self.reject("well", "duplicate column", mutate=lambda a: a[0].__setitem__(1, "depth"))
        self.reject("map", "horizontal_unit", lambda o: o.update(horizontal_unit="deg"))
        self.reject("section", "depth_unit", lambda o: o.pop("depth_unit"))
        self.reject("map", "attribute and unit", lambda o: o.update(unit=" "))

    def test_well_segments(self):
        q = self.results["well"]
        self.assertTrue(q["depth_increases_down"])
        self.assertGreater(q["sample_counts"]["phi"], 10)
        self.assertEqual([q["missing"][v] for v in ["rt", "sw"]], [27, 27])
        self.assertEqual(q["track_segments"], dict(gr=1, rt=2, phi=1, sw=2))
        self.assertEqual(q["track_scales"][1], "log")
        gap = self.spec("well", mutate=lambda r: r.__delitem__(slice(50, 60)))
        self.assertEqual(read_spec(gap)[2]["gap_breaks"], 1)

    def test_invalid_logs(self):
        self.reject("well", "nonpositive", mutate=lambda a: a[3].__setitem__(2, "0"))
        self.reject("well", "would be clipped", mutate=lambda a: a[3].__setitem__(1, "-999.25"))
        self.reject("well", "increasing", mutate=lambda a: a[2].__setitem__(0, a[1][0]))
        self.reject("well", "unit", lambda o: o["tracks"][0].update(unit=""))
        self.reject("well", "Beds overlap", lambda o: o["beds"][1].update(top=o["beds"][0]["top"]))
        self.reject(
            "well",
            "Sample outside",
            lambda o: o["tracks"][2]["samples"]["values"][0].__setitem__(0, 1.0),
        )
        self.reject(
            "section",
            "depth reference",
            lambda o: o["well_curve"]["series"]["T-02"][0].__setitem__(0, 1.0),
        )
        self.reject("well", "Invalid depth_step", lambda o: o.update(depth_step=-1))

    def test_section(self):
        s, d, _ = read_spec(self.spec("section"))
        b1, b2 = blocks(s, d)
        self.assertEqual(b1[0][-1], b2[0][0])
        np.testing.assert_allclose(b2[2][:, 0] - b1[2][:, -1], 65, atol=1e-5, rtol=0)
        q = self.results["section"]
        self.assertEqual(q["fault_count"], 1)
        xmin, xmax, zmin, zmax = q["section_limits"]
        self.assertAlmostEqual(
            q["vertical_exaggeration"], (xmax - xmin) * 1000 * 65 / (158 * (zmax - zmin)), places=4
        )

    def test_fault_interpretation(self):
        self.reject("section", "Surfaces cross", mutate=lambda a: a[1].__setitem__(4, "1200"))
        self.reject("model", "directly on a fault", lambda o: o["wells"][0].update(x=5.4))
        self.reject("section", "explicit fault", lambda o: o.pop("fault"))
        self.reject("model", "Duplicate well", lambda o: o["wells"].append(o["wells"][0]))
        self.reject("model", "CRS", lambda o: o.pop("crs"))
        self.assertEqual(self.results["model"]["plotted_wells"], 5)

    def test_map_to_well_to_block(self):
        ms, md, _ = read_spec(self.spec("map"))
        bs, bd, _ = read_spec(self.spec("model"))
        ws, wd, _ = read_spec(self.spec("well"))
        ss, sd, _ = read_spec(self.spec("section"))
        self.assertEqual(ms["wells"][:5], ss["wells"])
        sl, _, _ = read_spec(self.spec("slice"))
        self.assertEqual(sl["wells"], ss["wells"])
        self.assertEqual(ms["section"], sl["section"])
        self.assertEqual([ms["section"][0][1], ms["section"][1][1]], [bs["section_y"]] * 2)
        ts = np.array(ss["well_curve"]["series"][ws["well"]])
        np.testing.assert_allclose(ts[:, 0], wd["depth"], atol=1e-7)
        np.testing.assert_allclose(ts[:, 1], wd["gr"], atol=1e-7)
        self.assertEqual(ss["wells"], bs["wells"])
        x, y, val = grid(md, "value")
        self.assertEqual(self.results["map"]["axis_ratio"], 1)
        self.assertAlmostEqual(self.results["map"]["bar_fraction_x"], 2 / 9)
        well = next(l for l in ms["wells"] if l["id"] == ws["well"])
        b = ws["beds"][1]
        self.assertAlmostEqual(
            b["base"] - b["top"], val[y == well["y"], x == well["x"]][0], places=4
        )
        # Intersections of both grids only. At a fault the horizons differ, but thickness is continuous here.
        for xx, yy, zz in blocks(bs, bd):
            xi = np.searchsorted(x, xx)
            yi = np.searchsorted(y, yy)
            np.testing.assert_allclose(val[np.ix_(yi, xi)], zz[2] - zz[1], atol=2e-6, rtol=0)

    def test_invalid_grids(self):
        self.reject("map", "duplicate", mutate=lambda a: a[2].__setitem__(slice(0, 2), a[1][:2]))
        self.reject("map", "incomplete", mutate=lambda a: a.pop())
        self.reject("map", "Coordinate", mutate=lambda a: a[1].__setitem__(0, ""))
        self.reject("map", "Repeated vertex", lambda o: o.update(section=[[0, 2], [0, 2]]))
        self.reject("map", "outside map", lambda o: o["faults"][0]["path"][1].__setitem__(0, 54))
        self.reject("map", "Color limits clip", lambda o: o.update(limits=[0, 5]))
        self.reject("slice", "symmetric", lambda o: o.update(limits=[-1, 0.99]))
        self.reject("slice", "vertical domain", lambda o: o.pop("level_unit"))
        self.reject("slice", "reference", lambda o: o.update(slice_mode="stratal"))

    def test_seismic_tie(self):
        a, d, _ = read_spec(self.spec("seismic"))
        b, m, _ = read_spec(self.spec("slice"))
        x, t, amp = grid(d, "value")
        self.assertEqual(a["limits"], b["limits"])
        texts = [
            t.text
            for t in ET.parse(self.base / "out" / "slice.svg").findall(
                ".//{http://www.w3.org/2000/svg}text"
            )
        ]
        for lev in b["levels"]:
            self.assertIn(f"TWT  {lev} ms", texts)
        self.assertEqual(self.results["seismic"]["interpreted_segments"], [2, 2])
        self.assertEqual(self.results["seismic"]["amplitude_panels"], 2)
        self.assertTrue(self.results["seismic"]["vertical_increases_down"])
        for i, level in enumerate(b["levels"]):
            xx, y, z = grid(m, "s" + str(i))
            xshared, ia, ib = np.intersect1d(x, xx, return_indices=True)
            self.assertGreater(len(xshared), 80)
            np.testing.assert_allclose(
                amp[np.where(t == level)[0][0], ia],
                z[np.where(y == 3.0)[0][0], ib],
                rtol=0,
                atol=1e-6,
            )
        self.reject("seismic", "polarity", lambda o: o.pop("polarity"))
        self.reject(
            "seismic",
            "vertical domain",
            lambda o: o["picks"][0]["parts"][0][0].__setitem__(1, 2600),
        )

    def test_scatter_independent_fit(self):
        s, d, _ = read_spec(self.spec("scatter"))
        q = self.results["scatter"]
        f = linregress(d["x"], np.log10(d["y"]))
        self.assertEqual(q["groups"], {"0": 72, "1": 56})
        self.assertEqual(q["fit"]["n"], 128)
        for name, n in q["groups"].items():
            self.assertEqual(sum(q["histogram_counts"][name]["x"]), n)
            self.assertEqual(sum(q["histogram_counts"][name]["y"]), n)
        self.assertEqual(q["fit"]["response"], "log10(y)")
        self.assertAlmostEqual(f.slope, q["fit"]["slope"], places=12)
        self.assertAlmostEqual(f.intercept, q["fit"]["intercept"], places=12)
        self.assertAlmostEqual(f.rvalue**2, q["fit"]["R2"], places=12)
        self.reject("scatter", "Nonpositive", mutate=lambda a: a[2].__setitem__(1, "0"))
        self.reject("scatter", "ols-log10", lambda o: o.update(fit="ols"))
        self.reject("scatter", "explicit meaning", lambda o: o.update(errors={"y": "ey"}))

    def test_scatter_uncertainty_no_fit(self):
        def mutate(rows):
            rows[0].append("se")
            for r in rows[1:]:
                r.append(str(0.08 * float(r[1])))

        f = self.spec(
            "scatter", lambda o: o.update(errors={"y": "se", "meaning": "1 SE"}, fit=None), mutate
        )
        with redirect_stdout(io.StringIO()):
            q = render(f, self.base / "se", "en", dpi=100, formats=("svg",), strict=True)
        self.assertNotIn("fit", q)
        self.assertIn(
            "1 SE", (self.base / "se" / "scatter.caption.txt").read_text(encoding="utf8")
        )

    def test_type_profiles(self):
        for name, small, big, panel, size in [("nature", 5, 7, "a", 8), ("gsa", 7, 12, "A", 13)]:
            with redirect_stdout(io.StringIO()):
                q = render(
                    self.spec("slice"),
                    self.base / name,
                    "en",
                    profile=name,
                    dpi=96,
                    formats=("svg",),
                    strict=True,
                )
            self.assertGreaterEqual(q["min_font_pt"], small)
            self.assertLessEqual(q["max_font_pt"], big)
            self.assertEqual(q["panel_labels"][0], panel)
            self.assertEqual(q["panel_font_pt"][0], size)

    def test_layout_warnings_in_strict_mode(self):
        s = self.spec("map", lambda cfg: cfg["wells"][0].update(id="bad" * 100))
        out = self.base / "strict"
        with self.assertRaisesRegex(ValueError, "Layout review"):
            render(s, out, "en", dpi=96, formats=("png",), strict=True)
        self.assertEqual(list(out.iterdir()), [])

    def test_measurement(self):
        row = dict(id="one", doi="10.1/test", figure=1, **measure(self.base / "out" / "well.png"))
        self.assertGreater(row["edge"], 0)
        self.assertEqual(duplicate(dict(row, doi="10.1/TEST"), [row]), ("number", "one"))
        self.assertEqual(duplicate(dict(row, figure=2), [row]), ("file", "one"))
        self.assertEqual(duplicate(dict(row, figure=3, sha256="f" * 64), [row]), ("near", "one"))


if __name__ == "__main__":
    unittest.main()
