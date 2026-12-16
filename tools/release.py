"""Build the EmbodiedFigMaster skill and source archives offline."""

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
    version, files = validate()
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"Choose a new or empty output directory: {out}")
    require(not out.resolve().is_relative_to(ROOT / SKILL), "Keep packages outside the skill")
    out.mkdir(parents=True, exist_ok=True)
    members = [item for item in files if ROOT / SKILL in item.parents]
    entries = [
        (f"{SKILL}-{version}.zip", members, ""),
        (f"{NAME}-{version}-source.zip", files, NAME + "/"),
    ]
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
