"""Inspect static SVG layers, embedded rasters and local <use> placements.
python inspect_layers.py figure.svg --json audit.json
Use --known-only only for a closed test limited to the skill's own assets.
"""

import argparse
import base64
import hashlib
import json
import re
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

try:
    from PIL import Image
except ImportError:
    Image = None

HOME = Path(__file__).resolve().parents[1]
EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp", ".tif", ".tiff"}
SHAPES = {"path", "line", "rect", "polyline", "circle", "ellipse", "polygon"}
DEFINITIONS = {"defs", "symbol", "clipPath", "mask", "pattern", "marker", "filter", "metadata"}
XLINK = "{http://www.w3.org/1999/xlink}href"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def index():
    # A reference remains forbidden even if a copy is present in assets/.
    return {
        sha(p.read_bytes()): p.relative_to(HOME).as_posix()
        for folder in ("assets", "references")
        for p in sorted((HOME / folder).rglob("*"))
        if p.is_file() and p.suffix.lower() in EXT
    }


def tag(el):
    return el.tag.rsplit("}", 1)[-1]


def href(el):
    return el.get("href", el.get(XLINK, "")).strip()


def svg_root(data):
    root = ET.fromstring(data)
    if tag(root) != "svg":
        raise ValueError("expected SVG")
    return root


def embedded(el):
    head, _, data = href(el).partition(",")
    if not re.fullmatch(r"data:image/[^;]+(?:;[^;]+)*;base64", head, re.I) or "svg" in head.lower():
        raise ValueError("image not an embedded raster asset")
    try:
        blob = base64.b64decode("".join(data.split()), validate=True)
    except ValueError as exc:
        raise ValueError("bad image encoding") from exc
    if not blob:
        raise ValueError("empty image data")
    return blob


def raster_info(blob):
    """Normalize decoder failures so one bad image cannot discard a batch report."""
    if not Image:
        # Never accept arbitrary bytes just because an identically named file exists.
        if not (
            blob.startswith(
                (
                    b"\x89PNG\r\n\x1a\n",
                    b"\xff\xd8\xff",
                    b"GIF87a",
                    b"GIF89a",
                    b"BM",
                    b"II*\0",
                    b"MM\0*",
                    b"II+\0",
                    b"MM\0+",
                )
            )
            or (blob[:4] == b"RIFF" and blob[8:12] == b"WEBP")
            or (blob[4:8] == b"ftyp" and b"avif" in blob[8:64])
        ):
            raise ValueError("unrecognized raster signature; install Pillow to check decoding")
        return {"decodedSha256": None}
    try:
        with Image.open(BytesIO(blob)) as im:
            if getattr(im, "is_animated", False):
                raise ValueError("animated image, expected a static image")
            rgba = im.convert("RGBA")
            digest = sha((str(im.size) + " RGBA ").encode("ascii") + rgba.tobytes())
            return dict(
                decodedSha256=digest,
                pixels=list(im.size),
                transparent=rgba.getchannel("A").getextrema()[0] < 255,
            )
    except Exception as exc:  # Pillow's format plugins raise several unrelated exceptions.
        raise ValueError(f"image decode failed ({type(exc).__name__}): {exc}") from exc


def hidden(el):
    style = dict(el.attrib)
    for rule in el.get("style", "").lower().split(";"):
        key, sep, value = rule.partition(":")
        if sep:
            style[key.strip()] = value.strip()
    if style.get("display") == "none" or style.get("visibility") in ("hidden", "collapse"):
        return True
    sizes = ("width", "height") if tag(el) in ("image", "svg") else ()
    return any(
        re.fullmatch(r"0+(?:\.0+)?(?:[a-z]+|%)?", style.get(k, "").strip())
        for k in ("opacity", *sizes)
    )


def placements(root, ids, names, failures):
    """Resolve reachable images only. A definition and each instance are distinct."""
    uses = defaultdict(list)
    drawn = Counter()
    refs = 0

    def walk(el, chain=(), active=frozenset(), target=False):
        nonlocal refs
        kind = tag(el)
        if (kind in DEFINITIONS and not (target and kind == "symbol")) or hidden(el):
            return
        if kind == "use":
            link = href(el)
            if not link.startswith("#") or link[1:] not in ids:
                failures.append(f"{names[el]}: missing local use target {link[:80]}")
            elif link in active:
                failures.append(f"{names[el]}: cyclic use {link}")
            else:
                walk(ids[link[1:]], chain + (names[el],), active | {link}, True)
            return
        if kind == "image":
            uses[el].append("/".join((*chain, names[el])))
            if chain:
                refs += 1
            return
        if kind in SHAPES or (kind == "text" and "".join(el.itertext()).strip()):
            drawn[kind] += 1
        for child in el:
            walk(child, chain, active)

    walk(root)
    return uses, drawn, refs


