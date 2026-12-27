# Plotting with Geology Image

[Home](../README.en.md) · [中文](usage.md) · [Installation](install.en.md) · [Data examples](../examples/observed/README.en.md)

Run these commands from the full repository root with the [Python environment you configured](install.en.md). Use a fresh `--out` for each revision. With just the skill, describe the task and attach your files, or run commands from the skill folder using `python scripts/` in place of `python skills/geology-image/scripts/`. The practice generator, field datasets and cross-figure tests require the full repository.

## Start with a question

> Use $geology-image to compare porosity and permeability across stratigraphic units at a common pressure. Check the sample IDs, units, missing values, detection limits and pressure steps. Show which rows are comparable. Use English labels at 183 mm and different symbols for each unit. Leave the points unfitted. Check three samples against the data and deliver the draft, SVG, PDF, PNG, caption and audit.

For a sketch, distinguish known relationships from assumptions. For a demonstration without input data, request an explicitly synthetic example. Before sharing unpublished data, check the host’s privacy settings and provide only the necessary columns. The local plotting scripts can run offline.

## 1 Generate all eight views

```sh
python skills/geology-image/scripts/geofig.py demo --kind well section map slice scatter model seismic --lang en --profile nature --dpi 180 --strict --out run-atlas
python skills/geology-image/scripts/geofig.py mechanism --stages 3 --outlet left --lang en --profile nature --strict --out run-flow
```

`run-atlas/inputs` holds seven paired CSV and JSON files. Keep just one name after `--kind` for a single figure. The dedicated flow command accepts `--stages` from 1 to 6 and `--outlet left` or `--outlet right`. It depicts a producing well in plan view. Check flow directions separately for injection or stimulation.

| Command key | What to inspect | Expected result in the demonstration |
|---|---|---|
| `well` | Follow a depth across beds, lithology and logs | 724 T-02 rows, 27 missing readings in each of Rt and Sw |
| `section` | Along-line distances and vertical exaggeration | 5 vertical wells, F1 at 5.4 km, 65 m of vertical separation |
| `map` | Plan coordinates, equal aspect and contours | 9 × 6 km, 5 m interval, 2 km scale bar |
| `slice` | Common calibration and weak amplitudes | Four panels at ±0.45, 1912–2032 ms |
| `scatter` | Group counts, log axis and fitted response | 72 and 56 samples, pooled fit to log₁₀(k), R² = 0.7981 |
| `model` | Depth on top and stratigraphy on the sides | Two blocks, 8× vertical exaggeration |
| `seismic` | Two-way time, polarity and segmented horizons | 35 Hz Ricker wavelet, constant 2500 m/s |
| `mechanism` | Matrix, fracture and wellbore directions | Three fractures converging on a well with a blunt left outlet |

## 2 Make the practice files

Run this once. The three import routes below share the resulting directory.

```sh
python tools/make_practice.py --out work/practice
```

`work/practice/T-02.las` contains depth and four logs. `cores.xlsx` and `cores.csv` contain the same synthetic core samples. See `source` for the original tables and figure specifications. Keep `--synthetic` throughout these exercises. For measurements, start from a blank specification in step 5.

## 3 Import a LAS well

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/T-02.las
python skills/geology-image/scripts/prepare.py las work/practice/T-02.las --well T-02 --datum TVDSS --tracks GR RT PHI SW --log RT --synthetic --caption "Synthetic T-02 logs" --out work/from-las
python skills/geology-image/scripts/geofig.py check work/from-las/well.json
python skills/geology-image/scripts/geofig.py render work/from-las/well.json --lang en --profile nature --dpi 180 --strict --out run-las
```

In the inspection report, look for `TVDSS`, metres and the null code −999.25. The `--log RT` option uses a logarithmic axis for resistivity. Check `work/from-las/import.json` and open `run-las/well.png`. Rt and Sw each have 27 missing readings. This practice LAS contains no beds or core points. The composite log in the README uses the richer specification in `run-atlas/inputs/well.json`.

For field data, choose one to six actual curves. The importer supports whitespace-delimited LAS 2.0 with `WRAP=NO`, a depth column first, explicit units and a declared null code. A descending series is reversed. Resolve repeated or disordered depths before proceeding. The `--datum` flag declares the reference. Convert MD, TVD or TVDSS only with the appropriate survey and reference information. Align depths and units before placing core points over a log.

## 4 Make a crossplot from Excel or CSV

### Excel

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/cores.xlsx --sheet Samples --header 2
python skills/geology-image/scripts/prepare.py table work/practice/cores.xlsx --sheet Samples --header 2 --spec work/practice/source/scatter.json --bind x=Porosity_pct y=Permeability_mD group=UnitCode --synthetic --caption "Synthetic sandstone crossplot" --out work/from-excel
python skills/geology-image/scripts/geofig.py check work/from-excel/scatter.json
python skills/geology-image/scripts/geofig.py render work/from-excel/scatter.json --lang en --profile nature --dpi 180 --strict --out run-excel
```

The first row on `Samples` identifies the synthetic table. Column headers are on row 2. The `--bind` syntax is `target=source_header`. Here x denotes porosity in percent, y is permeability in mD and group is a unit code. Header numbering starts at 1. Expect 128 observations. Check `work/from-excel/import.json` and `run-excel/scatter.caption.txt`.

