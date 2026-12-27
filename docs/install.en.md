# Install Geology Image

[Home](../README.en.md) · [中文](install.md) · [Tutorials](usage.en.md) · [Data and rights](../NOTICE.md#data-and-rights)

| Goal | What to get | Start here |
|---|---|---|
| Browse the figures | Repository ZIP | Extract the folder and open `gallery.html`. Select **EN** for the final English figures. No Python required |
| Describe a task in Codex | Standalone skill or full repository | [Skill only](#skill-only) or steps 1–4 |
| Plot from a terminal | Full repository | Steps 1–3. Codex is optional |
| Render offline | Python environment, dependencies, fonts and scripts | After setup, rendering and export checks work offline |

## 1 Get the project

[Download the main branch](https://github.com/lzh0421/Geology-image/archive/refs/heads/main.zip) and extract it, or clone with Git.

```sh
git clone https://github.com/lzh0421/Geology-image.git
cd Geology-image
```

Run the commands below from the directory containing `requirements.txt`, `tools`, `skills`, `examples` and `gallery.html`. If you see `SKILL.md` alongside `scripts` and `references`, follow [Skill only](#skill-only).

## 2 Create an isolated environment

Use [Python 3.10 or later](https://www.python.org/downloads/). A 64-bit Python 3.11–3.13 installation is a good starting point. English figures can use the bundled DejaVu Sans font. Chinese plates and the full bilingual test suite need a CJK font visible to Matplotlib, such as Noto Sans CJK SC or Microsoft YaHei.

### Windows PowerShell

```powershell
py -3 --version
py -3 -m venv .venv
$env:Path = (Resolve-Path .venv/Scripts).Path + ";" + $env:Path
python -m pip install -r requirements.txt
python -m pip check
python -c "import sys; print(sys.executable)"
```

The last command should point to the project’s `.venv`. The PATH change applies to the current shell and its children. No change to the execution policy is required. If `py` is unavailable, confirm the version with `python --version` and run `python -m venv .venv`. In a new terminal, run the PATH line again from the project root or use `.\.venv\Scripts\python.exe` wherever the instructions say `python`.

### macOS and Linux

```sh
python3 --version
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -c "import sys; print(sys.executable)"
```

Run `. .venv/bin/activate` again each time you return. If `venv` is missing, install the operating system component for your Python version. The [dependency list](../skills/geology-image/scripts/requirements.txt) includes Excel import and PDF checks.

## 3 Make a first figure

```sh
python skills/geology-image/scripts/geofig.py doctor --lang en
python skills/geology-image/scripts/geofig.py demo --kind well section map --lang en --profile nature --dpi 180 --strict --out run-first
python skills/geology-image/scripts/review_exports.py run-first --pdf
```

1. `doctor` prints the renderer version, Python, plotting libraries and fonts. Use `python -m pip check` to confirm dependency compatibility.
2. The synthetic CSV and JSON files are under `run-first/inputs`. Open `run-first/well.png`, `section.png` and `map.png`. The draft resolution is 180 dpi.
3. `review_exports.py` reopens the files, verifies digests and checks SVG text. With `--pdf` it also checks PDF dimensions and embedded fonts. Inspect T-02, the units and the missing intervals. Compare with the [English preview](../examples/en/well.png).
4. If you ran the README example already, change both occurrences of `run-first` to `run-first-02`. Give every revision a fresh directory.

## 4 Add the skill to Codex

Skip this step for standalone Python. Choose one installation method.

**From a full checkout.** The first command checks the 23 files and shows the destination. The second copies and verifies each file. It stops if a skill with the same name is present.

```sh
python tools/install_skill.py --dry-run
python tools/install_skill.py
```

The default is `$CODEX_HOME/skills/geology-image`, falling back to `~/.codex/skills/geology-image`. The optional `--dest` is a **parent skills directory**. For example, `python tools/install_skill.py --dest work/staging/skills` creates `work/staging/skills/geology-image` for inspection. A staged copy is only available to a host that reads that directory.

Start a new Codex conversation. A desktop client may use a different Python environment from the current terminal. Provide the absolute interpreter path printed in step 2 if the project directory differs.

> Use $geology-image with Python in this project’s .venv. Check the fonts with doctor, then draw a producing well with three fractures and a left outlet. Use English labels and save the PNG, SVG, PDF, caption and audit in a fresh workspace folder.

## Skill only

**With the installer.** Paste this into Codex if `$skill-installer` is available.

```text
Use $skill-installer to install https://github.com/lzh0421/Geology-image/tree/main/skills/geology-image
Report the installed directory, install its scripts/requirements.txt in a project virtual environment, then run scripts/geofig.py doctor --lang en with that interpreter.
```

**Manual installation.** Locate [skills/geology-image](../skills/geology-image) in the full project. Keep the whole `geology-image` directory under your host’s skills directory. Check that the resulting path ends in `skills/geology-image/SKILL.md`, without a second nested copy. The other files at the repository root are for tutorials, tests and the gallery.

Enter the installed `geology-image` folder. With the Python environment from step 2 selected, run the following in PowerShell or a Unix shell. The examples write to a fresh directory under your home folder. The small package omits the practice generator and the observed-data examples.

```sh
python -m pip install -r scripts/requirements.txt
python scripts/geofig.py doctor --lang en
python scripts/geofig.py demo --kind well map --lang en --profile nature --dpi 180 --strict --out "$HOME/run-geology-first"
python scripts/review_exports.py "$HOME/run-geology-first" --pdf
```

## Update or remove

- Keep any local edits. From a clean Git checkout, run `git pull --ff-only`, install requirements again and repeat `doctor`. With a ZIP, extract the new version to its own folder.
- The installed skill is a copy. Stage an update, compare `SKILL.md`, `scripts` and `references` and back up custom edits outside the skill search path. Move the previous version aside and install the new one. Keep only one active copy.
- To remove the skill, move the verified `geology-image` folder out of the search path. Keep your project data, figures and shared environments. Start a new session.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Codex cannot find `$geology-image` | Verify the actual host directory, folder nesting and `SKILL.md`. Check the result of `--dry-run`. Start a new session |
| `ModuleNotFoundError` | Run `python -c "import sys; print(sys.executable)"`. Use the same interpreter for `-m pip install -r requirements.txt`, or `scripts/requirements.txt` in the standalone package |
| Missing glyphs or square boxes | Install a matching font and start a new Python process. If needed, point `MPLCONFIGDIR` at a new writable cache and run `doctor` again |
| `Refusing to overwrite` or `Use a fresh input directory` | Pick a new `--out` and update the review command. Earlier successful figures in a batch are retained |
| `--strict` stops a run | Inspect the reported column, label overlap or missing glyph. Correct the input or split a crowded layout and rerender. Preserve unusual measurements |
| GitHub shows the HTML source | Extract the whole ZIP. Keep `docs`, `examples`, `media` and `gallery.html` together and open the HTML file locally |

Continue with the [hands-on import tutorials](usage.en.md).
