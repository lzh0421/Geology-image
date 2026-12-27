# 公开实测数据的独立检验

[English](README.en.md) · [返回首页](../../README.md)

先实现七种合成数据图和一张机理示意，再用两份公开数据检查制图方法能否迁移。以下数据不属于期刊主图计数。未用原论文图片作素材，也未用项目井资料。

## 5068_H 测井曲线

Zeeden, Christian, Ulfers, Arne, Wonik, Thomas & Grelle, Thomas (2026). [Downhole logging data from DOVE-ICDP borehole 5068_H at Lichtenegg](https://doi.org/10.1594/PANGAEA.995769). PANGAEA. [数据说明与原表](https://doi.pangaea.de/10.1594/PANGAEA.995769)

![5068_H 实测曲线](zh/well.png)

[修订前](initial/well.png) · [中文可编辑图](zh/well.svg) · [英文成图](en/well.pdf) · [输入表](inputs/well.csv) · [绘图设置](inputs/well.json) · [图注](zh/well.caption.txt)

- 使用原表的深度、总自然伽马、钾、铀、钍、纵波速度和深电阻率。按原采样顺序选择列、重命名、统一单位的排印形式。输入表未更换计量单位。深度基准沿用原始记录，没有转换成海平面以下垂深。
- 共 3,850 行，0.42 至 77.40 m，步长 0.02 m。检查首末总自然伽马值为 52.47084 和 77.27972 gAPI。纵波速度 1,450 个值，覆盖 44.42 至 73.40 m。深电阻率 930 个值，覆盖 56.38 至 74.96 m。
- 初稿右上两道有大片未说明的空白。修订后，仅在有明确空记录且足够长的区段标记无读数。图注列出标记范围，较短缺测仍断笔。没有岩性依据就不加岩性栏。没有重新采样、补全、平滑或剔除异常。

## Bakken 岩心孔隙度与渗透率

Firdaus, Gama & Prasad, Manika (2021). [Pressure-dependent porosity and permeability of Bakken Petroleum System cores](https://doi.org/10.1594/PANGAEA.933114). PANGAEA. [数据说明与原表](https://doi.pangaea.de/10.1594/PANGAEA.933114)

![Bakken 同围压孔渗数据](zh/scatter.png)

[修订前](initial/scatter.png) · [中文可编辑图](zh/scatter.svg) · [英文成图](en/scatter.pdf) · [输入表](inputs/scatter.csv) · [绘图设置](inputs/scatter.json) · [图注](zh/scatter.caption.txt)

- 研究问题限定为同一围压下不同样品的孔渗分布。17 个编号、8 级静水围压构成 136 行。原表有 111 对非空读数，其中 5 个渗透率记录为 0。它们不能直接上对数轴。零值是否代表检出限应查原始资料。
- 取样本覆盖完整的 3.4 MPa 档。每个编号一条，17 点全部为正，不加小常数。孔隙度范围 0.69 至 7.35 % vol，渗透率范围 0.000391 至 85.6 mD。仅按样品编号后缀分组。未推断地层含义，未回归，也不推断压力响应。
- 初稿的小样本点偏细，五组图例排成四加一。修订后放大点形，按实际宽度把五组放在一行，分别给出 4、1、5、2、5 个样品。若研究压力敏感性，应回到完整表保留重复测量结构。

## 署名、授权与复核

两份数据按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。这里的 CSV 和图件是注明来源的改编版。每次再使用请一并保留作者、数据集标题、PANGAEA、原始 DOI、许可链接和改动说明。原作者未对本项目背书。文件中不含原始下载头部的联系方式。

从上述 PANGAEA 页面下载 UTF-8 制表符文本，用本地文件核对原始选择。以下命令从完整项目根目录执行，脚本不会联网。

```sh
python tools/prepare_open_data.py bakken.tab dove.tab --verify examples/observed/inputs
python skills/geology-image/scripts/geofig.py check examples/observed/inputs/well.json
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/well.json --out real-zh --lang zh --profile cn --strict
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/scatter.json --out real-zh --lang zh --profile cn --strict
python skills/geology-image/scripts/review_exports.py real-zh --pdf
```

2026-12-27 原始文本文件 SHA-256，网络文件若更新应重新核实元数据与选择条件。

| 数据集 | SHA-256 |
|---|---|
| PANGAEA.995769 | `e226236d168c2a515d0f3f1a76541b959b7b42f50edff9b8b07dedc2e326bbec` |
| PANGAEA.933114 | `6fba93ef8754742347c04f9ff6eb991f46886b7a69c4d074a4fba52383efbd74` |
