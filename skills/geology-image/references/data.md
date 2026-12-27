# 运行与数据接口

路径相对本技能根目录。建议 Python 3.10 或更新版本。Windows 可把示例中 `python` 换成 `py -3 -X utf8`。调用时用脚本的绝对路径，输出到用户指定目录。路径包含空格时用引号。中文优先使用思源黑体、Noto Sans CJK SC 或微软雅黑。缺少字体时安装合适字体或征得同意换语言，防止标注变方框。

## 十分钟内完成首图

```sh
python scripts/geofig.py doctor --lang zh
python scripts/geofig.py demo --kind well section --out trial-01 --lang zh --profile cn --dpi 190 --formats png
python scripts/geofig.py templates --empty --kind well map --out fresh-inputs
python scripts/geofig.py templates --kind scatter --out sample-inputs
python scripts/geofig.py check sample-inputs/scatter.json
python scripts/geofig.py render sample-inputs/scatter.json --out ready-01 --lang en --profile nature --dpi 600 --formats png svg pdf tif --strict
python scripts/review_exports.py ready-01 --pdf
```

- 缺依赖时在项目虚拟环境执行 `python -m pip install -r scripts/requirements.txt`。无需图像 API。Excel 使用 openpyxl，PDF 深度检查使用 pypdf。
- `demo` 用合成数据绘制，保存到输出目录的 `inputs` 子目录。普通 `templates` 生成可运行的虚构案例。真实项目用 `templates --empty`，填写表头、字段、单位和实际资料。含 null 的空模板会被校验器拒绝，直到必填信息完备。
- `check` 先检验字段和物理范围，`render` 再做排版。画幅使用 `--width-mm`，分辨率范围 96–1200 dpi。若像素总量过大，缩小纸面尺寸或分图。宽度不会等比缩小字，窄栏拥挤时先拆图。
- `--strict` 禁止带排版警告的单图输出。每次用新目录。多图任务中途失败时，之前成功的图保留。修正后单独从对应 JSON 重画失败图。
- 校验记录 `*.audit.json` 包含 SHA-256、字级、尺寸、警告和图型专有检查。图注写入 `*.caption.txt`。SVG 文字可编辑，连续场、属性表面保留栅格，边界与标注独立。修改成品后哈希会变化，手改版与程序版分别保存。

## 有实际文件时

### LAS 测井

```sh
python scripts/prepare.py inspect S1.las
python scripts/prepare.py las S1.las --well S1 --datum MD --tracks GR RT PHI --log RT --source "S1 经审核常规测井" --caption "S1 井测深曲线" --out work-s1
python scripts/geofig.py render work-s1/well.json --out fig-s1 --lang zh --profile cn --strict
```

