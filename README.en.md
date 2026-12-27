[中文](README.md) · [**English**](README.en.md)　|　[Installation](docs/install.en.md) · [Tutorials](docs/usage.en.md) · [Before and after](#before-and-after) · [Field data](#field-data) · [Downloads](#downloads-and-verification)

[![Geology Image promotional artwork, from surface relief to buried strata](media/web/cover.webp)](media/cover.png)

# Geology Image

Follow a well from a log to a correlation section and back to a map. Geology Image draws **well logs, cross sections, maps, slices, crossplots, block models and seismic sections** from data. A separate parametric drawing shows flow into a fractured horizontal well.

Describe the task in Codex or run the Python scripts directly. The data plots and parametric schematic run locally without an image API key. Every figure includes a caption and a machine-readable audit so you can check measurements and reproduce your edits.

[**Download the repository**](https://github.com/lzh0421/Geology-image/archive/refs/heads/main.zip) · [Skill only](docs/install.en.md#skill-only) · [14-page atlas, Chinese](docs/atlas.pdf) · [Five revisions, Chinese](docs/iterations.md) · [Index of 1,493 journal figures](evidence/figures.csv)

## Quick start

**In Codex**　If `$skill-installer` is available, paste this request into a conversation. It installs the [skill subdirectory](skills/geology-image). Get the complete repository for practice files, field examples and the offline gallery.

```text
Use $skill-installer to install https://github.com/lzh0421/Geology-image/tree/main/skills/geology-image
Install its scripts/requirements.txt in a dedicated Python 3.10+ environment and run scripts/geofig.py doctor --lang en with that interpreter.
```

Try this in a new conversation. No input file is needed.

> Use $geology-image to plot the synthetic T-02 well, the A–A′ correlation section and a sandstone thickness map. Use English labels at 183 mm. Check the gamma-ray tie, section line and fault. Preserve gaps and supply SVG, PDF, PNG, captions and validation results.

**With Python**　Extract the project and open a terminal alongside `requirements.txt`. Use Python 3.10 or later. The [Windows, macOS and Linux guide](docs/install.en.md) shows how to isolate the dependencies. Use that environment's `python` below.

```sh
python -m pip install -r requirements.txt
python skills/geology-image/scripts/geofig.py doctor --lang en
python skills/geology-image/scripts/geofig.py demo --kind well section map --lang en --profile nature --dpi 180 --strict --out run-first
python skills/geology-image/scripts/review_exports.py run-first --pdf
```

Open `run-first/well.png`, `section.png` and `map.png`. Choose a fresh directory on subsequent runs. English output works without a Chinese font.

**With your own data**　Try the [LAS, Excel, CSV and grid tutorials](docs/usage.en.md). Generate the practice inputs locally, inspect column names and units, then start from a blank specification for field data.

## Before and after

Select a picture for the full-size PNG. The first seven pairs use a shared synthetic geological setting. Intermediate revisions R2–R4 document changes to the layout and the addition of supported data layers. Historical drafts retain their original labels. The eighth pair takes a concept illustration to a parametric drawing. Two examples using measured data follow.

For side-by-side zoom, grayscale and source lookup, open [gallery.html](gallery.html) in the extracted repository. The offline interface uses Chinese controls. Choose **EN** for English final plates. GitHub displays the comparisons below without running the gallery scripts.

### 01　Composite well log

| R1 · Four curves without bed context | R5 · Beds, lithology, logs and core points aligned |
|:---:|:---:|
| [![Composite well log — Four curves without bed context](examples/rounds/r1/well.png)](examples/rounds/r1/well.png) | [![Composite well log — Beds, lithology, logs and core points aligned](examples/en/well.png)](examples/en/well.png) |

Read across T-02 at a single depth. The gaps in resistivity and water saturation each preserve 27 missing readings. Hollow symbols mark 17 simulated core values.

[R2](examples/rounds/r2/well.png) · [R3](examples/rounds/r3/well.png) · [R4](examples/rounds/r4/well.png) · [SVG](examples/en/well.svg) · [PDF](examples/en/well.pdf) · [Caption](examples/en/well.caption.txt) · [Audit](examples/en/well.audit.json)

### 02　Well correlation section

| R1 · Layer fills with little well control | R5 · Five wells at scale with gamma-ray tracks |
|:---:|:---:|
| [![Well correlation section — Layer fills with little well control](examples/rounds/r1/section.png)](examples/rounds/r1/section.png) | [![Well correlation section — Five wells at scale with gamma-ray tracks](examples/en/section.png)](examples/en/section.png) |

At 5.4 km along the line, the horizons terminate on either side of F1 with 65 m of vertical separation. All 724 gamma-ray samples at T-02 match the log above.

[R2](examples/rounds/r2/section.png) · [R3](examples/rounds/r3/section.png) · [R4](examples/rounds/r4/section.png) · [SVG](examples/en/section.svg) · [PDF](examples/en/section.pdf) · [Caption](examples/en/section.caption.txt) · [Audit](examples/en/section.audit.json)

### 03　Sandstone thickness map

| R1 · Unnamed well locations | R5 · Wells, contours, scale and section trace |
|:---:|:---:|
| [![Sandstone thickness map — Unnamed well locations](examples/rounds/r1/map.png)](examples/rounds/r1/map.png) | [![Sandstone thickness map — Wells, contours, scale and section trace](examples/en/map.png)](examples/en/map.png) |

The colour bar encodes thickness. Contours are 5 m apart and labels stay clear of wells. Five of the seven wells lie on A–A′.

[R2](examples/rounds/r2/map.png) · [R3](examples/rounds/r3/map.png) · [R4](examples/rounds/r4/map.png) · [SVG](examples/en/map.svg) · [PDF](examples/en/map.pdf) · [Caption](examples/en/map.caption.txt) · [Audit](examples/en/map.audit.json)

### 04　Seismic time slices

| R1 · Each panel stretches its own range | R5 · Shared extent, zero and colour limits |
|:---:|:---:|
| [![Seismic time slices — Each panel stretches its own range](examples/rounds/r1/slice.png)](examples/rounds/r1/slice.png) | [![Seismic time slices — Shared extent, zero and colour limits](examples/en/slice.png)](examples/en/slice.png) |

The same ±0.45 range makes the weaker response at 1912 ms visible in context. All 364 amplitude samples along A–A′ match the seismic section.

[R2](examples/rounds/r2/slice.png) · [R3](examples/rounds/r3/slice.png) · [R4](examples/rounds/r4/slice.png) · [SVG](examples/en/slice.svg) · [PDF](examples/en/slice.pdf) · [Caption](examples/en/slice.caption.txt) · [Audit](examples/en/slice.audit.json)

### 05　Porosity–permeability crossplot

| R1 · Colour alone identifies groups | R5 · Symbols, group counts and marginal distributions |
|:---:|:---:|
| [![Porosity–permeability crossplot — Colour alone identifies groups](examples/rounds/r1/scatter.png)](examples/rounds/r1/scatter.png) | [![Porosity–permeability crossplot — Symbols, group counts and marginal distributions](examples/en/scatter.png)](examples/en/scatter.png) |

The two groups contain 72 and 56 points. The pooled fit to log₁₀(k) gives R² = 0.7981. Shading marks pointwise 95% confidence intervals for the conditional mean on the fitted scale.

[R2](examples/rounds/r2/scatter.png) · [R3](examples/rounds/r3/scatter.png) · [R4](examples/rounds/r4/scatter.png) · [SVG](examples/en/scatter.svg) · [PDF](examples/en/scatter.pdf) · [Caption](examples/en/scatter.caption.txt) · [Audit](examples/en/scatter.audit.json)

### 06　Fault-block model

| R1 · Separate surfaces obscure stratigraphy | R5 · Depth on top and stratigraphy on the sides |
|:---:|:---:|
| [![Fault-block model — Separate surfaces obscure stratigraphy](examples/rounds/r1/model.png)](examples/rounds/r1/model.png) | [![Fault-block model — Depth on top and stratigraphy on the sides](examples/en/model.png)](examples/en/model.png) |

Removing the cap exposes the upper sandstone. Follow A–A′ over the top until it breaks at F1. The model covers 9 × 6 km with 8× vertical exaggeration.

[R2](examples/rounds/r2/model.png) · [R3](examples/rounds/r3/model.png) · [R4](examples/rounds/r4/model.png) · [SVG](examples/en/model.svg) · [PDF](examples/en/model.pdf) · [Caption](examples/en/model.caption.txt) · [Audit](examples/en/model.audit.json)

### 07　Seismic section and horizon picks

| R1 · Amplitude image without well ties | R5 · Matched views with and without picks |
|:---:|:---:|
| [![Seismic section and horizon picks — Amplitude image without well ties](examples/rounds/r1/seismic.png)](examples/rounds/r1/seismic.png) | [![Seismic section and horizon picks — Matched views with and without picks](examples/en/seismic.png)](examples/en/seismic.png) |

Trace a reflector in the upper panel before consulting the picks below. Both views use the same two-way time, polarity and amplitudes. Each horizon breaks at the fault.

[R2](examples/rounds/r2/seismic.png) · [R3](examples/rounds/r3/seismic.png) · [R4](examples/rounds/r4/seismic.png) · [SVG](examples/en/seismic.svg) · [PDF](examples/en/seismic.pdf) · [Caption](examples/en/seismic.caption.txt) · [Audit](examples/en/seismic.audit.json)

### 08　Flow into a fractured horizontal well

| Concept illustration | Parametric drawing |
|:---:|:---:|
| [![Flow into a fractured horizontal well — Concept illustration](media/web/flow-concept.webp)](media/flow-concept.png) | [![Flow into a fractured horizontal well — Parametric drawing](examples/en/mechanism.png)](examples/en/mechanism.png) |

Blue arrows show matrix inflow, orange arrows follow the fractures and white arrows lead to the outlet. The well has a blunt elliptical opening, a separate key and no in-figure title. Choose one to six fractures and either outlet. Arrows encode direction only.

[Parameters](skills/geology-image/scripts/mechanism.py) · [SVG](examples/en/mechanism.svg) · [PDF](examples/en/mechanism.pdf) · [Caption](examples/en/mechanism.caption.txt) · [Audit](examples/en/mechanism.audit.json)

## Field data

Two independent datasets exposed problems the synthetic examples did not capture. These redrawings use PANGAEA data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the [authors, dataset titles, DOIs, licence and modifications](examples/observed/README.en.md) with any reuse.

### 09　DOVE-ICDP borehole 5068_H

| Before · Unexplained blank tracks | After · Long intervals labelled where readings are absent |
|:---:|:---:|
| [![DOVE-ICDP borehole 5068_H — Unexplained blank tracks](examples/observed/initial/well.png)](examples/observed/initial/well.png) | [![DOVE-ICDP borehole 5068_H — Long intervals labelled where readings are absent](examples/observed/en/well.png)](examples/observed/en/well.png) |

The 3,850 depth rows span 0.42–77.40 m. P-wave velocity starts at 44.42 m and deep resistivity at 56.38 m. The plot preserves the original sampling and missing intervals.

[Zeeden et al. (2026) · PANGAEA](https://doi.org/10.1594/PANGAEA.995769) · [CSV](examples/observed/inputs/well.csv) · [JSON](examples/observed/inputs/well.json) · [SVG](examples/observed/en/well.svg) · [PDF](examples/observed/en/well.pdf) · [Caption](examples/observed/en/well.caption.txt) · [Audit](examples/observed/en/well.audit.json)

### 10　Bakken core measurements

| Before · Small symbols and an orphaned legend entry | After · Larger symbols and a single five-group key |
|:---:|:---:|
| [![Bakken core measurements — Small symbols and an orphaned legend entry](examples/observed/initial/scatter.png)](examples/observed/initial/scatter.png) | [![Bakken core measurements — Larger symbols and a single five-group key](examples/observed/en/scatter.png)](examples/observed/en/scatter.png) |

At 3.4 MPa hydrostatic confining pressure, each of the 17 samples contributes one point. Sample ID suffixes define groups of 4, 1, 5, 2 and 5. No regression was fitted.

[Firdaus & Prasad (2021) · PANGAEA](https://doi.org/10.1594/PANGAEA.933114) · [CSV](examples/observed/inputs/scatter.csv) · [JSON](examples/observed/inputs/scatter.json) · [SVG](examples/observed/en/scatter.svg) · [PDF](examples/observed/en/scatter.pdf) · [Caption](examples/observed/en/scatter.caption.txt) · [Audit](examples/observed/en/scatter.audit.json)

## Requests to try in Codex

| Task | Example request |
|---|---|
| Well log | Use $geology-image to inspect the well name, null code, units and datum in the attached LAS. Plot GR, log-scale resistivity and porosity. Check depth alignment before adding core points. |
| Correlation and map | Use $geology-image to place wells at true distances along A–A′. Separate the fault blocks, report vertical exaggeration and show the same trace on a thickness map. |
| Slices and seismic | Use $geology-image to check the calibration of four time slices. Use a common polarity and colour scale. Compare picked and unpicked sections and check intersection amplitudes. |
| Core crossplot | Use $geology-image to count samples by pressure and ID. Report zeros before using a log scale. Leave the observations unfitted. |
| Block model | Use $geology-image to plot gridded horizons by fault block. Show depth on top and lithology on the sides. Label the exposed surface, orientation and vertical exaggeration. |
| Flow diagram | Use $geology-image to draw a producing horizontal well in tight sandstone. Show three bi-wing fractures, a blunt left outlet and a separate key. Leave the title in the caption. |

Final exports default to a 600 dpi PNG, SVG, PDF, `*.caption.txt` and `*.audit.json`. Add `--formats png svg pdf tif` for TIFF. SVG labels remain editable. Continuous fields and model surfaces may include raster layers. For a change in measurements, rerun the figure from the table and specification.

- **Inputs**　Use common unwrapped LAS 2.0 files, flat XLSX or CSV tables, prepared grids or seismic arrays. SEG-Y decoding, deviated-well projection, arbitrary faults and time–depth conversion require separate processing. [Input guide](docs/usage.en.md)
- **Print checks**　Verify at least three readings, then inspect labels, legend and grayscale at the intended width. The `cn`, `nature`, `gsa` and `research` presets are starting points. Check the current rules of the target journal, including its policy on generated images.
- **Design evidence**　The sample contains 1,493 distinct numbered figures from 254 papers in 12 journals, with 770 figures from the Chinese journal group and 723 from international titles. Thumbnail review, image statistics and selected larger comparisons informed the plotting rules. The sample favours recent open work and subsurface geoscience. No image model was trained. [Methods and limitations](evidence/README.en.md) · [Figure index](evidence/figures.csv)

## Downloads and verification

[Skill directory](skills/geology-image) · [Chinese plates](examples/zh) · [English plates](examples/en) · [Posters](media/README.md)

From a complete copy with a Chinese font installed, run the following to check the code, cross-figure ties and evidence index.

```sh
python -m unittest discover -s tests -v
python tools/verify_examples.py
python tools/build_index.py --check
python tools/sensitivity.py --check
```

## Posters

<p align="center">
  <a href="media/seismic.png"><img src="media/web/seismic.webp" width="57%" alt="Square poster with time slices and a seismic section"></a>
  <a href="media/core.png"><img src="media/web/core.webp" width="38%" alt="Portrait poster with core textures and well logs"></a>
</p>

The landscape cover, seismic square and core poster are generated promotional illustrations. See the examples above for the actual scientific output. [Original artwork](media/README.md) · [Data and rights](NOTICE.md#data-and-rights) · [中文说明](README.md)
