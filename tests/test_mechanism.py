"""Inspect arrow geometry, not just the figure file name or an image-generation prompt."""
import sys
import tempfile
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
import io
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "geology-image" / "scripts")
)
import mechanism
import paper
from geofig import render


class FlowTests(unittest.TestCase):
    def test_topology(self):
        paper.configure("en")
        for n in (1, 2, 3, 4, 5, 6):
            for outlet in ("left", "right"):
                with self.subTest(n=n, outlet=outlet):
                    p = mechanism.plot(*mechanism.create_spec(n, outlet), "en", None)
                    q = p.q
                    g = q["geometry_mm"]
                    xs = g["fractures_x"]
                    y = g["centre_y"]
                    self.assertEqual(
                        Counter(a["role"] for a in q["arrows"]),
                        {"matrix": 12 * n, "fracture": 2 * n, "wellbore": n},
                    )
                    self.assertEqual(q["legend"], "separate")
                    self.assertTrue(q["no_title"])
                    for arr in q["arrows"]:
                        x1, y1 = arr["start"]
                        x2, y2 = arr["end"]
                        if arr["role"] == "matrix":
                            self.assertEqual(y1, y2)
                            self.assertLess(
                                min(abs(x2 - x) for x in xs), min(abs(x1 - x) for x in xs)
                            )
                        elif arr["role"] == "fracture":
                            self.assertEqual(x1, x2)
                            self.assertLess(abs(y2 - y), abs(y1 - y))
                            self.assertGreater((y2 - y) * (y1 - y), 0)
                        else:
                            self.assertEqual(y1, y)
                            self.assertEqual(y2, y)
                            if outlet == "left":
                                self.assertTrue(
                                    g["open_ellipse_x"] + 2 < x2 < x1 < xs[-1] < g["rounded_cap_x"]
                                )
                            else:
                                self.assertTrue(
                                    g["rounded_cap_x"] < xs[0] < x1 < x2 < g["open_ellipse_x"] - 2
                                )
                    paper.plt.close(p.f)

    def test_svg(self):
        with tempfile.TemporaryDirectory() as name:
            with redirect_stdout(io.StringIO()):
                q = render((3, "left"), Path(name), "en", dpi=136, formats=["svg"], strict=True)
            t = ET.parse(Path(name) / "mechanism.svg")
            vals = {v.text for v in t.findall(".//{http://www.w3.org/2000/svg}text")}
            self.assertEqual(
                vals,
                {
                    "Tight sandstone matrix",
                    "Hydraulic fracture",
                    "Horizontal wellbore",
                    "Matrix inflow",
                    "Fracture flow",
                    "Wellbore flow",
                },
            )
            self.assertTrue(q["conceptual"])
            self.assertFalse(q["observations"])

    def test_range(self):
        for n in (0, 7, -1):
            with self.assertRaises(ValueError):
                mechanism.create_spec(n, "left")
        with self.assertRaises(ValueError):
            mechanism.create_spec(3, "up")


if __name__ == "__main__":
    unittest.main()
