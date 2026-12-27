# 安装 Geology Image

[返回首页](../README.md) · [English](install.en.md) · [使用教程](usage.md) · [数据来源与权限](../NOTICE.md)

| 使用方式 | 需要下载的内容 | 从哪里开始 |
|---|---|---|
| 先看效果 | 完整仓库 ZIP | 解压后双击 `gallery.html`。无需 Python，还可阅读 [14 页图册](atlas.pdf) |
| 在 Codex 里描述任务 | 独立 Skill 或完整项目 | [只安装 Skill](#只安装-skill) 或完成下方第 1–4 步 |
| 在终端用文件绘图 | 完整项目 | 第 1–3 步，无需安装 Codex |
| 仅做离线数据图 | Python 运行环境、依赖、字体和脚本 | 首次准备好依赖后，绘图和复核均可断网进行 |

## 1 获取完整项目

[下载主分支 ZIP](https://github.com/lzh0421/Geology-image/archive/refs/heads/main.zip) 后解压。也可用 Git 克隆。

```sh
git clone https://github.com/lzh0421/Geology-image.git
cd Geology-image
```

进入根目录后应能同时看到 `requirements.txt`、`tools`、`skills`、`examples` 和 `gallery.html`。在这个目录执行后面的命令。只看到 `SKILL.md`、`scripts` 和 `references` 时，使用[独立安装说明](#只安装-skill)。

## 2 隔离 Python 环境

需要 [Python 3.10 或更新版本](https://www.python.org/downloads/)，建议用 64 位 Python 3.11–3.13。中文图还需安装可被 Matplotlib 找到的中文字体。可用微软雅黑、思源黑体、苹方或 Noto Sans CJK SC。仅绘制英文图可先跳过中文字体。

### Windows PowerShell

```powershell
py -3 --version
py -3 -m venv .venv
$env:Path = (Resolve-Path .venv/Scripts).Path + ";" + $env:Path
python -m pip install -r requirements.txt
python -m pip check
python -c "import sys; print(sys.executable)"
```

最后一行应显示本项目的 `.venv` 解释器。上述 PATH 只对当前终端及其子进程生效，不必调整执行策略。若系统没有 `py`，先核实 `python --version`，再用 `python -m venv .venv`。下次打开终端，在项目目录重新运行设置 `$env:Path` 的那一行，或者将命令开头的 `python` 换为 `.\.venv\Scripts\python.exe`。

### macOS 和 Linux

```sh
python3 --version
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -c "import sys; print(sys.executable)"
```

下次回到同一目录运行 `. .venv/bin/activate`。若系统缺少 `venv`，请先安装与该 Python 版本匹配的 venv 组件。依赖清单见 [scripts/requirements.txt](../skills/geology-image/scripts/requirements.txt)，含表格读取和 PDF 核查模块。

## 3 出第一张图

```sh
python skills/geology-image/scripts/geofig.py doctor --lang zh
python skills/geology-image/scripts/geofig.py demo --kind well section map --lang zh --profile cn --dpi 180 --strict --out run-first
python skills/geology-image/scripts/review_exports.py run-first --pdf
```

1. `doctor` 应打印版本、Python 版本、绘图库和字体列表。另运行 `python -m pip check` 确认依赖关系。
2. `run-first/inputs` 保存合成数据 CSV 及配置 JSON。`run-first/well.png` 是第一张图，另有 `section.png` 和 `map.png`。试排分辨率为 180 dpi。
3. `review_exports.py` 会重开导出文件、比对摘要，检查 SVG 文字。加 `--pdf` 时还检查 PDF 尺寸和字体。打开成图，确认井号 T-02、单位和缺测段。可与 [中文定稿预览](../examples/zh/well.png) 比较。
4. 已经跑过首页示例时，将本节两条含 `run-first` 的命令一起改为 `run-first-02`。后面的实验也要为每个新版本指定新目录。

## 4 将 Skill 装到 Codex

仅用 Python 可跳过。下面三种办法选一个即可。

**从完整项目安装。** 安装工具先检查 23 个文件并显示目标路径。第二条命令复制并逐文件核对。已存在的同名目录受到保护。

```sh
python tools/install_skill.py --dry-run
python tools/install_skill.py
```

默认目录为 `$CODEX_HOME/skills/geology-image`，未设置 `CODEX_HOME` 时为 `~/.codex/skills/geology-image`。自定义目录时，`--dest` 指向技能的**父目录**。例如 `python tools/install_skill.py --dest work/staging/skills` 会生成 `work/staging/skills/geology-image`，适合先检查文件。暂存目录只有在宿主实际读取时才会生效。

在新会话中明确指定绘图解释器。若 Codex 打开的工作目录与项目不同，请给出第 2 步打印的解释器完整路径。桌面应用不一定继承刚才的终端环境。

> 请用 $geology-image，使用本项目 .venv 中的 Python。先执行 doctor 检查中文字体，再绘制三处裂缝、左侧出口的产气示意图。把 PNG、SVG、PDF、图注和检查记录保存到当前工作目录的新文件夹。

## 只安装 Skill

**通过安装器。** 在带有 `$skill-installer` 的 Codex 中粘贴这段话。

```text
请用 $skill-installer 安装 https://github.com/lzh0421/Geology-image/tree/main/skills/geology-image
请报告实际安装目录，在项目专用虚拟环境安装该目录下的 scripts/requirements.txt，再用同一解释器执行 scripts/geofig.py doctor --lang zh。
```

**手动复制。** 从完整项目中取出 [skills/geology-image](../skills/geology-image)。 保留 `geology-image` 整层，放到宿主的技能父目录。最终路径应恰好是 `skills/geology-image/SKILL.md`。请勿只复制一个 Markdown 文件，也别把整个仓库当成一项 Skill。项目根目录中的 README、测试、画廊、截图和手册都不属于必装文件。

进入已经安装的 `geology-image` 目录，使用第 2 步准备的 Python 环境。下列试排输出写到家目录的一个新文件夹，适用于 PowerShell 和常用 Unix shell。独立包不含 `tools/make_practice.py` 或 `examples/observed`。

```sh
python -m pip install -r scripts/requirements.txt
python scripts/geofig.py doctor --lang zh
python scripts/geofig.py demo --kind well map --lang zh --profile cn --dpi 180 --strict --out "$HOME/run-geology-first"
python scripts/review_exports.py "$HOME/run-geology-first" --pdf
```

## 更新与移除

- 用 Git 获取完整项目时，先保留自己的改动。工作树干净后，可在仓库根目录执行 `git pull --ff-only` 并重跑依赖安装和 `doctor`。ZIP 用户将新版解压到单独目录。
- 单独安装的 Skill 是复制件。更新前将新版本安装到暂存目录，比对 `SKILL.md`、`references` 与 `scripts`，将旧版及自定义修改备份到技能搜索路径外，再安装新版。避免两个同名副本同时生效。
- 移除时只移走已确认的 `geology-image` 文件夹，保留自己的数据、图件、脚本和共享 Python 环境。重新打开会话。

## 故障排查

| 现象 | 核对与处理 |
|---|---|
| Codex 找不到 `$geology-image` | 核查宿主实际的技能目录、文件夹嵌套、`SKILL.md` 文件名与新会话。检查 `--dry-run` 打印的位置 |
| `ModuleNotFoundError` | 用 `python -c "import sys; print(sys.executable)"` 检查解释器。用同一解释器执行 `-m pip install -r requirements.txt`。独立包改用 `scripts/requirements.txt` |
| 中文方框、`Glyph` 或字体报警 | 安装受支持的中文字体后重启 Python。必要时让当前终端的 `MPLCONFIGDIR` 指向一个新的可写缓存目录，再跑 `doctor --lang zh` |
| `Refusing to overwrite` 或 `Use a fresh input directory` | 换一个新的 `--out`，核查脚本也同步换目录。一次多图工作中，已通过的图会保留 |
| `--strict` 停止 | 查看报错的字段、拥挤标注或字形。修复数据或版式，按实际栏宽分图，再输出。不要删异常值来通过检查 |
| GitHub 只能看到 HTML 代码 | 下载完整项目并解压，保持 `docs`、`examples`、`media` 与 `gallery.html` 的相对位置，随后双击该文件 |

下一步可用 [三种文件练习](usage.md) 跑通从输入到复核的完整流程。
