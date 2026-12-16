"""Preview or install a bundled figure skill. Requires Python 3.10+."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile


SKILLS = ("method-figure", "embodied-figmaster")
ROOT = Path(os.path.abspath(__file__)).parents[1]
SKIP = {
    ".git",
    ".DS_Store",
    "Thumbs.db",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".venv",
    "node_modules",
}


def checked_mode(path: Path) -> int:
    """Reject links, including broken links and Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return 0
    if stat.S_ISLNK(info.st_mode) or (
        os.name == "nt" and info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise ValueError(f"Link or reparse point refused: {path}")
    return info.st_mode


def snapshot(root: Path) -> dict:
    """Compare content, including empty directories. Check even ignored paths before backup."""
    entries = {}
    pending = [(root, False)]
    while pending:
        folder, skip = pending.pop()
        for path in folder.iterdir():
            mode = checked_mode(path)
            ignored = skip or path.name in SKIP or path.suffix in {".pyc", ".pyo"}
            if stat.S_ISDIR(mode):
                pending.append((path, ignored))
            elif not stat.S_ISREG(mode):
                raise ValueError(f"Not a regular file: {path}")
            if not ignored:
                entries[path.relative_to(root)] = (
                    None if stat.S_ISDIR(mode) else hashlib.sha256(path.read_bytes()).digest()
                )
    if not entries.get(Path("SKILL.md")):
        raise ValueError(f"Missing SKILL.md in {root}")
    return entries


def install(dest: str, apply: bool, upgrade: bool, skill: str = SKILLS[0]) -> str:
    if skill not in SKILLS:
        raise ValueError(f"Unknown skill: {skill}")
    source = ROOT / skill
    parent = Path(dest).expanduser().absolute()
    if (
        not dest.strip()
        or ".." in parent.parts
        or parent == parent.parent
        or parent.name.casefold() in SKILLS
        or not parent.is_absolute()
    ):
        raise ValueError("Choose a skills parent directory without '..' or a final skill name.")
    if os.name == "nt":
        reserved = getattr(os.path, "isreserved", lambda p: Path(p).is_reserved())
        if parent.drive.startswith(("\\\\?", "\\\\.")) or any(
            p.endswith((" ", ".")) or ":" in p or reserved(p) for p in parent.parts[1:]
        ):
            raise ValueError(f"Unsafe Windows path: {parent}")
    target = parent / skill
    if target.is_relative_to(source) or source.is_relative_to(target):
        raise ValueError("Source and installation must be separate directories.")
    for root in (source, target):
        for path in (*reversed(root.parents), root):
            mode = checked_mode(path)
            if mode and not stat.S_ISDIR(mode):
                raise ValueError(f"Expected a directory: {path}")
    for path in target.parents:
        if checked_mode(path / "SKILL.md"):
            raise ValueError(f"Cannot nest a skill in {path}")

    files = snapshot(source)
    previous = snapshot(target) if checked_mode(target) else None
    if files == previous:
        return f"Already up to date: {target}"
    if previous and not upgrade:
        raise ValueError(
            f"Different installation at {target}. Use --upgrade to back it up and replace it."
        )
    if not apply:
        action = "back up and upgrade" if previous else "install"
        return f"Preview: would {action} {target}. Add --apply to make changes."

    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent, prefix=f"{skill}-backup-") as tmp:
        work = Path(tmp)
        staged, old = work / "new", work / "old"
        staged.mkdir()
        for path, digest in files.items():
            if digest is None:
                (staged / path).mkdir()
            else:
                shutil.copy2(source / path, staged / path, follow_symlinks=False)
        if snapshot(staged) != files:
            raise ValueError("Staged files differ from source. Run the installer again.")
        if previous:
            backup = work.with_suffix(".zip")
            archive = shutil.make_archive(str(work / "old"), "zip", parent, skill)
            Path(archive).rename(backup)
            print(f"Backup: {backup}", flush=True)
            target.rename(old)
        try:
            staged.rename(target)
        except OSError:
            if previous:
                old.rename(target)
            raise
    return f"Installed: {target}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--skill", choices=SKILLS, default=SKILLS[0], help="default: method-figure")
    parser.add_argument("--dest", required=True, help="skills parent directory")
    parser.add_argument("--apply", action="store_true", help="write changes (default: preview)")
    parser.add_argument("--upgrade", action="store_true", help="allow replacement after ZIP backup")
    args = parser.parse_args()
    try:
        print(install(args.dest, args.apply, args.upgrade, args.skill))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
