"""Reopen outputs and verify integrity, dimensions and label text, entirely offline."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from PIL import Image


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_pdf(path, q):
    from pypdf import PdfReader

    doc = PdfReader(path)
    require(len(doc.pages) == 1, "Expected a one-page PDF")
    p = doc.pages[0]
    for value, key in [(p.mediabox.width, "width_mm"), (p.mediabox.height, "height_mm")]:
        require(abs(float(value) * 25.4 / 72 - q[key]) < 0.1, f"PDF {key} mismatch")
    fonts = p["/Resources"]["/Font"].get_object()
    require(bool(fonts), "PDF has no fonts")
    for key, ref in fonts.items():
        f = ref.get_object()
        require(f.get("/Subtype") != "/Type3", f"Unexpected Type 3 font {key}")
        obj = f["/DescendantFonts"][0].get_object() if "/DescendantFonts" in f else f
        desc = obj["/FontDescriptor"].get_object()
        require(
            any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3")),
            f"Unembedded font {key}",
        )
    return p.extract_text()


def verify(audit, pdf=False):
    root = audit.resolve().parent
    q = json.loads(audit.read_text(encoding="utf-8"))
    require(audit.name == q["kind"] + ".audit.json", "Wrong audit name")
    require(not q["warnings"], f"Layout warnings require review in {audit.name}")
    require(q.get("outputs"), "No output hashes")
    results = {}
    needed = []
    if q.get("synthetic"):
        needed.append("合成示例" if q["lang"] == "zh" else "SYNTHETIC")
    if q["kind"] == "mechanism":
        needed += (
            ["基质供气", "缝内流动", "井筒产出"]
            if q["lang"] == "zh"
            else ["Matrix inflow", "Fracture flow", "Wellbore flow"]
        )
    if q.get("kind") == "slice":
        needed += q["panel_labels"]
        needed += q.get("level_captions", [])
    needed += q.get("well_ids", [])
    for name, sha in q["outputs"].items():
        f = (root / name).resolve()
        require(
            f.parent == root and f.name == name and f.name.startswith(q["kind"] + "."),
            "Invalid output name",
        )
        require(
            hashlib.sha256(f.read_bytes()).hexdigest() == sha, f"File changed after export: {name}"
        )
        text = None
        if f.suffix in (".png", ".tif"):
            with Image.open(f) as im:
                im.load()
                for dim, key in zip(im.size, ("width_mm", "height_mm")):
                    require(
                        abs(dim - q[key] * q["render_dpi"] / 25.4) < 2,
                        f"Pixel dimensions differ in {name}",
                    )
                require(
                    all(abs(v - q["render_dpi"]) < 1 for v in im.info.get("dpi", (0, 0))),
                    "DPI mismatch",
                )
                lo, hi = im.convert("L").getextrema()
                require(hi - lo > 20, "Empty raster")
                results[name] = f"{im.width} x {im.height} px"
        elif f.suffix == ".svg":
            rootnode = ET.parse(f).getroot()
            nodes = list(rootnode.iter())
            for elt in nodes:
                require(not elt.tag.endswith("}script"), "SVG contains script")
                for k, val in elt.attrib.items():
                    if k.endswith("href"):
                        require(
                            val.startswith(("#", "data:image/png;base64,")),
                            "Unexpected external SVG resource",
                        )
            for dim in ("width", "height"):
                require(
                    abs(
                        float(rootnode.attrib[dim].removesuffix("pt")) * 25.4 / 72 - q[dim + "_mm"]
                    )
                    < 0.1,
                    "SVG physical size mismatch",
                )
            labels = [a for a in nodes if a.tag.endswith("}text")]
            require(len(labels) > 0, "SVG text was converted to paths")
            text = " ".join("".join(a.itertext()) for a in labels)
            results[name] = f"{len(labels)} text elements"
        elif f.suffix == ".pdf":
            if pdf:
                text = check_pdf(f, q)
                results[name] = "fonts embedded and page size verified"
            else:
                results[name] = "hash only; use --pdf for embedded font checks"
        elif name.endswith(".caption.txt"):
            require(f.read_text(encoding="utf-8").strip(), "Empty caption")
            results[name] = "UTF-8"
        if text is not None:
            norm = lambda s: re.sub(r"\s+", "", s)
            for val in needed:
                require(norm(str(val)) in norm(text), f"Missing label in {name}: {val}")
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument(
        "--pdf", action="store_true", help="Check embedded fonts and text, requires pypdf"
    )
    a = p.parse_args()
    items = sorted(a.folder.glob("*.audit.json"))
    require(items, "No figure audits")
    checks = {f.stem: verify(f, a.pdf) for f in items}
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ImportError, ValueError, OSError, KeyError, ET.ParseError, TypeError) as e:
        sys.exit(f"Review — {e}")
