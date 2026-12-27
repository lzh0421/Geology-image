# 地学绘图实操

[首页](../README.md) · [English](usage.en.md) · [安装](install.md) · [逐字段说明](../skills/geology-image/references/data.md) · [五轮对照](iterations.md)

所有命令从完整项目根目录执行，使用[安装时选定的 Python](install.md)。每个 `--out` 都是该次运行的新目录。手边只有一个 Skill 时，先向它描述问题和文件，或在 Skill 目录运行脚本，将前缀 `python skills/geology-image/scripts/` 换成 `python scripts/`。本页的练习生成器、公开数据集和跨图检查工具随完整仓库提供。

## 先说清楚一张图要回答什么

> 用 $geology-image 检查这两份资料，比较同一压力下不同层段的孔隙度与渗透率。先核样品编号、单位、缺测、检出限和围压，告诉我哪些记录可以比较。图宽 180 mm，中文，按层段分点形，先不做回归。给一版试排，核对三个样点后再交 SVG、PDF、PNG、图注与核查记录。

只有草图时说明哪些关系已知、哪些仍是假设。只有结论描述时可做标明合成来源的演示。使用未公开资料前先确认宿主的数据策略，尽量只提供必要的脱敏列。本地绘图脚本无需联网。

## 1 生成完整的演示图

```sh
python skills/geology-image/scripts/geofig.py demo --kind well section map slice scatter model seismic --lang zh --profile cn --dpi 180 --strict --out run-atlas
python skills/geology-image/scripts/geofig.py mechanism --stages 3 --outlet left --lang zh --profile cn --strict --out run-flow
```

`run-atlas/inputs` 保存七对 CSV 和 JSON。只需要一类就将 `--kind` 后的列表缩短，例如只留 `slice`。机理图另有专用入口，`--stages` 支持 1–6，`--outlet` 支持 `left` 或 `right`。这是生产工况俯视图，注入或压裂施工需要另行确认流向。

| 入口 | 第一项核查 | 演示数据上的读数 |
|---|---|---|
| `well` | 从深度轴横向读到层段、岩性和各曲线 | T-02 有 724 行，Rt 和 Sw 各空 27 点 |
| `section` | 用沿线距离排井，标注垂向放大 | 5 口直井，F1 位于 5.4 km，垂直错距 65 m |
| `map` | 核对平面单位、等比例坐标、等值距 | 9 × 6 km，等值距 5 m，比例尺 2 km |
| `slice` | 共享标定和色限，检查弱振幅 | 4 幅切片共用 ±0.45，1912–2032 ms |
| `scatter` | 核样本数、对数轴、回归空间 | 两组 72 和 56 点，回归 log₁₀(k)，R² = 0.7981 |
| `model` | 区分顶面深度与侧壁地层 | 2 个断块，垂向放大 8 倍 |
| `seismic` | 核双程时及极性，解释线遇断层中断 | 35 Hz 雷克子波，简化恒速 2500 m/s |
| `mechanism` | 看清供气、缝中汇流和产出三段方向 | 三处裂缝，两翼流向井筒，左端为钝口 |

## 2 准备练习文件

运行一次，接下来的三条路线共用这个文件夹。

```sh
python tools/make_practice.py --out work/practice
```

`work/practice/T-02.las` 只有四条曲线与深度。`cores.xlsx` 和 `cores.csv` 保存同一组合成岩心数据。`source` 中有原表及绘图设置供比对。三条路线都要保留 `--synthetic`。使用自己的资料时按第 5 节另建空模板。

