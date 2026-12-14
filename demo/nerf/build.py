"""Build the editable NeRF diagram and its numerical checks in a fresh directory."""

import argparse
import itertools
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "method-figure" / "scripts"))

from pen import ICE, MINT, B, D, Fig, K, M, O, T, W
from verify import verify


def rgb(channels):
    return "#" + "".join(f"{c:02x}" for c in channels)


def blend(weights, colors):
    return rgb(round(sum(w * int(c[j : j + 2], 16) for w, c in zip(weights, colors))) for j in (1, 3, 5))


def draw(out):
    images = out / "images"
    geo = json.loads((out / "geometry.json").read_text(encoding="utf-8"))
    f = Fig(1800, 902, "NeRF — From posed photographs to a novel view", font="Comic Sans MS")
    observed = rgb(geo["A"]["rgb"])
    berry = "#fbf2f6"

    def lens(x, y, c, scale=1, name="pinhole"):
        s = scale
        with f.group(name):
            f.path(
                f"M{x - 23 * s} {y - 14 * s} h{9 * s} l{5 * s} {-8 * s} "
                f"h{18 * s} l{5 * s} {8 * s} h{9 * s} q{5 * s} 0 {5 * s} {5 * s} "
                f"v{23 * s} q0 {5 * s} {-5 * s} {5 * s} h{-46 * s} "
                f"q{-5 * s} 0 {-5 * s} {-5 * s} v{-23 * s} "
                f"q0 {-5 * s} {5 * s} {-5 * s}Z",
                c,
                3.4,
                W,
            )
            f.dot(x, y + 2 * s, 10 * s, W, c, 3)
            f.dot(x + 18 * s, y - 6 * s, 2.5 * s, c, None)

    def mark_point(x, y, r=11):
        f.dot(x, y, r + 3.3, None, W, 3.5)
        f.dot(x, y, r, None, K, 2.5)

    def tag_label(x, y, title, c=B, cols=46, eq=True):
        f.rect(x - cols / 2, y - 17, cols, 35, W, None, 7)
        if eq:
            f.eq(x, y, title, 31, c)
        else:
            f.t(x, y, title, 27, c, True)

    def swatch(x, y, fill, r=17):
        f.rect(x - r, y - r, r * 2, r * 2, fill, K, 5, 2.3)

    def chip(x, y, text, c, bg):
        f.rect(x - 36, y - 24, 72, 48, bg, c, 10, 2.5)
        f.eq(x, y, text, 33, c)

    def flow(p, q, c=K, name="flow", lw=3.4, halo=0):
        f.arrow([p, q], c, lw, head=14, name=name, halo=halo)

    with f.group("posed-views-of-the-locomotive"):
        f.t(18, 32, "NeRF", 42, K, True, "l")
        f.t(166, 32, "3D scene overview", 35, B, True, "l")
        xx, yy, ww = -17, 31, 555
        hh = ww * 664 / 840
        f.img(images / "hero.png", xx, yy, ww, hh, name="engine-in-world-coordinates")
        Xp, Yp = geo["hero"]["point"]
        px, py = xx + Xp * ww, yy + Yp * hh
        # Project each camera on the overview, then slide its icon along the ray to fit.
        for key, c, xx1 in [("A", B, 19), ("B", T, 272)]:
            with f.group("view-" + key):
                xp, yp = geo[key]["projectionOnHero"]
                ycam = 432
                xcam = px + (xp - Xp) * ww * (ycam - py) / ((yp - Yp) * hh)
                dx, dy = xcam - px, ycam - py
                ln = math.hypot(dx, dy)
                nx, ny = dx / ln, dy / ln

                def ray(t, nx=nx, ny=ny):
                    return (px + t * nx, py + t * ny)

                f.line([ray(12), ray(ln)], W, 8.9)
                f.line([ray(12), ray(ln)], c, 3.8)
                flow(ray(ln - 42), ray(ln - 78), c, "direction-" + key, 3.8)
                lens(xcam, ycam, c, 1.05, "camera-" + key)
                tag_label(xcam + (59 if key == "A" else -71), ycam - 13, "d_{" + key + "}", c)
                w = 233
                h = w * 352 / 480
                y1 = 478
                f.img(images / f"{key}.png", xx1, y1, w, h, 15, c, "observation-" + key)
                f.badge(xx1 + 22, y1 + 22, key, c, 23)
                ax, ay = geo[key]["point"]
                mark_point(xx1 + ax * w, y1 + ay * h, 9)
                with f.group("highlight-detail-" + key):
                    mx, my = xx1 + 43, 698
                    f.dot(mx, my, 41, W, c, 3)
                    f.defs.append(f'<clipPath id="lens{key}"><circle cx="{mx}" cy="{my}" r="38"/></clipPath>')
                    f.raw(f'<g clip-path="url(#lens{key})">')
                    f.img(
                        images / f"{key}.png",
                        mx - ax * 538,
                        my - ay * (538 * 352 / 480),
                        538,
                        538 * 352 / 480,
                        name="same-point-" + key,
                    )
                    f.raw("</g>")
                    mark_point(mx, my, 6)
                f.eq(xx1 + 137, 696, "c(x, d_{" + key + "})", 30, c)
                swatch(xx1 + 212, 696, rgb(geo[key]["rgb"]), 16)
        f.line([(px + 12, py - 11), (px + 160, 97), (546, 97)], W, 8)
        f.line([(px + 12, py - 11), (px + 160, 97), (546, 97)], B, 3, "8 7")
        tag_label(451, 96, "Same x", B, 120, False)
        mark_point(px, py, 11)
        f.rect(128, 427, 234, 41, W, None, 9)
        f.t(245, 447, "Posed RGB views", 27, K, True, limit=229)
        f.t(136, 762, "Highlight at x", 27, B, True)
        f.t(388, 762, "Red paint at x", 27, T, True)
        f.line([(43, 795), (476, 795)], "#cbd3de", 2.1)
        f.t(117, 849, "Pixel in A", 29, M, True)
        f.eq(247, 851, "C(r_{A})", 34, K)
        swatch(331, 851, observed, 17)
        flow((368, 851), (548, 851), M, "reference-color")

    def waves(x, y, col):
        for i in range(3):
            f.line([(x, y + 19 * i), (x + 78, y + 19 * i)], "#c9d7e8", 1.8)
            f.line(
                [
                    (x + j * 78 / 96, y + 19 * i - 8 * math.sin(2 * math.pi * j * (2**i) / 96))
                    for j in range(97)
                ],
                col,
                2.45,
            )

    def net(x, y, xs, ns, col, name):
        with f.group(name):
            pts = [[(x + j * xs, y + (i - (n - 1) / 2) * 26) for i in range(n)] for j, n in enumerate(ns)]
            for row, row2 in itertools.pairwise(pts):
                for p in row:
                    for q in row2:
                        f.line([p, q], "#8197b9", 1.65)
            for j, row in enumerate(pts):
                for i, p in enumerate(row):
                    f.dot(*p, 8.3, W if (i + j) % 3 else col, col, 2.2)

    with f.group("field-architecture-for-each-network"):
        f.rect(545, 42, 679, 299, "#f3f7ff", B, 22, 3.25)
        with f.group("coarse-and-fine-field-types"):
            f.rect(605, 15, 562, 56, ICE, B, 12, 3)
            f.t(628, 43, "Neural radiance fields", 35, B, True, "l")
            f.eq(1097, 43, "F_{c}, F_{f}", 34, B)
        f.t(624, 107, "Position", 27, B, True)
        f.eq(621, 147, "γ_{10}(x)", 33, B)
        waves(693, 104, B)
        flow((787, 125), (814, 125), B, "encoded-position")
        net(828, 126, 42, [3, 4, 3], B, "position-network")
        f.t(864, 207, "MLP", 27, B, True)
        f.t(624, 223, "Direction", 27, T, True)
        f.eq(621, 262, "γ_{4}(d)", 33, T)
        waves(693, 223, T)
        f.arrow(
            [(922, 126), (964, 126), (964, 105), (1069, 105)], K, name="density-output-from-position-only"
        )
        f.dot(964, 126, 5, K, None)
        f.eq(1116, 103, "σ(x)", 33, K)
        f.t(1116, 150, "Density", 27, K, True)
        f.arrow([(964, 126), (964, 220)], K, name="position-feature")
        f.t(986, 183, "Feature", 26, K, False, "l")
        flow((783, 242), (940, 242), T, "direction-to-concat")
        f.dot(964, 242, 21, W, K, 2.8)
        f.t(964, 240, "||", 26, K, True)
        flow((986, 242), (1012, 242), K, "concatenated-feature")
        net(1025, 242, 41, [3, 2], T, "rgb-head")
        flow((1078, 242), (1104, 242), T, "color-output")
        f.eq(1159, 241, "c(x, d)", 33, T)
        f.t(1151, 288, "RGB", 26, T, True)
        f.t(734, 311, "Positional encoding", 27, D, True)
        f.t(963, 302, "Concat.", 26, D)
        flow((1225, 177), (1265, 177), K, "samples-to-composite")

    # Constructed example. The fourth coarse sample coincides with the observed point.
    u = [0.39, 1.46, 2.565, 3.45, 4.745, 5.315, 6.455, 7.44]
    mass = [0.009, 0.011, 0.096, 0.708, 0.145, 0.019, 0.008, 0.004]
    colors = ["#bac9d7", "#cdd5dc", "#ce4634", "#fff5f0", "#fbb39a", "#c03723", "#d89c58", "#354251"]
    coarse_rgb = blend(mass, colors)
    # Consistent support for the second pass. The constructed weights sum to one at both levels.
    extra = [2.12, 3.03, 3.884, 4.289]
    uf = sorted(u + extra)
    mf = [0.001, 0.002, 0.003, 0.004, 0.021, 0.879, 0.062, 0.017, 0.007, 0.002, 0.001, 0.001]
    fc = [
        "#b9c9d0",
        "#d2d1d1",
        "#bf765c",
        "#ecab90",
        "#eea899",
        "#fff7f2",
        "#fef1e5",
        "#f4bfae",
        "#df8875",
        "#cf3426",
        "#d0a769",
        "#415366",
    ]
    fine_rgb = blend(mf, fc)
    tp = math.dist(geo["point"], geo["A"]["orig"])
    audit = {
        "illustration_only": True,
        "origin": geo["A"]["orig"],
        "P": geo["point"],
        "tP": tp,
        "tn": tp - 3.45,
        "tf": tp - 3.45 + 8,
        "observed": observed,
        "additional_depths_in_bins": extra,
    }
    for k, us, ws, cs, color in [("coarse", u, mass, colors, coarse_rgb), ("fine", uf, mf, fc, fine_rgb)]:
        if not (len(us) == len(ws) == len(cs) and math.isclose(sum(ws), 1)):
            raise ValueError(f"Invalid {k} sample data")
        residual = 1.0
        tbl = []
        for n, (t, w, c) in enumerate(zip(us, ws, cs)):
            alpha = w / residual if n < len(ws) - 1 else 1.0
            if not math.isclose(residual * alpha, w, abs_tol=1e-8):
                raise ValueError(f"Invalid {k} sample weight")
            tbl.append(
                {"depth": tp - 3.45 + t, "distance_in_bins": t, "T": residual, "alpha": alpha, "w": w, "c": c}
            )
            residual *= 1 - alpha
        audit[k] = {"samples": tbl, "pixel": color}
    (out / "ray.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    with f.group("volume-rendering-of-ray-A"):
        f.t(1528, 31, "How does a ray get its color?", 34, O, True, limit=522)
        f.t(1511, 73, "Example weights for ray A", 26, D)
        f.eq(1313, 116, "c_{i}", 32)
        f.eq(1313, 194, "w_{i}", 32)
        for i, (m, c) in enumerate(zip(mass, colors)):
            x = 1361 + i * 39.3
            with f.group("coarse-sample-" + str(i + 1)):
                f.rect(x - 15, 100, 30, 30, c, K, 5, 2.2)
                f.line([(x, 138), (x, 215)], "#bcc7d5", 2, "4 6")
                h = 97 * m
                f.rect(x - 13, 216 - h, 26, h, O, None, min(4, h * 0.5))
        f.line([(1340, 217), (1656, 217)], K, 2.6)
        flow((1667, 154), (1713, 154), O, "ordered-weighted-sum")
        swatch(1748, 154, coarse_rgb, 24)
        f.eq(1747, 207, "Ĉ_{c}", 34, O)
        f.eq(1522, 254, "w_{i} = T_{i} (1 − exp(−σ_{i} δ_{i}))", 35, K)
        f.rect(1372, 284, 296, 57, "#fff8ed", O, 12, 2.6, name="weighted-color-detail")
        f.eq(1520, 311, "Ĉ(r) = ∑_{i} w_{i} c_{i}", 36, O)

    with f.group("hierarchical-sampling-for-a-single-ray"):
        f.rect(545, 400, 853, 314, W, O, 20, 3, "10 8")
        f.rect(662, 377, 566, 44, W, None, 4)
        f.t(938, 399, "Where should we sample again?", 33, O, True)
        with f.group("render-sum-magnified"):
            f.rect(1294, 395, 55, 10, W, None, 0)
            f.line([(1264, 461.5), (1396, 341)], O, 2.8, "7 7", name="sum-to-formula")
            f.dot(1396, 341, 4.4, O, None)
        x0 = 747
        step = 41.5
        x1 = x0 + len(u) * step
        top = 477
        bottom = 660
        f.t(642, 464, "Coarse", 30, B, True)
        f.t(642, 505, "1 per bin", 26, K)
        f.t(642, 569, "Draw from", 26, D)
        f.eq(642, 608, "w_{i} / ∑_{j} w_{j}", 30, O)
        f.t(642, 652, "Fine", 30, T, True)
        f.eq(642, 690, "N_{c} + N_{f}", 29, K)
        f.eq(912, 441, "r(t) = o + td", 30, K)
        f.eq(x0, 441, "t_{n}", 28, D)
        f.eq(x1, 441, "t_{f}", 28, D)
        f.arrow([(x0 - 9, top), (x1 + 13, top)], K, 2.8, head=11, name="stratified-ray")
        f.arrow([(x0 - 9, bottom), (x1 + 13, bottom)], K, 2.8, head=11, name="merged-ray")
        for i in range(len(u) + 1):
            x = x0 + step * i
            f.line([(x, top - 15), (x, top + 15)], D, 2)
        for i, (t, prob) in enumerate(zip(u, mass)):
            x = x0 + t * step
            f.line([(x, top + 10), (x, bottom - 10)], "#9eafc8", 1.9, "4 7")
            m = prob * 112
            f.rect(x0 + i * step + 1.5, 595 - m, step - 3, m, "#ed9948", None, 0)
            for yy2 in [top, bottom]:
                f.dot(x, yy2, 8.8, B, W, 2.6)
        f.line([(x0, 595), (x1, 595)], O, 2.6)
        for v in extra:
            x = x0 + v * step
            f.path(f"M{x} {bottom - 8}l8 8 -8 8 -8 -8Z", W, 1.4, O)
        f.rect(804, 602, 221, 40, W, None, 4)
        f.path("M824 612 l9 9 -9 9 -9 -9Z", W, 1.4, O)
        f.t(926, 621, "New samples", 26, O, True)
        f.arrow([(1247, 502), (1247, 563), (1089, 563)], O, 3.1, name="coarse-weights-to-PDF")
        f.eq(1167, 535, "w_{i}", 31, O)
        f.t(1175, 596, "Normalize", 26, O, True)
        f.arrow([(1053, 602), (1053, 636)], O, 3.1, name="draw-fine-samples")
        for y, tag, col, bg, output in [(top, "c", B, ICE, coarse_rgb), (bottom, "f", T, MINT, fine_rgb)]:
            chip(1144, y, "F_{" + tag + "}", col, bg)
            flow((1182, y), (1221, y), K, "field-to-render-" + tag)
            f.dot(1247, y, 23, W, O, 2.7)
            f.eq(1247, y, "∑", 30, O)
            flow((1271, y), (1301, y), K, "render-to-pixel-" + tag)
            swatch(1329, y, output, 18)
            f.eq(1328, y + (-42 if tag == "f" else 44), "Ĉ_{" + tag + "}(r)", 32, col)
        f.arrow(
            [(1347, top), (1418, top), (1418, 754), (1294, 754), (1294, 793)],
            M,
            3.1,
            name="coarse-supervision",
        )
        f.arrow([(1329, 679), (1329, 731), (1187, 731), (1187, 793)], M, 3.1, name="fine-supervision")

    with f.group("joint-optimization"):
        f.card(552, 793, 785, 88, M, berry, shadow=True, lw=3, name="training-loss")
        f.tab(868, 792, "Train both networks", M, "#f9e7f0", 30, stroke=M)
        f.eq(947, 849, "ℒ = ∑_{r}  ( ‖Ĉ_{c}(r) − C(r)‖² + ‖Ĉ_{f}(r) − C(r)‖² )", 32, K)
        f.arrow(
            [(552, 817), (515, 817), (515, 266), (545, 266)], M, 3.4, "8 7", name="update-field-parameters"
        )

    with f.group("inference-from-a-new-camera"):
        f.t(1614, 396, "After training", 33, T, True)
        lens(1491, 462, T, 1.03, "test-camera")
        f.t(1652, 461, "New camera pose", 28, K, True)
        flow((1616, 487), (1616, 509), T, "test-rays")
        f.t(1614, 532, "Reuse both fields", 28, T, True)
        flow((1616, 553), (1616, 583), T, "novel-fine-color")
        f.img(images / "C.png", 1451, 587, 332, 332 * 486 / 684, 16, T, "illustrative-output-C")
        f.badge(1474, 610, "C", T, 23)
        f.t(1616, 861, "Novel view (example)", 29, T, True)
        f.eq(1700, 564, "Ĉ_{f}(r)", 29, T)

    f.save(out / "final.svg")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "build" / "nerf",
        help="New or empty directory (default: build/nerf in the repository)",
    )
    out = parser.parse_args().out.expanduser().resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Output path is in use. Choose a new or empty directory with --out.")
    node = shutil.which("node")
    if node is None:
        parser.error("Install Node.js 22 or later and make node available on PATH.")
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([node, HERE / "engine.cjs"], cwd=out, check=True)
    draw(out)
    report = verify(out)
    (out / "geometry-check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Verified", out / "final.svg")


if __name__ == "__main__":
    main()
