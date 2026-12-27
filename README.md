[**中文**](README.md) · [English](README.en.md)　｜　[安装教程](docs/install.md) · [数据与用法](docs/usage.md) · [图件对比](#图件对比) · [实测案例](#实测案例) · [下载](#下载与复核)

[![Geology Image 地学科研绘图，地形与地下构造剖切宣传图](media/web/cover.webp)](media/cover.png)

# Geology Image · 地学科研绘图

从单井曲线追到连井剖面，再回到平面图核对井位。Geology Image 可以用同一套资料绘制**单井图、连井剖面、平面图、切片图、散点图、三维模型和地震剖面**，另可按参数绘制压裂水平井渗流示意图。

可以在 Codex 里用中文描述任务，也可以独立运行 Python。数据图和参数示意图在本地生成，无需图片 API 密钥。每张图都配有图注和检查记录，便于回查数据、修改版面和复算。

[**下载完整项目**](https://github.com/lzh0421/Geology-image/archive/refs/heads/main.zip)　·　[只装 Skill](docs/install.md#只安装-skill)　·　[14 页图册](docs/atlas.pdf)　·　[五轮修改记录](docs/iterations.md)　·　[1,493 张期刊图索引](evidence/README.md)

## 快速开始

**在 Codex 里安装**　将下面这句话复制到包含 `$skill-installer` 的 Codex 会话。安装程序会读取 [Skill 子目录](skills/geology-image)。完整项目另含练习数据生成器、实测案例和离线对照页。

```text
请用 $skill-installer 安装 https://github.com/lzh0421/Geology-image/tree/main/skills/geology-image
在独立的 Python 3.10+ 环境中安装该 Skill 的 scripts/requirements.txt，并运行 scripts/geofig.py doctor --lang zh 检查依赖与字体。
```

打开新会话，先试一次无需附件的请求。

> 用 $geology-image 画 T-02 合成单井图、A—A′ 连井剖面和砂层厚度图。用中文，宽 180 mm。核对同一口井的自然伽马曲线、剖面位置和断层。保留缺测，给我 SVG、PDF、PNG、图注和复核结果。

**直接运行 Python**　下载并解压完整项目，在包含 `requirements.txt` 的目录打开终端。使用 Python 3.10 或更新版本，推荐先按 [Windows、macOS 与 Linux 安装教程](docs/install.md) 建立虚拟环境。以下命令使用该环境中的 `python`。

```sh
python -m pip install -r requirements.txt
python skills/geology-image/scripts/geofig.py doctor --lang zh
python skills/geology-image/scripts/geofig.py demo --kind well section map --lang zh --profile cn --dpi 180 --strict --out run-first
python skills/geology-image/scripts/review_exports.py run-first --pdf
```

打开 `run-first/well.png` 看第一张图。另两张为 `section.png` 和 `map.png`。第二次运行请换一个输出目录。中文图需要微软雅黑、思源黑体或 Noto Sans CJK SC 等可用字体。

**已有自己的资料**　从 [LAS 测井、Excel 岩心表、CSV 和网格教程](docs/usage.md) 开始。先看表头、深度基准和单位，再填空模板。练习资料可在本地生成。真实项目请使用自己的数据来源与解释依据。

## 图件对比

点击图片放大。前七组从初稿 R1 到定稿 R5，使用同一组合成地质条件。R2–R4 记录中间修改，部分轮次增加了有依据的图层。第八组展示机理图从概念草图到参数重绘的变化。下方另有两组公开实测数据。

解压项目后双击 [gallery.html](gallery.html)，可以切换版本、中英文图和灰度，放大比较或按 DOI 查找参考文献。GitHub 网页上直接看下表，离线画廊需在本地浏览器中打开。

### 01　单井综合柱状图

| R1 · 四条曲线共用深度，难以对应岩性 | R5 · 层段、岩性、曲线与岩心点逐层对齐 |
|:---:|:---:|
| [![单井综合柱状图 — 四条曲线共用深度，难以对应岩性](examples/rounds/r1/well.png)](examples/rounds/r1/well.png) | [![单井综合柱状图 — 层段、岩性、曲线与岩心点逐层对齐](examples/zh/well.png)](examples/zh/well.png) |

沿 T-02 井同一深度读四条曲线。电阻率与含水饱和度各缺 27 个读数，定稿保留断点。孔隙度道另标 17 个合成岩心点。

[R2](examples/rounds/r2/well.png) · [R3](examples/rounds/r3/well.png) · [R4](examples/rounds/r4/well.png) · [SVG](examples/zh/well.svg) · [PDF](examples/zh/well.pdf) · [图注](examples/zh/well.caption.txt) · [核查记录](examples/zh/well.audit.json)

### 02　连井地质剖面

| R1 · 填色层段缺少井控依据 | R5 · 五口井按实际间距排列，叠加 GR |
|:---:|:---:|
| [![连井地质剖面 — 填色层段缺少井控依据](examples/rounds/r1/section.png)](examples/rounds/r1/section.png) | [![连井地质剖面 — 五口井按实际间距排列，叠加 GR](examples/zh/section.png)](examples/zh/section.png) |

F1 位于测线 5.4 km 处，界面垂向错开 65 m。层位在断层两侧分别终止。T-02 的 724 个自然伽马值与上图逐点相同。

[R2](examples/rounds/r2/section.png) · [R3](examples/rounds/r3/section.png) · [R4](examples/rounds/r4/section.png) · [SVG](examples/zh/section.svg) · [PDF](examples/zh/section.pdf) · [图注](examples/zh/section.caption.txt) · [核查记录](examples/zh/section.audit.json)

### 03　砂层厚度平面图

| R1 · 点位无名，难回查剖面 | R5 · 井号、等值线、比例尺与剖面线齐全 |
|:---:|:---:|
| [![砂层厚度平面图 — 点位无名，难回查剖面](examples/rounds/r1/map.png)](examples/rounds/r1/map.png) | [![砂层厚度平面图 — 井号、等值线、比例尺与剖面线齐全](examples/zh/map.png)](examples/zh/map.png) |

同一张图上区分厚度、断层与剖面位置。等值距为 5 m，7 口井中有 5 口在 A—A′ 上。等值线数字遇到井点时给井点让位。

[R2](examples/rounds/r2/map.png) · [R3](examples/rounds/r3/map.png) · [R4](examples/rounds/r4/map.png) · [SVG](examples/zh/map.svg) · [PDF](examples/zh/map.pdf) · [图注](examples/zh/map.caption.txt) · [核查记录](examples/zh/map.audit.json)

### 04　地震等时切片

| R1 · 逐幅拉伸，弱振幅显得过强 | R5 · 同一空间窗口、零点和色限 |
|:---:|:---:|
| [![地震等时切片 — 逐幅拉伸，弱振幅显得过强](examples/rounds/r1/slice.png)](examples/rounds/r1/slice.png) | [![地震等时切片 — 同一空间窗口、零点和色限](examples/zh/slice.png)](examples/zh/slice.png) |

四幅切片统一使用 ±0.45 的相对振幅范围，1912 ms 处的弱反射更容易辨认。沿 A—A′ 检查 4 × 91 个交点，均与地震剖面相符。

[R2](examples/rounds/r2/slice.png) · [R3](examples/rounds/r3/slice.png) · [R4](examples/rounds/r4/slice.png) · [SVG](examples/zh/slice.svg) · [PDF](examples/zh/slice.pdf) · [图注](examples/zh/slice.caption.txt) · [核查记录](examples/zh/slice.audit.json)

### 05　孔隙度与渗透率交会图

| R1 · 只靠颜色分组 | R5 · 点形、组内计数和边际分布相互对应 |
|:---:|:---:|
| [![孔隙度与渗透率交会图 — 只靠颜色分组](examples/rounds/r1/scatter.png)](examples/rounds/r1/scatter.png) | [![孔隙度与渗透率交会图 — 点形、组内计数和边际分布相互对应](examples/zh/scatter.png)](examples/zh/scatter.png) |

两组各有 72 和 56 个样本。合并拟合 log₁₀(k) 后，R² 为 0.7981。灰带表示回归空间内条件均值的逐点 95% 置信带，个体预测需另算区间。

[R2](examples/rounds/r2/scatter.png) · [R3](examples/rounds/r3/scatter.png) · [R4](examples/rounds/r4/scatter.png) · [SVG](examples/zh/scatter.svg) · [PDF](examples/zh/scatter.pdf) · [图注](examples/zh/scatter.caption.txt) · [核查记录](examples/zh/scatter.audit.json)

### 06　三维断块地质模型

| R1 · 多张曲面悬置，层序不清 | R5 · 顶面读深度，侧壁读地层 |
|:---:|:---:|
| [![三维断块地质模型 — 多张曲面悬置，层序不清](examples/rounds/r1/model.png)](examples/rounds/r1/model.png) | [![三维断块地质模型 — 顶面读深度，侧壁读地层](examples/zh/model.png)](examples/zh/model.png) |

揭去顶板后沿上砂层顶面追踪 A—A′。剖面线在 F1 处断开。模型覆盖 9 × 6 km，垂向放大 8 倍。

[R2](examples/rounds/r2/model.png) · [R3](examples/rounds/r3/model.png) · [R4](examples/rounds/r4/model.png) · [SVG](examples/zh/model.svg) · [PDF](examples/zh/model.pdf) · [图注](examples/zh/model.caption.txt) · [核查记录](examples/zh/model.audit.json)

### 07　地震剖面与层位解释

| R1 · 单幅振幅记录，缺少定位 | R5 · 相同波场并列检查解释前后 |
|:---:|:---:|
| [![地震剖面与层位解释 — 单幅振幅记录，缺少定位](examples/rounds/r1/seismic.png)](examples/rounds/r1/seismic.png) | [![地震剖面与层位解释 — 相同波场并列检查解释前后](examples/zh/seismic.png)](examples/zh/seismic.png) |

上下两幅共用双程时、极性和振幅范围。先沿波组追踪，再对照解释线。两条层位均在断层处断开，解释依据写在图注里。

[R2](examples/rounds/r2/seismic.png) · [R3](examples/rounds/r3/seismic.png) · [R4](examples/rounds/r4/seismic.png) · [SVG](examples/zh/seismic.svg) · [PDF](examples/zh/seismic.pdf) · [图注](examples/zh/seismic.caption.txt) · [核查记录](examples/zh/seismic.audit.json)

### 08　压裂水平井渗流机理图

| 概念草图 · 图像版 | 按几何关系重绘 · 参数版 |
|:---:|:---:|
| [![压裂水平井渗流机理图 — 概念草图 · 图像版](media/web/flow-concept.webp)](media/flow-concept.png) | [![压裂水平井渗流机理图 — 按几何关系重绘 · 参数版](examples/zh/mechanism.png)](examples/zh/mechanism.png) |

基质供气、缝内汇流、井筒产出分别用蓝、橙、白箭头表示。左端保持椭圆钝口，图例独立，图内无大标题。可改 1–6 处裂缝及出口方向。箭头仅表示流向。

[绘图参数](skills/geology-image/scripts/mechanism.py) · [SVG](examples/zh/mechanism.svg) · [PDF](examples/zh/mechanism.pdf) · [图注](examples/zh/mechanism.caption.txt) · [核查记录](examples/zh/mechanism.audit.json)

## 实测案例

用两份公开数据检查合成示例里不明显的问题。以下图片根据 PANGAEA 数据重新绘制，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。复用时保留[原作者、数据集标题、DOI、许可与改动说明](examples/observed/README.md)。

### 09　DOVE-ICDP 5068_H 测井

| 初稿 · 长段空白无法判断原因 | 修订 · 标记明确的长缺测区间 |
|:---:|:---:|
| [![DOVE-ICDP 5068_H 测井 — 长段空白无法判断原因](examples/observed/initial/well.png)](examples/observed/initial/well.png) | [![DOVE-ICDP 5068_H 测井 — 标记明确的长缺测区间](examples/observed/zh/well.png)](examples/observed/zh/well.png) |

共 3,850 行，深度 0.42–77.40 m。纵波速度从 44.42 m 才有读数，深电阻率从 56.38 m 才有读数。保留原始采样，缺段留空。

[Zeeden et al. (2026) · PANGAEA](https://doi.org/10.1594/PANGAEA.995769) · [CSV](examples/observed/inputs/well.csv) · [JSON](examples/observed/inputs/well.json) · [SVG](examples/observed/zh/well.svg) · [PDF](examples/observed/zh/well.pdf) · [图注](examples/observed/zh/well.caption.txt) · [核查记录](examples/observed/zh/well.audit.json)

### 10　Bakken 岩心孔渗交会

| 初稿 · 小样本点偏细，第五组图例落单 | 修订 · 加大点形，五组图例同排 |
|:---:|:---:|
| [![Bakken 岩心孔渗交会 — 小样本点偏细，第五组图例落单](examples/observed/initial/scatter.png)](examples/observed/initial/scatter.png) | [![Bakken 岩心孔渗交会 — 加大点形，五组图例同排](examples/observed/zh/scatter.png)](examples/observed/zh/scatter.png) |

固定静水围压 3.4 MPa，每个样品保留一条记录。按编号后缀分组，共 17 点，分组计数依次为 4、1、5、2、5。图中不作回归。

[Firdaus & Prasad (2021) · PANGAEA](https://doi.org/10.1594/PANGAEA.933114) · [CSV](examples/observed/inputs/scatter.csv) · [JSON](examples/observed/inputs/scatter.json) · [SVG](examples/observed/zh/scatter.svg) · [PDF](examples/observed/zh/scatter.pdf) · [图注](examples/observed/zh/scatter.caption.txt) · [核查记录](examples/observed/zh/scatter.audit.json)

## 从描述到成图

| 需要的图 | 可以直接发给 Codex 的请求 |
|---|---|
| 单井图 | 用 $geology-image 检查附件 LAS 的 NULL、井名、单位和深度基准。画 GR、Rt、孔隙度三道，Rt 用对数轴。岩心深度核准后再叠加。 |
| 连井剖面与平面图 | 用 $geology-image 沿 A—A′ 按真实井距排井，按断块接层，标出垂向放大倍数。把同一条线和井号放回厚度图。 |
| 切片与地震剖面 | 用 $geology-image 核对四张时间切片的标定，用统一色限和极性。在剖面上对照解释前后的同相轴并回查交线振幅。 |
| 岩心散点图 | 用 $geology-image 读取岩心表。先按围压和样品编号核验重复记录。对数轴遇到零值时先报告，暂不拟合。 |
| 三维模型 | 用 $geology-image 根据分块顶底面网格绘制模型，顶面标深度，侧面标地层。注明揭露层位、方位和垂向放大。 |
| 机理图 | 用 $geology-image 绘制致密砂岩气藏压裂水平井产气俯视图。三处双翼裂缝，向左产出，管口保持椭圆钝口，独立图例，无图内大标题。 |

定稿默认导出 600 dpi PNG、SVG、PDF、`*.caption.txt` 和 `*.audit.json`。需要 TIFF 时加 `--formats png svg pdf tif`。SVG 保留可选文字，连续场和模型局部可含内嵌栅格。图中数据改变时，从表格和配置重新生成。

- **读入范围**　支持常见非折行 LAS 2.0、表格型 XLSX、CSV、已准备的规则网格和剖面数组。SEG-Y 解码、任意断层几何、斜井投影和时深转换需要单独处理。[数据字段](skills/geology-image/references/data.md)
- **图面复核**　先检查三处关键读数，再按投稿栏宽看文字、图例和灰度。`cn`、`nature`、`gsa`、`research` 是试排起点。请另核目标刊物最新作者指南和图像政策。[图型设计](skills/geology-image/references/figure-design.md) · [投稿检查](skills/geology-image/references/publication.md)
- **经验来源**　在 12 种期刊、254 篇文章中整理出 1,493 张去重编号主图，中文组 770 张、国际组 723 张。逐图检查缩略图和图面统计，再放大代表样图对照。样本偏向近期公开文献和地下地学，未用于训练模型。仓库保留索引和观察记录。[方法与局限](evidence/README.md) · [逐图索引](evidence/figures.csv) · [典型差异](evidence/observations.md)

## 下载与复核

[Skill 文件夹](skills/geology-image) · [中文图件](examples/zh) · [英文图件](examples/en) · [三张宣传图](media/README.md)

克隆或解压完整项目后，可以在含中文字体的环境运行下列命令，复核图件、跨图读数和样本索引。

```sh
python -m unittest discover -s tests -v
python tools/verify_examples.py
python tools/build_index.py --check
python tools/sensitivity.py --check
```

## 宣传图

<p align="center">
  <a href="media/seismic.png"><img src="media/web/seismic.webp" width="57%" alt="地震剖面与等时切片方版海报"></a>
  <a href="media/core.png"><img src="media/web/core.webp" width="38%" alt="岩心与测井线稿竖版海报"></a>
</p>

横版封面、方版地震海报和竖版岩心海报均为生成式宣传插画。上方科研图件另有独立的输入、图注和来源说明。[查看宣传图原件](media/README.md) · [数据与授权范围](NOTICE.md) · [English](README.en.md)
