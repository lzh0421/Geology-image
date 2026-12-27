"""Measure locally supplied figures without uploading or modifying them.

Supply a CSV with id, image, doi, figure, journal, kind. Write a new CSV of
derived metrics only. Treat a numbered figure as one observation. This measures
composition, not scientific quality. No captions or file paths are exported.
"""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn


def bits(array):
    return np.packbits(array.reshape(-1).astype("uint8")).tobytes().hex()


def luminance(im, size):
    return np.asarray(im.convert("L").resize(size, Image.Resampling.LANCZOS), dtype="float32")


def measure(path):
    digest = sha256(Path(path).read_bytes()).hexdigest()
    with Image.open(path) as raw:
        im = ImageOps.exif_transpose(raw)
        if "A" in im.getbands() or "transparency" in im.info:
            im = im.convert("RGBA")
            ground = Image.new("RGB", im.size, "white")
            ground.paste(im, mask=im.getchannel("A"))
            im = ground
        elif im.mode != "RGB":
            im = im.convert("RGB")
        w, h = im.size
        if min(w, h) < 32:
            raise ValueError("Too small for figure measurements")
        low = dctn(luminance(im, (32, 32)), norm="ortho")[:8, :8].ravel()
        phash = bits(low > np.median(low[1:]))
        vals = luminance(im, (9, 8))
        dhash = bits(vals[:, 1:] > vals[:, :-1])
        length = 640
        small = im.resize(
            (max(1, round(w * length / max(w, h))), max(1, round(h * length / max(w, h)))),
            Image.Resampling.LANCZOS,
        )
        rgb = np.asarray(small, dtype=np.float32)
        grey = np.asarray(small.convert("L"), dtype=np.float32)
    paper = rgb.min(axis=2) >= 245
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    colour = chroma >= 40
    ink = grey < 80
    edge = np.zeros(grey.shape, dtype=bool)
    edge[1:] |= np.abs(np.diff(grey, axis=0)) >= 38
    edge[:, 1:] |= np.abs(np.diff(grey, axis=1)) >= 38
    nonwhite = (~paper).astype(float)
    widths = []
    for axis in [0, 1]:
        profile = np.mean(nonwhite, axis=axis)
        nz = np.flatnonzero(profile >= 0.01)
        widths.append(float((nz[-1] - nz[0] + 1) / len(profile)) if len(nz) else 0)

    def frac(mask):
        return round(float(mask.mean()), 5)

    return dict(
        sha256=digest,
        phash=phash,
        dhash=dhash,
        width=w,
        height=h,
        aspect=round(w / h, 5),
        paper=frac(paper),
        chroma=frac(colour),
        dark=frac(ink),
        edge=frac(edge),
        span_x=round(widths[0], 5),
        span_y=round(widths[1], 5),
    )


def distance(a, b):
    return (int(a, 16) ^ int(b, 16)).bit_count()


def duplicate(row, prior):
    for p in prior:
        if (
            row["doi"]
            and p["doi"].casefold() == row["doi"].casefold()
            and int(p["figure"]) == int(row["figure"])
        ):
            return "number", p["id"]
        if row["sha256"] == p["sha256"]:
            return "file", p["id"]
        if distance(row["phash"], p["phash"]) <= 5 and distance(row["dhash"], p["dhash"]) <= 8:
            return "near", p["id"]
    return "", ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, help="an earlier metrics CSV")
    args = parser.parse_args()
    accepted, output, ids = [], [], set()
    if args.baseline:
        with args.baseline.open(encoding="utf-8-sig", newline="") as stream:
            accepted = [p for p in csv.DictReader(stream) if not p.get("duplicate")]
            ids.update(p["id"] for p in accepted)
    with args.catalog.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            meta = {k: r[k].strip() for k in ("id", "doi", "figure", "journal", "kind")}
            if not meta["id"] or meta["id"] in ids or int(meta["figure"]) < 1:
                raise ValueError("Expected unique id and positive figure number")
            ids.add(meta["id"])
            path = (args.catalog.parent / r["image"]).resolve()
            if not path.is_relative_to(args.catalog.parent.resolve()):
                raise ValueError("Images must be inside the catalog directory")
            row = {**meta, **measure(path)}
            row["duplicate"], row["matched"] = duplicate(row, accepted)
            if not row["duplicate"]:
                accepted.append(row)
            output.append(row)
    if not output:
        parser.error("empty input")
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    print(f"{sum(not r['duplicate'] for r in output)} new unique figures of {len(output)}")


if __name__ == "__main__":
    main()