## 3 从 LAS 读取单井曲线

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/T-02.las
python skills/geology-image/scripts/prepare.py las work/practice/T-02.las --well T-02 --datum TVDSS --tracks GR RT PHI SW --log RT --synthetic --caption "T-02 井合成测井曲线" --out work/from-las
python skills/geology-image/scripts/geofig.py check work/from-las/well.json
python skills/geology-image/scripts/geofig.py render work/from-las/well.json --lang zh --profile cn --dpi 180 --strict --out run-las
```

先在 `inspect` 输出中找到 `TVDSS`、深度单位 m 和缺测码 −999.25。`--log RT` 只对电阻率使用对数轴。打开 `work/from-las/import.json` 检查导入记录，再看 `run-las/well.png`。Rt 和 Sw 各有 27 个缺测值。这个 LAS 没有层位和岩心取样点，所以导入结果只画测井道。首页含岩性的综合图使用更完整的 `run-atlas/inputs/well.json`。

使用实测 LAS 时选取文件实际存在的 1–6 条曲线。常用输入为 LAS 2.0、`WRAP=NO`、空白分隔、首道深度且有明确单位与 NULL。深度全降序会翻转，重复和混乱深度需先处理。`--datum` 只声明基准，不执行 MD、TVD、TVDSS 换算。只有确认基准与单位一致后才可叠加离散岩心点。

## 4 从 Excel 或 CSV 绘制孔渗交会图

### Excel

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/cores.xlsx --sheet Samples --header 2
python skills/geology-image/scripts/prepare.py table work/practice/cores.xlsx --sheet Samples --header 2 --spec work/practice/source/scatter.json --bind x=Porosity_pct y=Permeability_mD group=UnitCode --synthetic --caption "合成砂岩孔渗交会" --out work/from-excel
python skills/geology-image/scripts/geofig.py check work/from-excel/scatter.json
python skills/geology-image/scripts/geofig.py render work/from-excel/scatter.json --lang zh --profile cn --dpi 180 --strict --out run-excel
```

练习簿 `Samples` 的第一行说明数据性质，第二行才是列名。`--bind` 采用“目标字段=原表头”，x 为孔隙度百分数，y 为 mD，group 为分组代码。`--header` 从 1 计数。结果应有 128 行。检查 `work/from-excel/import.json` 以及 `run-excel/scatter.caption.txt`。

### CSV

```sh
python skills/geology-image/scripts/prepare.py inspect work/practice/cores.csv
python skills/geology-image/scripts/prepare.py table work/practice/cores.csv --spec work/practice/source/scatter.json --bind x=Porosity_pct y=Permeability_mD group=UnitCode --synthetic --caption "合成砂岩孔渗交会" --out work/from-csv
python skills/geology-image/scripts/geofig.py check work/from-csv/scatter.json
python skills/geology-image/scripts/geofig.py render work/from-csv/scatter.json --lang zh --profile cn --dpi 180 --strict --out run-csv
```

CSV 第一行即表头。两个来源的文本格式可不同，检查两图数据范围、样本数、分组和回归量是否一致。默认 UTF-8，可为明确使用该编码的文件加 `--encoding gb18030`。Excel 中只提供计算完毕的数值副本，保留原始公式表备查。

## 5 换成自己的实测数据

```sh
python skills/geology-image/scripts/geofig.py templates --empty --kind well section map slice scatter model seismic --out work/blank
```

1. 将原始文件保留在独立资料目录。在 `work/blank` 中取所需的一对 JSON 和 CSV。空表、`null` 字段会在校验时被拒绝，先补齐真实信息。无需使用任何演示层位或拟合假设。
2. JSON 共同键包括 `schema`、`kind`、`data`、`caption`、`synthetic`。实际数据设为 `false` 并写明 `source`。`data` 指向当前目录或其子目录内的 CSV。读入单一字符串会原样保留，双语名称可写成 `{"zh":"孔隙度","en":"Porosity"}`。
3. 直接填 CSV 后可跳过导入器。若用 `prepare.py table`，先编辑空模板中的轴名、单位、分组、范围及其他必需项，更换 `--bind` 映射。真实 LAS 和表格导入时，将 `--synthetic` 替换成 `--source "资料名称、批次和处理方式"`，填入经核实的实际内容，重写图注。
4. 声明缺测码时以目标字段为准，例如 `--null rt=-999.25`。不同量纲、深度基准和坐标投影均需先核实。遇到非正渗透率先查检出限和记录规则。脚本不会猜测零值、转换量纲或推断流量。

