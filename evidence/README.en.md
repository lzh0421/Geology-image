# How the figures were studied

[Home](../README.en.md) · [中文及逐刊筛选依据](README.md) · [Figure index](figures.csv) · [16 focused comparisons](cases.json) · [37 versions measured](comparison.json)

## Sample and scope

The index contains **1,493 numbered main figures** in 254 papers across 12 journals, published in 2021–2026. A figure with multiple panels counts once. No paper contributes more than eight figures. The Chinese journal group contributes 770 figures from 111 papers. The international group contributes 723 figures from 143 papers.

- Nature Geoscience, Nature Communications, Science Advances and Communications Earth & Environment contribute 493 figures.
- Petroleum Exploration and Development, Natural Gas Geoscience, Acta Sedimentologica Sinica, Earth Science and Acta Geographica Sinica contribute 770. Each journal appears once, even where indexing overlaps.
- Hydrology and Earth System Sciences, Earth System Science Data and The Cryosphere contribute another 230.

See the [journal list](journals.json) and [source-by-source selection notes](README.md) for details. The corpus favours recent, openly accessible work on sedimentary systems, reservoirs and geophysics. Only six of the 74 well-log and vertical-column examples come from international journals. Interpret the results in that context.

## Method

Candidate papers were located by topic and caption. The initial pool contained 1,527 decodable images. Six near duplicates were removed. A thumbnail pass in 28 batches excluded a further 19 off-topic items and nine interface or listing images. Selection used the DOI and figure number, byte digests and two perceptual hashes. Each surviving figure was assigned one dominant category. Classification involved judgement, especially for multi-panel figures. Inter-rater agreement was not measured.

The project records image summaries and uses selected larger comparisons to guide plotting decisions. For example, a shared colour bar makes time slices comparable. A section trace ties those slices back to the vertical view. See the [before-and-after examples](../README.en.md#before-and-after) and [Chinese revision log](../docs/iterations.md). No model weights were trained and publisher artwork is excluded.

| Dominant visual form | Figures | Distinct papers | Median width / height | Median near-white area |
|---|---:|---:|---:|---:|
| Well logs and vertical columns | 74 | 41 | 1.29 | 68.8% |
| Geological and correlation sections | 82 | 50 | 1.48 | 60.8% |
| Maps | 255 | 136 | 1.34 | 48.0% |
| Slices and horizon attributes | 43 | 28 | 1.29 | 40.8% |
| Crossplots | 188 | 106 | 1.45 | 86.7% |
| Block models | 62 | 39 | 1.37 | 49.5% |
| Seismic and geophysical sections | 72 | 37 | 1.78 | 33.7% |
| Mechanisms and processes | 67 | 58 | 1.69 | 66.4% |
| Curves, counts and time series | 369 | 160 | 1.52 | 82.5% |
| Core, field and microscope images | 120 | 62 | 1.32 | 5.8% |
| Mixed and other | 161 | 115 | 1.31 | 63.6% |

A paper can contribute to several rows. Images were composited on white and scaled to 640 pixels on the longer side for the pixel statistics. Near-white means all three RGB channels are at least 245. Cropping, publisher compression and changes in the selection alter these values. Giving each paper equal weight changes the map median from 48.0% to 42.1%. Treat these numbers as descriptions of a sample. They cannot establish an optimal amount of whitespace or acceptance by a journal.

## Repeat the checks

Run from the repository root. These commands recompute summaries from the CSV, test sensitivity to weighting and selection, verify the offline index and measure a shipped example.

```sh
python skills/geology-image/scripts/style_study.py summarize evidence/figures.csv --verify skills/geology-image/references/profile.json
python tools/sensitivity.py --check
python tools/build_index.py --check
python skills/geology-image/scripts/style_study.py compare examples/en/slice.png --kind slice
```

To measure a publisher figure again, obtain the corresponding permitted version from the linked article. The index contains provenance and measurements, with no permission to republish the original images. Check [data and rights](../NOTICE.md#data-and-rights).