### CSV

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/cores.csv
python skills/geology-image/scripts/prepare.py table work/practice/cores.csv --spec work/practice/source/scatter.json --bind x=Porosity_pct y=Permeability_mD group=UnitCode --synthetic --caption "Synthetic sandstone crossplot" --out work/from-csv
python skills/geology-image/scripts/geofig.py check work/from-csv/scatter.json
python skills/geology-image/scripts/geofig.py render work/from-csv/scatter.json --lang en --profile nature --dpi 180 --strict --out run-csv
```

CSV column names appear on the first row. Text representations can differ. Check that the ranges, counts, groups and fit agree across the two plots. The default encoding is UTF-8. Specify `--encoding gb18030` only for a file known to use it. For spreadsheets with formulas, keep the original workbook and supply a reviewed values-only copy.

## 5 Use your own measurements

```sh
python skills/geology-image/scripts/geofig.py templates --empty --kind well section map slice scatter model seismic --out work/blank
```

1. Keep the original files separately. Pick the required CSV and JSON pair from `work/blank`. Validation rejects empty tables or missing required fields. Supply your actual metadata and interpretation.
2. Each specification has `schema`, `kind`, `data`, `caption` and `synthetic`. Observations require `synthetic` set to `false` and a named `source`. Point `data` to a CSV in the same directory or a child directory. Strings print as written. For bilingual labels, use a pair such as `{"zh":"孔隙度","en":"Porosity"}`.
3. Fill the CSV directly, or use `prepare.py table` after filling the blank specification with the axis labels, units, groups and other required metadata. Adjust the `--bind` mapping. For LAS and table imports, replace `--synthetic` with `--source "dataset, version and processing"` using the actual source, and write a new caption.
4. Null codes refer to target fields, for example `--null rt=-999.25`. Verify all scales, datums and coordinate systems. Check detection limits and coding conventions before deciding how to handle nonpositive permeability. The scripts preserve the supplied units.

Only run the following after populating `work/blank/scatter.json` and its CSV.

```sh
python skills/geology-image/scripts/geofig.py check work/blank/scatter.json
python skills/geology-image/scripts/geofig.py render work/blank/scatter.json --lang en --profile nature --dpi 180 --strict --out run-own-scatter
```

### Maps, sections and models

| Kind | Required geometry and limits |
|---|---|
| `map` | `x,y,value` at the centres of an evenly spaced rectangular grid in km. Declare the coordinate reference, north direction, property and unit. Keep locations with missing values. Sparse wells require a separately justified interpolation |
| `slice` | `x,y,s0,…,s3` for one to four co-registered slices with common limits. Declare time, depth, horizon or stratal mode. Specify the reference surface and window for horizon-relative slices |
| `section` | `block,x,y,z0,…,zn`, with x along the line in km, constant y and depths in metres. Use n+1 interfaces for n layers. The template assumes vertical wells and discrete blocks |
| `model` | Complete rectangular grids per block and a common y axis. Check layer order, projection and offsets. `expose` indexes the visible surface from zero. `ve` is the graphical vertical exaggeration |
| `seismic` | `x,y,value` with distance, vertical domain, polarity, units and processing documented. Supply a prepared 2D grid. Add supported `picks` to show the interpreted companion panel |

### Reproduce the public observations

The complete repository includes two [attributed extracts from PANGAEA](../examples/observed/README.en.md). Keep the authors, dataset titles, DOIs, CC BY 4.0 licence and selection notes with any reuse.

```sh
python skills/geology-image/scripts/geofig.py check examples/observed/inputs/well.json
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/well.json --lang en --profile nature --dpi 600 --formats png svg pdf tif --strict --out run-observed
python skills/geology-image/scripts/geofig.py check examples/observed/inputs/scatter.json
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/scatter.json --lang en --profile nature --dpi 600 --formats png svg pdf tif --strict --out run-observed
python skills/geology-image/scripts/review_exports.py run-observed --pdf
```

The commands share `run-observed` because one set of files starts with `well` and the other with `scatter`. Verify 3,850 depth rows and 17 cores measured at one pressure. Use a fresh folder for the whole batch on a rerun. The observed crossplot has no fitted line.

## 6 Export and review

This example uses the thickness map specification from step 1.

```sh
python skills/geology-image/scripts/geofig.py render run-atlas/inputs/map.json --lang en --profile nature --width-mm 183 --dpi 600 --formats png svg pdf tif --strict --out run-map-final
python skills/geology-image/scripts/review_exports.py run-map-final --pdf
```

| Setting or file | Purpose |
|---|---|
| `--profile cn / nature / gsa / research` | The first three presets default to 180, 183 and 185 mm. `research` uses the default for the plot type. Override with `--width-mm` for your actual layout |
| `--dpi` and `--strict` | Proof at 160–220 dpi. Default export is 600 dpi, with a 96–1200 dpi range and a pixel budget. Strict mode stops on layout warnings |
| `.png` and `.tif` | Raster copy for review or submission. Request TIFF explicitly |
| `.svg` and `.pdf` | SVG text is editable and depends on local fonts. Check the PDF at print size. Continuous fields and parts of models may be embedded rasters |
| `.caption.txt` and `.audit.json` | Caption, provenance, data checks, dimensions, typography, warnings and file digests. Save manual edits separately to retain verification of the original |

Inspect the final figure at its intended width and in grayscale. Compare at least three readings against the original data. Check wells, horizons, fault offsets and amplitudes across views. Run `python tools/verify_examples.py` to validate the shipped examples. Review scientific interpretation, map requirements, journal rules and data rights for each new study.