支持 [CWLS LAS 2.0 格式说明](https://kcpetrophysics.mynucleus.ca/LAS_2_Documentation_Feb2017.pdf) 中的常见子集。每行一个完整样点，`WRAP=NO`，空白分隔，首道 DEPT、DEPTH、MD、TVD 或 TVDSS，深度单位 m、ft 或 f。读取文件声明的 NULL。全降序可翻转，乱序与重复深度停下核对。缺测井单位时先补权威元数据，不从缩写猜测。自动量程仅为了覆盖全部读数，交付前按项目统一。曲线名、单位、线色可在生成的 JSON 中核实、修改。LAS 3、折行记录或多段拼接需要单独整理。脚本不转换深度基准。

### Excel 或表头不同的 CSV

先读取列名。再生成新的图型配置。以下展示的是实际工作中的命令写法，文件名和物理含义需换成当前资料。表格不应包含合并表头、隐藏的分段单位或未重新计算的公式。公式列只接收来源明确的计算结果副本。

```sh
python scripts/prepare.py inspect rocks.xlsx --sheet Samples --header 2
python scripts/prepare.py table rocks.xlsx --sheet Samples --header 2 --spec relation.json --bind x=孔隙度 y=渗透率 group=层段 --source "审核后的岩心分析表" --caption "各层段孔隙度与渗透率交会" --out ready-rocks
python scripts/geofig.py render ready-rocks/scatter.json --out crossplot-01 --profile cn --strict
```

`relation.json` 最小示例。分组键逐字匹配表中取值。默认不拟合。

```json
{
  "schema": 1,
  "kind": "scatter",
  "xlabel": "孔隙度", "xunit": "%",
  "ylabel": "渗透率", "yunit": "mD", "yscale": "log",
  "groups": {"上砂层":"上砂层","下砂层":"下砂层"},
  "marginals": true, "group_marginals": true
}
```

`--bind` 左边是目标字段，右边是原表头。可写 `--null rt=-999.25 gr=-999.25`，仅在资料明确指定缺测码时使用。CSV 或 LAS 默认 utf-8-sig，可用 `--encoding gb18030`。导入生成新的 CSV、配置和 `import.json`。不会自动把百分数、小数、米、千米或坐标基准彼此替换。不要将合成例子的层位、井位和解释套入实际数据。

## 直接准备 CSV 与 JSON

用 UTF-8，十进制小数点，逗号分隔。列名唯一。每份 JSON 对应同目录或子目录的一份 CSV。共同键为 `schema: 1`、`kind`、`data`（相对文件名）、`caption`、布尔型 `synthetic`。实际数据须声明 `synthetic: false` 且填写 `source`。标签可用单一字符串或含 `zh` 和 `en` 的对象。单一字符串不会自动翻译，双语交稿宜逐项给译名。空白值用空格、空单元、NA 或 NaN，不要用 0 代替未知值。

| 图型 | CSV 列 | JSON 关键约定 |
|---|---|---|
| well | depth 和各曲线字段 | well、datum、unit、tracks。每道含 column、name、short、unit、limits。可加 scale、color、samples。可加 beds、gap_limit、depth_step |
| section | block,x,y,z0,z1,…,zn | horizontal_unit 为 km，depth_unit 为 m。datum、layers 必填。x 是沿线累计距离，y 为恒定参照值。可加 wells、ends、directions、fault、well_curve |
| map | x,y,value | horizontal_unit 为 km。crs、north_up、field、unit 必填。可加 contour_step、limits、wells、faults、section、ends、diverging |
| slice | x,y,s0,…,s3 | 同地图基础字段。slice_mode、levels、level_name、level_unit 必填。可加 wells、section、ends、polarity。1–4 个切片共享网格和色限 |
| scatter | x,y,group 及可选误差列 | xlabel、ylabel、xunit、yunit、groups。可选 yscale、fit、marginals、group_marginals、errors |
| model | block,x,y,z0,z1,…,zn | horizontal_unit 为 km，depth_unit 为 m。crs、north_up、datum、layers 必填。可加 expose、ve、wells、section_y、ends、fault、limits |
| seismic | x,y,value | horizontal_unit 为 km。y 为双程时或深度，yname、yunit、field、unit、polarity 必填。可加 ends、wells、limits、picks，灰阶用 `"palette":"gray"` |

### 单井与层位

- depth 唯一且递增，1–6 条曲线。一条曲线用 `{"column":"rt","name":"真电阻率","short":"Rt","unit":"Ω·m","limits":[0.3,500],"scale":"log"}`。线性用 linear。任何曲线若越量程都需先核对。采样大间隔默认超过中位步长 4 倍断笔，或指定同深度单位的 gap_limit。
- 连续曲线的单个孤立有效值会画成同色实心点，写入 `isolated_readings`。连续至少三个显式空样点、成图高达到 12 mm 的区段会标“无读数”，对应 `marked_null_ranges` 仅列图上标过的深度范围。大采样间隔只断笔。同位置有独立样点时为样点让位。全部缺测数量仍以 `missing` 为准。
- `samples` 放在对应曲线对象内，形如 `{"name":"岩心孔隙度","values":[[2412.5,13.2],[2420,12.8]]}`，列序为深度和值，单位同该道。只有实际给出这些点才画。
- `beds` 按深度排序，每项含 top、base、lith、name。剖面和模型的 `layers` 按自上而下排序，长度 n 对应 n+1 个 z 列。可用 mud、sand、silt、fine、limestone、coal、other，可自订 color 与 hatch。内置纹理是项目约定，正式岩性符号再按目标规范核实。
- 同一断块层面不允许交叉，尖灭可用相邻界面同深度。不同断块的 x 范围不能交叠。端点相接时须提供单个 `fault` 名，或 `faults` 按从左到右提供每条断层的名字。跨空白处不连接。剖面只接受分条断块、垂直断层和垂直井。模型每块自身构成完整矩形网格、各块共用 y 坐标。expose 从 0 起，表示露出的顶面序号。ve 是图形垂向放大倍数。
- 井位列表 `wells` 的元素为 `{"id":"W1","x":1.2,"y":2.4}`。剖面和地震只按沿线 x 定位。模型的 `section_y` 是恒 y 剖面，须配 `ends`。井旁曲线 `well_curve` 含 name、short、unit、limits、gap_limit、series。series 用井名关联递增的 `[垂深,曲线值]` 列表，须落在该井地层范围内。缺测段用采样间隔断开。

### 平面、切片与地震

- x 和 y 表示网格中心坐标。必须均匀、覆盖整个矩形且每个坐标组合恰有一行。缺测保留坐标、值列留空。不同列或层有不同采样时先说明配准过程。直接显示至最外侧样点中心，网格间不做平滑。稀疏井点未经独立插值不得当成规则场。
- 地图与切片只接受平面公里坐标。crs 说明实际参考系，north_up 只有在正 y 已知指北时设 true。剖面线为 `"section":[[0,3],[9,3]]`。首尾标签为 `"ends":["A","A′"]`。地图断层用 `"faults":[{"id":"F1","path":[[4,0],[5,6]]}]`。它是线状叠加，不会自动切开属性场。井名可带以磅为单位的 offset。
- `diverging: true` 对应以零为中心的对称色限。limits 为两端点，不能静默裁剪。无量纲单位写 `"1"`。若仅显示常数场，需明确物理色域。单变量共用颜色可比的前提是单位、处理方式、增益和标定相同。
- `slice_mode` 可为 time、depth、horizon 或 stratal。时间与深度层值必须为数值。深度模式补 datum，沿层或地层模式补 reference，注明参考层、偏移、时窗或顶底比例。s0 对应 levels 的第一个元素。
- 地震解释 `picks` 最多四条，每条含 name、basis、parts、可选 style。parts 的每段是一组递增的 `[沿线距离,同域纵坐标]`，断层或缺测区分段。style 支持 solid、dashed、dashdot、dotted。不给 picks 就只出单幅，给定才生成同轴解释对照。处理 SEG-Y 需另核卷头、道头、单位与极性，此脚本接收已提取的二维网格。

### 散点及统计

- 组别键覆盖观测中全部组，最多六组。30 个及以下样点适当放大符号。图例超过四项时先按成图宽度尝试单排，放不下才折行。测试同一岩心的多级围压数据时先明确比较对象。比较同压力下的样品，就先固定压力并核对每个编号有几行。研究压力效应则保留重复测量结构。每行有完整坐标和组别。真实缺测先按研究设计处理，保留原表并报告筛选数量。
- yscale 选 linear 或 log。只在明确要求和假设成立时用 `"fit":"ols"` 或 `"fit":"ols-log10"`，后者要求对数纵轴。合并拟合仅覆盖观测 x 范围，阴影是回归空间条件均值的逐点 95% 置信带。没有预测区间或分层模型。输出同时记录系数、R² 和 n。
- `"errors":{"y":"sigma","meaning":"1 SD"}` 指定同单位对称误差，可同时给 x 和 y。非负且下界不能越过对数零点。误差棒不作为拟合权重。边际图按计数绘制，log y 在 log10 空间等宽分箱。

需要完整结构时让程序只生成相关图型的示例并查看。每次先确认图件用途，再决定是否保留某个可选项。
