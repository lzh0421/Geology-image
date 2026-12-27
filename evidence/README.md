# 这 1,493 张图如何影响制图

[English](README.en.md) · [返回首页](../README.md)

[逐图索引](figures.csv) · [28 组观察笔记](observations.md) · [按图型的修订记录](../docs/iterations.md) · [图面统计](../skills/geology-image/references/profile.json) · [重新加权](sensitivity.csv)

先逐张浏览缩略图，再把同类代表图放大并排检查。样本用于发现读图问题和检验修改，流程包括目视分类、程序量测、试排、对照、改规则与回查数据。没有执行模型权重训练。原论文图片、全文和完整图注不进入本仓库。

## 选刊与取图

统计截止 2026-12-27。以地学综合、储层、沉积、石油地质、物探及相邻的地球系统研究为范围。优先选择有可核实指标、公开图件和原始论文页面的刊物。下表保留各自来源，JIF 按刊物公布的 **2025 年指标** 记录，非所有样本文章发表当年的数值。中文核心资格参考 [《中文核心期刊要目总览》2023 年版目录](https://tsg.hist.edu.cn/2024/2023beidahexinqikanmulu.pdf)。收录和指标会变化。

| 缩写 | 刊物 | 主图 | DOI | 遴选依据与核对入口 |
|---|---|---:|---:|---|
| NG | Nature Geoscience | 130 | 31 | [2025 JIF 20.6](https://www.nature.com/nature-portfolio/about-journals/journal-metrics) |
| NC | Nature Communications | 160 | 36 | [2025 JIF 18.1](https://www.nature.com/ncomms/ncomms/journal-impact) |
| SA | Science Advances | 111 | 25 | [2025 JIF 13.9（Ovid 转列 JCR）](https://www.wolterskluwer.com/ko-kr/solutions/ovid/science-advances-15526) |
| CE | Communications Earth & Environment | 92 | 18 | [2025 JIF 9.3](https://www.nature.com/commsenv/journal-impact) |
| PED | 石油勘探与开发 | 222 | 31 | [北大中文核心，SCI、Ei，2025 JIF 10.7](https://www.cpedm.com/CN/column/column5.shtml) |
| NGGS | 天然气地球科学 | 174 | 24 | [北大中文核心 TE](https://tsg.hist.edu.cn/2024/2023beidahexinqikanmulu.pdf) |
| CJXB | 沉积学报 | 180 | 28 | [北大中文核心 P5](https://tsg.hist.edu.cn/2024/2023beidahexinqikanmulu.pdf) |
| DQKX | 地球科学 | 110 | 15 | [北大中文核心 P5](https://tsg.hist.edu.cn/2024/2023beidahexinqikanmulu.pdf) |
| DLXB | 地理学报 | 84 | 13 | [北大中文核心，地理学](https://tsg.hist.edu.cn/2024/2023beidahexinqikanmulu.pdf) |
| HESS | Hydrology and Earth System Sciences | 80 | 12 | [补充 SCIE，水文与地下水](https://www.hydrology-and-earth-system-sciences.net/about/abstracted_and_indexed.html) |
| ESSD | Earth System Science Data | 75 | 10 | [补充 SCIE，数据图版](https://www.earth-system-science-data.net/about/abstracted_and_indexed.html) |
| TC | The Cryosphere | 75 | 11 | [补充 SCIE，剖面与冰冻圈](https://www.the-cryosphere.net/about/abstracted_and_indexed.html) |

- 前四种国际刊物 493 张、五种中文核心期刊 770 张，合计 **1,263 张**。三种 Copernicus 期刊补充 230 张。国内组和国际组分别为 111 篇及 143 篇，合计 254 个不同 DOI。双重收录的中文期刊只计一次。
- 中文论文从各刊正式文章页和图件页核对。国际主样本由 [PMC 开放资料](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) 的 JATS 记录对应期刊、DOI、图号和图件。补充组使用 Copernicus 出版平台。索引中 `article` 指向原文章，`source` 给出文章页或元数据来源。查看出版物时遵守原站访问条件。
- 只取正文有编号的主图。一幅图中即使有 a 至 h 八个面板，也只计一张。每篇最多 8 张。先按题名和图注找到地学候选，再解码图像并检查实际内容。长边至少 520 像素，短边至少 165 像素，像素总数至少 16 万。按照 DOI 和图号、原文件 SHA-256 以及双感知哈希查重。
- 从 1,527 张可解码的候选图中剔除 6 张近重复图。对剩余 1,521 张图分 28 组检查缩略图，另剔除偏题 19 张、界面及文件列表 9 张。最终 **1,493 张**。每张按主导视觉形态归为一类。组合图与跨类图涉及判断，未作多人一致性测量。没有声称对 254 篇全文逐篇审稿。
- 年份分布为 2021 年 6 张、2022 年 48 张、2023 年 61 张、2024 年 299 张、2025 年 528 张、2026 年 551 张。近期公开资料占比较高。期刊声誉不能替代对单图的判断。

## 看的是哪些特征

所有比例为同类图件的中位数。计入同一类的论文数已去重。同一论文可能出现在不同类中。数字用于理解样本面貌，不规定成品应有多少底色、几条曲线或几种颜色。

| 图型 | 张数 | 论文数 | 宽高比 | 近白 | 显色 | 边缘 |
|---|---:|---:|---:|---:|---:|---:|
| 单井与垂向柱状 `well` | 74 | 41 | 1.29 | 68.8% | 8.0% | 19.2% |
| 地质剖面与连井 `section` | 82 | 50 | 1.48 | 49.8% | 30.3% | 15.2% |
| 平面与地图 `map` | 255 | 136 | 1.34 | 48.0% | 21.4% | 14.9% |
| 切片与层位属性 `slice` | 43 | 28 | 1.29 | 40.8% | 26.8% | 13.2% |
| 散点与交会 `scatter` | 188 | 106 | 1.45 | 86.7% | 2.8% | 10.3% |
| 三维模型与块体 `model` | 62 | 39 | 1.37 | 49.5% | 26.2% | 11.1% |
| 地震与物探剖面 `seismic` | 72 | 37 | 1.78 | 33.7% | 26.0% | 21.5% |
| 机理与过程 `mechanism` | 67 | 58 | 1.69 | 66.4% | 8.6% | 11.9% |
| 曲线、频数与时序 `series` | 369 | 160 | 1.52 | 82.5% | 4.5% | 11.8% |
| 岩心、野外与显微影像 `photo` | 120 | 62 | 1.32 | 5.8% | 11.1% | 15.4% |
| 混合与其他 `mixed` | 161 | 115 | 1.31 | 63.6% | 13.2% | 14.8% |

透明图在白底合成，以长边 640 像素等比例重采样做计算。像素阈值是本项目的操作定义，来自程序 [inspect_figures.py](../skills/geology-image/scripts/inspect_figures.py)。

| 字段 | 含义 |
|---|---|
| id、review_index | 逐图标识与观察序号。后者保留筛查中的编号，存在间断 |
| journal、group、year | 刊物缩写、中文或国际来源分组及文章来源年份 |
| doi、figure、kind | 论文 DOI、主图号与主要图型。关联合集时用 DOI 和主图号 |
| width、height、aspect | 原始图像宽、高和宽高比。截图裁边及出版商压缩会影响结果 |
| paper、chroma、dark | 最小 RGB 通道值至少 245、通道极差至少 40、灰度低于 80 的像素占比。三个指标不互为补集 |
| edge | 与上方或左侧像素的灰度差绝对值达到 38 的像素比例 |
| span_x、span_y | 非近白像素覆盖至少 1% 的首末列或行之间跨度占画幅的比例 |
| sha256、phash、dhash | 原始字节校验、32×32 灰度 DCT 低频 8×8 哈希、9×8 灰度相邻列差分哈希 |
| retrieved | 取得该版图件的 UTC 时间。出版商更新图件或改变压缩后哈希可能变化 |

感知哈希分别用 64 位。pHash 的阈值为去掉直流项后系数的中位数。pHash 汉明距不超过 5 且 dHash 汉明距不超过 8 时标记近重复。强裁切、换色或合版可能漏检。样本量指这一筛选口径下的独立主图。

## 换一种计数方式，结论还成立吗

若每一张图权重相同，出图较多的论文贡献较大。另在每个图型内先按 DOI 计算中位数，再对各论文取中位数。最后每次剔除一种期刊重新计算按图中位数。下表以近白比说明差异，最后一列是敏感性范围，不代表置信区间。

| 图型 | 中文图 | 国际图 | 按图 | 按论文 | 每次剔除一刊 |
|---|---:|---:|---:|---:|---:|
| 单井与垂向柱状 | 68 | 6 | 68.8% | 69.2% | 67.8% 至 69.4% |
| 地质剖面与连井 | 55 | 27 | 49.8% | 52.0% | 47.4% 至 52.2% |
| 平面与地图 | 114 | 141 | 48.0% | 42.1% | 44.2% 至 49.3% |
| 切片与层位属性 | 27 | 16 | 40.8% | 42.9% | 37.2% 至 42.2% |
| 散点与交会 | 88 | 100 | 86.7% | 86.1% | 85.3% 至 87.4% |
| 三维模型与块体 | 33 | 29 | 49.5% | 46.2% | 47.6% 至 50.4% |
| 地震与物探剖面 | 53 | 19 | 33.7% | 33.4% | 30.9% 至 36.2% |
| 机理与过程 | 26 | 41 | 66.4% | 65.5% | 62.8% 至 72.7% |
| 曲线、频数与时序 | 150 | 219 | 82.5% | 82.2% | 82.1% 至 82.9% |
| 岩心、野外与显微影像 | 88 | 32 | 5.8% | 7.1% | 5.3% 至 6.9% |
| 混合与其他 | 68 | 93 | 63.6% | 62.6% | 62.7% 至 65.2% |

散点的近白中位数由 86.7% 变为 86.1%，地震剖面由 33.7% 变为 33.4%。两者需要不同的视觉密度。地图由 48.0% 变为 42.1%，对每篇出图数量更敏感。不能用图幅留白作为绘图优劣的统一指标。单井与垂向柱状只有 6 张来自国际组。这里对多道井图的观察以中文样本为主，不能推为所有国际期刊的偏好。具体选刊还应查当期作者指南。

## 复算及继续积累

从完整项目根目录执行。第一条验证样本去重及全部四分位摘要，第二条复核文章加权和逐刊剔除计算，第三条核对离线检索、参照 DOI 和版本图哈希。最后一条从交付的 PNG 重新量测一张示例。

```sh
python skills/geology-image/scripts/style_study.py summarize evidence/figures.csv --verify skills/geology-image/references/profile.json
python tools/sensitivity.py --check
python tools/build_index.py --check
python skills/geology-image/scripts/style_study.py compare examples/zh/slice.png --kind slice
```

这些检查可以离线复算现有索引和本项目样图。重新测量出版物像素需要取得相应版本原图，不能从摘要恢复原像素。补充新一批资料时，按 [增量流程](../skills/geology-image/references/study.md) 在独立目录登记、比对和去重。对一项新规则，至少保留观察出处、适用边界、反例和同任务复测图。

[八类图的 16 个重点对照来源](cases.json) · [37 个版本的逐项量测结果](comparison.json) · [投稿检查](../skills/geology-image/references/publication.md)
