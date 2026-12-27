# Replotting public observations

[Home](../../README.en.md) · [中文](README.md) · [Reproduction tutorial](../../docs/usage.en.md#reproduce-the-public-observations)

These data were used after the synthetic examples were designed. They are independent of the journal figure index. Both extracts and the new plots are adaptations of datasets under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep each citation, DOI, licence link and change note with the files. The data authors do not endorse this project.

## Borehole 5068_H

Zeeden, Christian, Ulfers, Arne, Wonik, Thomas & Grelle, Thomas (2026). [Downhole logging data from DOVE-ICDP borehole 5068_H at Lichtenegg](https://doi.org/10.1594/PANGAEA.995769). PANGAEA. [Source table](https://doi.pangaea.de/10.1594/PANGAEA.995769)

[![Six logs from borehole 5068_H](en/well.png)](en/well.pdf)

[Earlier draft](initial/well.png) · [SVG](en/well.svg) · [CSV](inputs/well.csv) · [Settings](inputs/well.json) · [Caption](en/well.caption.txt) · [Audit](en/well.audit.json)

- The extract contains the depth, total gamma, potassium, uranium, thorium, P-wave velocity and deep resistivity. Columns were selected and renamed. Unit typography was standardised. Values retain their source units, depth reference and order.
- There are 3,850 rows from 0.42 to 77.40 m at 0.02 m steps. The first and last total gamma readings are 52.47084 and 77.27972 gAPI. P-wave velocity has 1,450 readings between 44.42 and 73.40 m. Deep resistivity has 930 between 56.38 and 74.96 m.
- Long explicit missing intervals in the two rightmost tracks are labelled. Short gaps stay blank. There was no resampling, interpolation, smoothing, outlier removal or lithological inference.

## Bakken core samples

Firdaus, Gama & Prasad, Manika (2021). [Pressure-dependent porosity and permeability of Bakken Petroleum System cores](https://doi.org/10.1594/PANGAEA.933114). PANGAEA. [Source table](https://doi.pangaea.de/10.1594/PANGAEA.933114)

[![Seventeen samples at the same hydrostatic confining pressure](en/scatter.png)](en/scatter.pdf)

[Earlier draft](initial/scatter.png) · [SVG](en/scatter.svg) · [CSV](inputs/scatter.csv) · [Settings](inputs/scatter.json) · [Caption](en/scatter.caption.txt) · [Audit](en/scatter.audit.json)

- The complete table contains 17 sample IDs and eight pressure steps, or 136 records. Of 111 complete pairs, five have zero permeability. A log axis requires a decision about those values and their detection limits.
- For the specific question of comparing samples at the same pressure, the extract uses 3.4 MPa. All 17 IDs have a positive reading. Porosity spans 0.69–7.35 % vol and permeability spans 0.000391–85.6 mD. No pseudocount or regression was used. Investigating pressure sensitivity requires the full repeated-measures table.
- Symbols group samples by ID suffix only. The revision enlarges the symbols and places the five groups on one legend row. Their counts are 4, 1, 5, 2 and 5.

## Verify the extracts

Download each source as tab-separated UTF-8 text from PANGAEA and put the files in a private working directory. From the repository root, adjust the two input paths and run the local check. The [original file digests](README.md#署名授权与复核) identify the versions used. Recheck metadata and selection if the archive updates a dataset.

```sh
python tools/prepare_open_data.py work/bakken.tab work/dove.tab --verify examples/observed/inputs
```

For the bundled CSVs, follow the [render and review commands](../../docs/usage.en.md#reproduce-the-public-observations). The public extract omits contact details in the original file headers.
