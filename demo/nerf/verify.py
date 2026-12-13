"""Recompute the geometry and ray colors of a generated NeRF figure, without writing files."""

import argparse
import base64
import json
import xml.etree.ElementTree as ET
from math import cos, dist, isclose, radians, sin
from pathlib import Path

from PIL import Image


def check(condition, message):
    if not condition:
        raise ValueError(message)


def project(cam, point):
    """Reconstruct a perspective projection from the camera angles and distance."""
    a, e = radians(cam["az"]), radians(cam["el"])
    basis = [
        [cos(a), 0, sin(a)],
        [sin(a) * sin(e), cos(e), -cos(a) * sin(e)],
        [-sin(a) * cos(e), sin(e), cos(a) * cos(e)],
    ]
    local = [point[0], point[1] - cam["center"], point[2]]
    x, y, z = [sum(i * j for i, j in zip(local, axis)) for axis in basis]
    scale = cam["f"] * cam["D"] / (cam["D"] - z)
    return [0.5 * cam["w"] + x * scale, 0.5 * cam["h"] - y * scale]


def map_svg(image, xy, cam):
    return [
        float(image.get(pos)) + float(image.get(size)) * pixel / cam[dim]
        for pos, size, pixel, dim in zip(("x", "y"), ("width", "height"), xy, ("w", "h"))
    ]


def check_mark(group, xy):
    rings = [
        e for e in group.findall(".//{*}circle") if dist(xy, [float(e.get("cx")), float(e.get("cy"))]) < 0.01
    ]
    check(len(rings) >= 2, f"Missing double ring at {xy}")


def check_ray(level, samples, expected):
    channels = [0, 0, 0]
    transmission = 1
    for s in samples:
        check(0 <= s["alpha"] <= 1, f"{level} opacity out of range")
        check(isclose(transmission, s["T"]), f"{level} transmittance mismatch")
        weight = transmission * s["alpha"]
        check(abs(weight - s["w"]) < 1e-9, f"{level} weight mismatch")
        for i, value in enumerate(bytes.fromhex(s["c"][1:])):
            channels[i] += weight * value
        transmission *= 1 - s["alpha"]
    pixel = "#" + bytes(map(round, channels)).hex()
    check(transmission == 0 and pixel == expected, f"{level} color mismatch")
    return {"point_count": len(samples), "pixel": pixel, "weighted_channels": channels}


def verify(out):
    geo = json.loads((out / "geometry.json").read_text(encoding="utf-8"))
    ray = json.loads((out / "ray.json").read_text(encoding="utf-8"))
    root = ET.parse(out / "final.svg").getroot()
    ids = {node.get("id"): node for node in root.iter() if node.get("id")}
    point = geo["point"]
    # A second landmark on the brass band, to the right of the selected point in both views.
    band = [-1.142, 2.355 + 0.749 * 0.343, 0.749 * (1 - 0.343**2) ** 0.5]
    report = {"P": point, "Q": band, "views": {}, "rays": {}}
    placements = {
        "hero": ["engine-in-world-coordinates"],
        "A": ["observation-A", "same-point-A"],
        "B": ["observation-B", "same-point-B"],
        "C": ["illustrative-output-C"],
    }
    check(len(root.findall(".//{*}image")) == 6, "Expected six embedded images")
    for key, names in placements.items():
        path = out / "images" / f"{key}.png"
        raw = path.read_bytes()
        for name in names:
            mime, data = ids[name].get("href").split(",", 1)
            check(
                mime == "data:image/png;base64" and base64.b64decode(data, validate=True) == raw,
                f"{name} does not embed {path.name}",
            )
        cam = geo[key]
        with Image.open(path) as image:
            image.load()
            check(image.size == (cam["w"], cam["h"]), f"{key} dimensions mismatch")
            if key == "C":
                continue  # The back view occludes the selected point.
            p, q = project(cam, point), project(cam, band)
            rgb = list(image.getpixel(tuple(map(round, p))))[:3]
        check(rgb == cam["rgb"], f"{key} observed pixel mismatch")
        check(
            dist([p[0] / cam["w"], p[1] / cam["h"]], cam["point"]) < 1e-10, f"{key} projected point mismatch"
        )
        screen = map_svg(ids[names[0]], p, cam)
        check_mark(root, screen)
        row = {"P_pixels": p, "Q_pixels": q, "RGB": rgb, "SVG_center": screen}
        report["views"][key] = row
        if key == "hero":
            continue
        lp, lq = (map_svg(ids[names[1]], xy, cam) for xy in (p, q))
        check_mark(ids[f"highlight-detail-{key}"], lp)
        check(lp[0] < lq[0] and dist(lp, lq) < 38, f"{key} band outside inset")
        actual = project(geo["hero"], cam["orig"])
        ox, oy = map_svg(ids["engine-in-world-coordinates"], actual, geo["hero"])
        camera = ids[f"camera-{key}"].find("{*}circle")
        # build.py offsets the lens center by two scaled units below the icon's anchor.
        lx, ly = float(camera.get("cx")), float(camera.get("cy")) - 2 * 1.05
        sx, sy = report["views"]["hero"]["SVG_center"]
        miss = abs((lx - sx) * (oy - sy) - (ly - sy) * (ox - sx)) / dist((ox, oy), (sx, sy))
        check(miss < 1e-7, f"{key} camera off ray")
        row.update(inset_P=lp, inset_Q=lq, projected_camera_line_deviation_svg_units=miss)

    check(ray["observed"] == "#" + bytes(geo["A"]["rgb"]).hex(), "Wrong reference color")
    check(isclose(ray["tP"], dist(geo["A"]["orig"], point)), "Wrong ray depth")
    coarse = [s["distance_in_bins"] for s in ray["coarse"]["samples"]]
    fine = [s["distance_in_bins"] for s in ray["fine"]["samples"]]
    check(len(coarse) == 8 and all(i <= t < i + 1 for i, t in enumerate(coarse)), "Invalid coarse bins")
    check(
        len(fine) == 12 and fine == sorted(coarse + ray["additional_depths_in_bins"]),
        "Fine samples must merge the eight old depths with four new depths",
    )
    for level in ("coarse", "fine"):
        data = ray[level]
        for sample in data["samples"]:
            check(isclose(sample["depth"], ray["tn"] + sample["distance_in_bins"]), "Ray depth mismatch")
        report["rays"][level] = check_ray(level, data["samples"], data["pixel"])
        group = ids["hierarchical-sampling-for-a-single-ray"]
        check(
            any(r.get("fill") == data["pixel"] for r in group.findall("{*}rect")),
            f"{level} swatch absent from SVG",
        )
    report["embedded_images"] = placements
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing final.svg and the generated files")
    print(json.dumps(verify(parser.parse_args().directory), indent=2))
