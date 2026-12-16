"""Package each standalone skill and the complete public repository offline."""

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

from validate import IMAGE_FORMATS, NAME, ROOT, SKILL, require, validate


def write_zip(path, members, prefix):
    with zipfile.ZipFile(path, "x") as archive:
        for item in members:
            name = prefix + item.relative_to(ROOT).as_posix()
            data = item.read_bytes()
            if item.suffix not in IMAGE_FORMATS:
                data = data.replace(b"\r\n", b"\n")
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, f"Broken archive: {path.name}")
        require(len(archive.namelist()) == len(members), f"File count mismatch: {path.name}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(out):
    versions, files = validate()
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"Choose a new or empty output directory: {out}")
    for name in versions:
        require(not out.resolve().is_relative_to(ROOT / name), "Keep releases outside the skills")
    out.mkdir(parents=True, exist_ok=True)
    entries = []
    for name, version in versions.items():
        members = [item for item in files if ROOT / name in item.parents]
        entries.append((f"{name}-{version}.zip", members, ""))
    entries.append((f"{NAME}-{versions[SKILL]}.zip", files, NAME + "/"))
    lines = []
    for filename, members, prefix in entries:
        sha = write_zip(out / filename, members, prefix)
        lines.append(f"{sha}  {filename}\n")
        print(f"{filename}: {len(members)} files")
    (out / "SHA256SUMS.txt").write_text("".join(lines), encoding="ascii", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        build(args.out)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        sys.exit(f"Release failed: {exc}")
