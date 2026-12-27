"""Check the installer and the worked LAS, CSV and Excel import instructions."""
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "skills/geology-image/scripts")]
import install_skill
import make_practice
import prepare
from specio import read_spec


def imported(*args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        prepare.main([str(v) for v in args])
    return read_spec(Path(buf.getvalue().strip()))


class TutorialTests(unittest.TestCase):
    def test_installer_is_complete_and_never_replaces_a_skill(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.dict("os.environ", {"CODEX_HOME": d}):
                parent = install_skill.default_parent()
            self.assertEqual(parent, Path(d) / "skills")
            target = install_skill.install(parent, dry_run=True)
            self.assertFalse(parent.exists())
            self.assertEqual(target, install_skill.install(parent))
            files = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
            self.assertEqual(files, install_skill.ENTRIES)
            shipped = {
                p.relative_to(install_skill.SOURCE).as_posix()
                for p in install_skill.SOURCE.rglob("*")
                if p.is_file() and p.suffix in {".md", ".json", ".py", ".txt", ".yaml"}
            }
            self.assertEqual(files, shipped)
            for name in files:
                self.assertEqual(
                    (target / name).read_bytes(), (install_skill.SOURCE / name).read_bytes()
                )
            marker = target / "SKILL.md"
            marker.write_text("custom", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                install_skill.install(parent)
            self.assertEqual(marker.read_text(encoding="utf-8"), "custom")

    def test_tutorial_workflow(self):
        try:
            prepare.xlsx_module()
        except ImportError:
            self.skipTest("The workbook exercise needs openpyxl")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            practice = make_practice.make_practice(root / "practice")
            with self.assertRaises(FileExistsError):
                make_practice.make_practice(practice)
            spec, logs, meta = imported(
                "las", practice / "T-02.las", "--well", "T-02", "--datum", "TVDSS",
                "--tracks", "GR", "RT", "PHI", "SW", "--log", "RT",
                "--synthetic", "--caption", "Synthetic logs", "--out", root / "logs",
            )
            self.assertTrue(spec["synthetic"])
            self.assertEqual(spec["datum"], "TVDSS")
            self.assertEqual(meta["row_count"], 724)
            self.assertEqual(meta["missing"], {"depth": 0, "GR": 0, "RT": 27, "PHI": 0, "SW": 27})
            _, reference, _ = read_spec(practice / "source/well.json")
            for name in ("depth", "GR", "RT", "PHI", "SW"):
                self.assertEqual(list(map(str, logs[name])), list(map(str, reference[name.lower()])))
            spec_path = practice / "source/scatter.json"
            _, original, _ = read_spec(spec_path)
            for ext, options in [("xlsx", ["--sheet", "Samples", "--header", "2"]), ("csv", [])]:
                s, data, report = imported(
                    "table", practice / ("cores." + ext), *options, "--spec", spec_path,
                    "--bind", "x=Porosity_pct", "y=Permeability_mD", "group=UnitCode",
                    "--synthetic", "--caption", "Synthetic cores", "--out", root / ext,
                )
                self.assertTrue(s["synthetic"])
                self.assertEqual(report["row_count"], 128)
                for key in ["x", "y", "group"]:
                    self.assertEqual(list(data[key]), list(original[key]))

    def test_bilingual_readmes_link_each_plate(self):
        for page, lang in [("README.md", "zh"), ("README.en.md", "en")]:
            text = (ROOT / page).read_text(encoding="utf-8")
            for key in ["well", "section", "map", "slice", "scatter", "model", "seismic"]:
                for r in range(1, 5):
                    self.assertIn(f"examples/rounds/r{r}/{key}.png", text)
                self.assertIn(f"examples/{lang}/{key}.png", text)
            for key in ["well", "scatter"]:
                self.assertIn(f"examples/observed/initial/{key}.png", text)
                self.assertIn(f"examples/observed/{lang}/{key}.png", text)
            self.assertIn(f"examples/{lang}/mechanism.png", text)
            for key in ["cover", "core", "seismic", "flow-concept"]:
                self.assertIn(f"media/web/{key}.webp", text)
                self.assertIn(f"media/{key}.png", text)


if __name__ == "__main__":
    unittest.main()
