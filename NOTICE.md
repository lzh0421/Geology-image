# 来源和发布范围

本项目包含本地绘图程序、排版说明、原创合成示例、两套有署名的公开数据改编、期刊图件统计索引和宣传图片。没有附带商业制图工坊、第三方 Skill、账号、调用密钥或第三方论文图像。示例中的 T 系列井号、地层、取心、网格、波场和孔渗数据为程序构造。用于说明画法，不能作实测结论。

## 数据与图片

- `examples/observed/` 下是公开实测记录的选列、筛选和重绘。两份资料均按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。保留原作者、数据标题、原始 DOI、许可链接和改动说明。详见 [资料及选择条件](examples/observed/README.md)。
  - Zeeden, Christian, Ulfers, Arne, Wonik, Thomas & Grelle, Thomas (2026). [Downhole logging data from DOVE-ICDP borehole 5068_H at Lichtenegg](https://doi.org/10.1594/PANGAEA.995769). PANGAEA. 选六条曲线及深度，保留缺测，按原单位作图。
  - Firdaus, Gama & Prasad, Manika (2021). [Pressure-dependent porosity and permeability of Bakken Petroleum System cores](https://doi.org/10.1594/PANGAEA.933114). PANGAEA. 选静水围压 3.4 MPa 的 17 条观测，按样品编号后缀分组。
- `evidence/` 只保存文献定位、归纳和量测信息。原始出版物及图片的权利属于相应权利人，索引不授予转载许可。期刊、数据库和作者没有为本项目背书。
- `media/cover.png`、`media/seismic.png`、`media/core.png` 是生成式宣传插画。`media/flow-concept.png` 为基于指定设计约束和参考版的生成式概念图。它们不能冒充实际地质证据。可编辑机理图由独立的参数化几何脚本绘制，未将位图嵌进文件冒充矢量。
- 字体由运行环境提供。交付 PDF 会嵌入使用的字形，SVG 依赖阅读环境的字体。正式公开前按所用字体与目标期刊核对相应要求。

当前未为本项目自有代码与图文指定对外开源许可证。上面的第三方数据许可各自独立，不能据此推定整个仓库采用 CC BY。发布者可自行选择代码与自有文档的授权方式。

## Data and rights

The project contains local plotting scripts, instructions, synthetic teaching data, two attributed extracts from public datasets, a journal figure index and promotional artwork. The T-series wells, geological surfaces, cores and seismic amplitudes are synthetic.

The [two observed datasets](examples/observed/README.en.md) are distributed as credited adaptations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the authors, titles, PANGAEA DOIs, licence and notes on the changes. The [figure index](evidence/README.en.md) does not grant redistribution rights to the articles or their figures. The respective authors, journals and repositories do not endorse this work.

The three posters and the raster flow concept are generated illustrations. The web copies use WebP compression. Scientific data plates and the parameterised flow drawing are rendered separately by code. No third-party publisher images or fonts are bundled as standalone assets. PDFs contain embedded glyphs and SVGs use fonts available to the viewer.

No general open-source licence has been selected for the project's original code, text or artwork. The licences attached to the third-party datasets apply to those materials independently.