def inspect(svg, files=None, strict=False):
    warnings, fail = [], []
    report = dict(
        file=Path(svg).name,
        sha256=None,
        text=0,
        groups=0,
        segmentedText=0,
        vectors=0,
        imagePlacements=0,
        localImageReferences=0,
        uniqueImages=0,
        fonts={},
        assets=[],
        warnings=warnings,
        failures=fail,
    )
    try:
        data = Path(svg).read_bytes()
        report["sha256"] = sha(data)
        root = svg_root(data)
    except (OSError, ET.ParseError, ValueError, LookupError) as exc:
        fail.append(f"cannot read SVG: {exc}")
        return report

    ids, names, faces = {}, {}, Counter()
    for n, el in enumerate(root.iter()):
        kind = tag(el)
        key = el.get("id")
        names[el] = key or f"{kind}-{n}"
        if key:
            if key in ids:
                fail.append("duplicate id " + key)
            ids[key] = el
        if (
            kind in ("script", "foreignObject", "set")
            or kind.startswith("animate")
            or any(k.lower().startswith("on") for k in el.attrib)
        ):
            fail.append("non-static content")
        if kind != "image" and href(el) and not href(el).startswith("#"):
            fail.append("nonlocal link")
        if el.get("font-family"):
            faces[el.get("font-family").split(",")[0]] += 1
        if kind == "text" and any(tag(e) == "tspan" for e in el):
            report["segmentedText"] += 1
        if kind == "g":
            report["groups"] += 1

    try:
        uses, drawn, refs = placements(root, ids, names, fail)
    except RecursionError:
        fail.append("SVG nesting or use chain too deep")
        return report

    media = {}
    for el, name in names.items():
        if tag(el) != "image":
            continue
        try:
            blob = embedded(el)
            if el not in uses:
                warnings.append("unused image: " + name)
                continue
            digest = sha(blob)
            if digest not in media:
                rel = files.get(digest, "") if files is not None else ""
                info = raster_info(blob)
                if rel.startswith("references/"):
                    fail.append("reference embedded as art: " + rel)
                if files is not None and not rel:
                    (fail if strict else warnings).append("unregistered asset " + digest[:12])
                media[digest] = dict(file=rel or None, sha256=digest, uses=0, placements=[], **info)
            media[digest]["uses"] += len(uses[el])
            media[digest]["placements"].extend(uses[el])
        except ValueError as exc:
            fail.append(f"{name}: {exc}")

    count = sum(map(len, uses.values()))
    vectors = sum(drawn[t] for t in SHAPES)
    if not drawn and not count:
        fail.append("no placed text, vector shapes or images")
    if not drawn["text"] or not vectors:
        warnings.append("verify editability manually")
    if not report["groups"]:
        warnings.append("no semantic groups")
    if count and not Image:
        warnings.append("Pillow unavailable: byte hashes only, image decoding not checked")
    report.update(
        text=drawn["text"],
        vectors=vectors,
        fonts=dict(faces),
        imagePlacements=count,
        localImageReferences=refs,
        uniqueImages=len(media),
        assets=list(media.values()),
    )
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("svg", nargs="+", type=Path)
    ap.add_argument(
        "--known-only", action="store_true", help="Require registered standalone assets."
    )
    ap.add_argument("--json", type=Path)
    opt = ap.parse_args()
    try:
        files = index()
        reports = [inspect(p, files, opt.known_only) for p in opt.svg]
        if opt.json:
            opt.json.parent.mkdir(parents=True, exist_ok=True)
            opt.json.write_text(json.dumps(reports, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        ap.error(str(exc))
    for r in reports:
        print(json.dumps({k: v for k, v in r.items() if k != "assets"}, ensure_ascii=False))
    return int(any(r["failures"] for r in reports))


if __name__ == "__main__":
    raise SystemExit(main())
