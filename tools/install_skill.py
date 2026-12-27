"""Install the local Geology Image skill without changing Python or existing skills."""
import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "skills" / "geology-image"
ENTRIES = {
    "SKILL.md", "agents/openai.yaml", "scripts/requirements.txt", "references/profile.json",
    *("references/" + name + ".md" for name in (
        "data", "figure-design", "flow", "publication", "study",
    )),
    *("scripts/" + name + ".py" for name in (
        "block", "crossplot", "demo_data", "empty_specs", "fields", "geofig",
        "inspect_figures", "mechanism", "paper", "prepare", "review_exports",
        "specio", "stratigraphy", "style_study",
    )),
}


def default_parent():
    home = os.environ.get("CODEX_HOME") or "~/.codex"
    return Path(home).expanduser() / "skills"


def install(parent, dry_run=False):
    parent = Path(parent).expanduser().resolve()
    target = parent / SOURCE.name
    if target.exists() or target.is_symlink():
        raise FileExistsError(
            f"Already present: {target}. No changes made. For an update, compare a staged "
            "copy (--dest) and back up your existing skill outside the skills directory."
        )
    if parent.is_relative_to(SOURCE):
        raise ValueError("Choose a destination outside the source skill")
    for name in ENTRIES:
        src = SOURCE / name
        if not src.is_file() or src.is_symlink() or src.resolve() != src:
            raise ValueError(f"Expected a regular skill file: {name}")
    if not dry_run:
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as tmp:
            staging = Path(tmp) / SOURCE.name
            for name in sorted(ENTRIES):
                dst = staging / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(SOURCE / name, dst)
                if dst.read_bytes() != (SOURCE / name).read_bytes():
                    raise OSError(f"Could not verify {name}")
            if target.exists() or target.is_symlink():
                raise FileExistsError(f"Target appeared during installation: {target}")
            staging.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest", type=Path, default=default_parent(),
        help="Parent skills directory. Defaults to CODEX_HOME/skills or ~/.codex/skills.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Check files and show target only")
    args = parser.parse_args()
    try:
        path = install(args.dest, args.dry_run)
        print("Would install" if args.dry_run else "Installed", len(ENTRIES), "files in", path)
        if not args.dry_run:
            print("Select your Python environment and start a new Codex session.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
