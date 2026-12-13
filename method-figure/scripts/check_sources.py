"""Trace embedded media to a project's own raster files.
python check_sources.py figure.svg --new-dir ./art --out sources.json
Use --exclude ./legacy for additional comparison. No old library is needed.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

sys.dont_write_bytecode = True
from inspect_layers import EXT, HOME, Image, embedded, inspect, raster_info, sha, svg_root, tag


def sources(path, excluded):
    if path.suffix.lower() in EXT:
        yield "", path.read_bytes()
    elif excluded and path.suffix.lower() == ".svg":
        # Every stored bitmap in an old file is an exclusion candidate, even in defs.
        root = svg_root(path.read_bytes())
        for n, el in enumerate(root.iter()):
            if tag(el) == "image":
                name = el.get("id") or f"image-{n}"
                yield "#" + name, embedded(el)


def register(paths, excluded=False):
    exact, pixels = defaultdict(list), defaultdict(list)
    for folder in paths:
        single = folder.is_file()
        if (
            single
            and folder.suffix.lower() not in EXT
            and not (excluded and folder.suffix.lower() == ".svg")
        ):
            raise ValueError(f"unsupported source file: {folder}")
        base = folder.parent if single else folder
        for path in [folder] if single else sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            try:
                for suffix, data in sources(path, excluded):
                    key = path.relative_to(base).as_posix() + suffix
                    exact[sha(data)].append(key)
                    digest = raster_info(data)["decodedSha256"]
                    if digest:
                        pixels[digest].append(key)
            except (ET.ParseError, ValueError, LookupError) as exc:
                raise ValueError(f"{path}: {exc}") from exc
    return exact, pixels


def check(path, new, old):
    exact, pixels = new
    banned, banned_pixels = old
    report = inspect(path)
    failures = report["failures"]
    entries = []
    for asset in report["assets"]:
        h, ph = asset["sha256"], asset["decodedSha256"]
        deny = sorted(set(banned.get(h, []) + banned_pixels.get(ph, [])))
        files = exact.get(h) or pixels.get(ph, [])
        method = "bytes" if h in exact else "decoded pixels" if ph in pixels else None
        entries.append(
            dict(
                sha256=h,
                decodedSha256=ph,
                placements=asset["placements"],
                matches=files,
                matchedBy=method,
                excludedMatches=deny,
            )
        )
        if deny:
            failures.append("reference or excluded artwork matched " + h[:12])
        if not files:
            failures.append("no matching project asset " + h[:12])
    if not entries:
        failures.append("no placed raster to verify; use inspect_layers.py for vector-only SVGs")
    return dict(
        file=report["file"],
        sha256=report["sha256"],
        imagePlacements=report["imagePlacements"],
        localImageReferences=report["localImageReferences"],
        uniqueRasterAssets=len(entries),
        vectorShapes=report["vectors"],
        textObjects=report["text"],
        groups=report["groups"],
        fontFamilies=report["fonts"],
        imageTrace=entries,
        pixelComparison=bool(Image),
        warnings=report["warnings"],
        errors=failures,
        scope="Structural image and local use placements. Compares bytes and, with Pillow, "
        "decoded RGBA. Check visibility, CSS, masks, crops, edits, vector origins and "
        "original creation records manually.",
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("svg", type=Path, nargs="+")
    ap.add_argument("--new-dir", required=True, type=Path, action="append")
    ap.add_argument("--exclude", type=Path, action="append", default=[])
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    for path in args.new_dir + args.exclude:
        if not path.exists():
            ap.error("missing " + str(path))
    try:
        new = register(args.new_dir)
        old = register([HOME / "references", HOME / "assets", *args.exclude], excluded=True)
        results = [check(p, new, old) for p in args.svg]
        out = json.dumps(results, indent=2, ensure_ascii=False)
        if args.out:
            args.out.parent.mkdir(exist_ok=True, parents=True)
            args.out.write_text(out, encoding="utf-8")
            if not Image:
                print("Pillow unavailable: comparing bytes only", file=sys.stderr)
            for r in results:
                print(
                    r["file"],
                    r["imagePlacements"],
                    "placements;",
                    r["uniqueRasterAssets"],
                    "distinct bitmaps;",
                    r["errors"] or "no trace errors",
                )
        else:
            print(out)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    return int(any(r["errors"] for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