下面两条仅在 `work/blank/scatter.json` 及其 CSV 已填好时运行。

```sh
python skills/geology-image/scripts/geofig.py check work/blank/scatter.json
python skills/geology-image/scripts/geofig.py render work/blank/scatter.json --lang zh --profile cn --dpi 180 --strict --out run-own-scatter
```

### 准备平面、剖面和模型

| 输入 | 要求和边界 |
|---|---|
| `map` | `x,y,value` 表示等距矩形网格中心，平面坐标单位 km。填写坐标参考、北向、属性和单位。空值保留网格位置。散井点需要有依据的独立插值方案 |
| `slice` | `x,y,s0,…,s3`，1–4 个切片共用网格和色限。交代时间、深度、沿层或地层比例参照。沿层切片写清层位和偏移窗 |
| `section` | `block,x,y,z0,…,zn`，x 为沿线距离 km，y 恒定，界面深度 m，每 n 层有 n+1 个界面。当前模板适合垂直井和分段断块 |
| `model` | 各断块使用完整规则网格，共享 y 坐标。核对层序、实际投影和断距。`expose` 从 0 开始指定揭露顶面，`ve` 为显示时的垂向放大 |
| `seismic` | `x,y,value`，明确剖面距离、纵向域、极性、单位与处理条件。输入已提取的二维数据。给出有依据的 `picks` 才会生成解释对照 |

### 直接参考公开资料

不需要准备自己的数据也能重绘下列两套观测。图中使用 [DOVE-ICDP 5068_H 及 Bakken 公开记录](../examples/observed/README.md)。保留原始作者、数据标题、DOI、CC BY 4.0 许可与选取说明。

```sh
python skills/geology-image/scripts/geofig.py check examples/observed/inputs/well.json
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/well.json --lang zh --profile cn --dpi 600 --formats png svg pdf tif --strict --out run-observed
python skills/geology-image/scripts/geofig.py check examples/observed/inputs/scatter.json
python skills/geology-image/scripts/geofig.py render examples/observed/inputs/scatter.json --lang zh --profile cn --dpi 600 --formats png svg pdf tif --strict --out run-observed
python skills/geology-image/scripts/review_exports.py run-observed --pdf
```

两条 `render` 共用 `run-observed`，因为文件名前缀分别为 `well` 和 `scatter`。核对 3,850 行测井数据和 17 个同围压岩心样品。第二次绘制请为整组命令换目录。实测散点没有拟合。

## 6 定稿与复核

以下命令读取第 1 节生成的厚度图输入。

```sh
python skills/geology-image/scripts/geofig.py render run-atlas/inputs/map.json --lang zh --profile cn --width-mm 180 --dpi 600 --formats png svg pdf tif --strict --out run-map-final
python skills/geology-image/scripts/review_exports.py run-map-final --pdf
```

| 参数或文件 | 用途 |
|---|---|
| `--profile cn / nature / gsa / research` | 前三个预设的默认宽度为 180、183、185 mm，`research` 使用图型默认值。`--width-mm` 可覆盖。按目标期刊实测栏宽再决定 |
| `--dpi` 与 `--strict` | 建议先用 160–220 dpi 试排，定稿默认 600 dpi。支持 96–1200 dpi，受总像素限制。有排版警告先查因再导出 |
| `.png`、`.tif` | 预览或按期刊要求提交的栅格图。TIFF 需显式指定 |
| `.svg`、`.pdf` | SVG 保留文字，查看时依赖本机字体。PDF 供版面复核。连续场和模型局部可内嵌栅格 |
| `.caption.txt`、`.audit.json` | 图注、来源、数据检查、成图宽高、字级、警告与文件摘要。人工编辑版请另存，避免破坏原始校验 |

最后按成品尺寸与灰度查看图面，回查至少三处原始读数。跨图逐井查位置、层位、断距和振幅。可用 `python tools/verify_examples.py` 复核仓库里的示例。对自己的项目还要单独核查科学解释、地图规定、投稿细则与授权。
