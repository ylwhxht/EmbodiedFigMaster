"""Exercise a clean demo, its renderer and the editor from the repository root."""

from pathlib import Path
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build"
SCRIPTS = ROOT / "method-figure" / "scripts"
EMBODIED = ROOT / "embodied-figmaster" / "scripts"


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def check_detections(src):
    """Recompute suppression from the boxes in the actual drawing and the caption's scores."""
    root = ET.parse(src)
    scores = {"A": .95, "B": .90, "D": .80, "C": .65}
    boxes = {}
    for key in scores:
        item = root.find(f".//*[@id='input-{key}']/{{*}}rect")
        x, y, w, h = (float(item.get(a)) for a in ("x", "y", "width", "height"))
        boxes[key] = (x, y, x+w, y+h, w*h)

    def overlap(a, b):
        u, v = boxes[a], boxes[b]
        area = max(0, min(u[2], v[2]) - max(u[0], v[0])) * max(0, min(u[3], v[3]) - max(u[1], v[1]))
        return area / (u[4] + v[4] - area)

    require([round(overlap("A", k), 2) for k in "BDC"] == [.60, .80, 0], "Check hatched overlaps")
    for mode in ("hard", "soft"):
        queue, ordered = dict(scores), []
        while queue:
            best = max(queue, key=queue.get)
            ordered.append((best, round(queue.pop(best), 2)))
            for key in list(queue):
                iou = overlap(best, key)
                if iou > .50:
                    queue[key] *= 1 - iou if mode == "soft" else 0
                if queue[key] < .20:
                    del queue[key]
        expected = [("A", .95), ("C", .65)] + ([("B", .36)] if mode == "soft" else [])
        require(ordered == expected, f"Check selection order {ordered}")
        retained = {k for k in scores if root.find(f".//*[@id='{mode}-output-{k}']") is not None}
        require(retained == set(dict(ordered)), f"Recheck visible output boxes in {mode}")


def check_flow_preview(node):
    """Test both masks against synthetic geometry, independent of the published art."""
    src = OUT / "review-probe.svg"
    src.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 170" font-size="24">'
        '<rect width="940" height="170" fill="white"/>'
        '<g data-role="context"><circle cx="75" cy="85" r="50"/></g>'
        '<path d="M165 85H265" stroke="black" stroke-width="12"/>'
        '<g data-role="score"><text x="320" y="40">0.90</text><text x="320" y="90">0.36</text>'
        '<text x="320" y="140">0.16</text></g>'
        '<rect data-role="table" x="470" y="10" width="80" height="120"/>'
        '<g data-role="formula"><text x="620" y="80">s + t</text></g>'
        '<text data-role="calculation" x="776" y="80">1 + 2</text></svg>', encoding="utf-8")
    before = src.read_bytes()
    run(node, SCRIPTS / "svg-check.cjs", src, OUT / "check", "178", "7", "940")
    report = json.loads((OUT / "check/review-probe.qa.json").read_text(encoding="utf-8"))
    require(src.read_bytes() == before and report["formulaGroups"] == 1, "Changed SVG or formula count")
    require(report["reviewScoreColumns"][0]["rows"] == 3, "Missed a column of scores")
    for suffix, expected in [("png", (1, 1, 1, 1, 1, 1)), ("detail.png", (0, 1, 1, 1, 1, 1)),
                             ("flow.png", (1, 1, 0, 0, 0, 0))]:
        with Image.open(OUT / "check" / ("review-probe." + suffix)) as im:
            require(im.size == (940, 170), "Unexpected reflow")
            areas = ((0, 150), (150, 300), (300, 450), (450, 600), (600, 750), (750, 940))
            seen = tuple(im.convert("L").crop((a, 0, b, 170)).getextrema()[0] < 125 for a, b in areas)
            require(seen == expected, f"Wrong hidden layers for {suffix}: {seen}")

    src = ROOT / "demo/nms-flow/selection.svg"
    check_detections(src)
    before = src.read_bytes()
    run(node, SCRIPTS / "svg-check.cjs", src, OUT / "check", "178", "7", "1800")
    require(before == src.read_bytes(), "Preview changed the SVG")
    info = json.loads((OUT / "check/selection.qa.json").read_text(encoding="utf-8"))
    require(set(info["typography"]["mainFonts"]) == {"Times New Roman"}, "NMS typeface changed")
    require(info["detailPreview"] == "selection.detail.png" and info["flowPreview"] is None
            and not info["reviewScoreColumns"], "Recheck the suppression mechanism")
    with Image.open(OUT / "check/selection.png") as original, Image.open(
        OUT / "check/selection.detail.png"
    ) as masked:
        require(original.size == masked.size, "Layout changed")
        delta = ImageChops.difference(original.convert("RGB"), masked.convert("RGB"))
        w, h = original.size
        require(not delta.crop((int(w * .31), 0, int(w * .72), h)).getbbox(),
                "The context mask removed part of the mechanism")
        for region in [(0, 0, w//4, h//2), (w*3//4, 0, w, h//2), (w*3//4, h//2, w, h)]:
            require(delta.crop(region).getbbox(), "Expected a hidden input or result")


def check_type_roles(node):
    """Only the literal prompt can differ. An unmarked switch inside a tspan needs review."""
    probe = OUT / "type-roles.svg"
    for mixed in (False, True):
        face = "Times New Roman" if mixed else "Arial"
        probe.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 150" font-family="Arial">'
            '<rect width="700" height="150" fill="white" stroke="#aabbcc"/>'
            f'<text x="12" y="40">Input <tspan font-family="{face}">image</tspan></text>'
            '<g data-role="prompt"><text x="12" y="110" font-family="Consolas">Find the car</text></g>'
            '</svg>', encoding="utf-8")
        run(node, SCRIPTS / "svg-check.cjs", probe, OUT / "check", "178", "7", "700")
        report = json.loads((OUT / "check/type-roles.qa.json").read_text(encoding="utf-8"))
        stats = report["typography"]
        require(stats["reviewMixedFonts"] == mixed and stats["specialFonts"] == {"prompt: Consolas": 1},
                "Font exception or mixed text span classified incorrectly")
        require(sum(stats["textFills"].values()) == 3 and sum(stats["largeRectStrokes"].values()) == 1,
                "Missing text colors or strokes")


def check_embodied_labels(node):
    """Wording reminders must leave technical labels and the original SVG intact."""
    probe = OUT / "embodied-labels.svg"
    probe.parent.mkdir(parents=True, exist_ok=True)
    probe.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 240">'
        '<text id="summary" x="10" y="35">One camera, two routes</text>'
        '<text id="list" x="10" y="70">Verify, report and close</text>'
        '<text x="10" y="105">4 cm shift</text>'
        '<text data-role="prompt" x="10" y="140">Two cups on the tray</text>'
        '<g data-role="code"><text x="10" y="175">state, reward, done = step()</text></g>'
        '<text x="10" y="210">Recheck the grip before lifting</text></svg>',
        encoding="utf-8",
    )
    before = probe.read_bytes()
    run(node, EMBODIED / "svg-check.cjs", probe, OUT / "check", "178", "7", "900")
    qa = json.loads((OUT / "check/embodied-labels.qa.json").read_text(encoding="utf-8"))
    require({x["id"] for x in qa["reviewWording"]} == {"summary", "list"}, "Review label flags")
    require(probe.read_bytes() == before and qa["numberOfTexts"] == 6, "Labels were modified")


def main():
    node = shutil.which("node")
    require(node, "Install Node.js 22.15 or newer")
    for f in [*SCRIPTS.glob("*.cjs"), *EMBODIED.glob("*.cjs"), ROOT / "demo/nerf/engine.cjs"]:
        run(node, "--check", f)
    check_embodied_labels(node)
    data = OUT / "nerf"
    if not data.exists():
        run(sys.executable, "demo/nerf/build.py")
    run(sys.executable, "demo/nerf/verify.py", data)
    run(
        sys.executable,
        SCRIPTS / "check_sources.py",
        data / "final.svg",
        "--new-dir",
        data / "images",
        "--out",
        OUT / "sources.json",
    )
    record = json.loads((OUT / "sources.json").read_text(encoding="utf-8"))[0]
    require(
        (record["imagePlacements"], record["uniqueRasterAssets"]) == (6, 4), "Image count changed"
    )
    check_flow_preview(node)
    check_type_roles(node)
    for key in ("nerf", "swin", "moco", "rag", "mae"):
        svg = ROOT / "demo/ablation" / key / "figmaster-3.5.svg"
        run(node, SCRIPTS / "svg-check.cjs", svg, OUT / "check" / key, "178", "7", "1800")
        report = json.loads((OUT / "check" / key / "figmaster-3.5.qa.json").read_text(encoding="utf-8"))
        require(not report["typography"]["reviewMixedFonts"], f"Review main typefaces for {key}")
        require(not report["reviewScoreColumns"] and not report["reviewLayers"]["table"],
                f"Review numerical annotations for {key}")
    layouts = {ROOT / "demo/layouts/swin-pipeline.svg": "Arial",
               ROOT / "demo/layouts/mae-path.svg": "Arial",
               ROOT / "demo/layouts/moco-pair.svg": "Comic Sans MS"}
    for svg in [data / "final.svg", ROOT / "demo/decoder-mask/decoder-mask.svg",
                ROOT / "demo/moco-flow/overview.svg", ROOT / "demo/rag-flow/evidence.svg", *layouts]:
        run(node, SCRIPTS / "svg-check.cjs", svg, OUT / "check", "178", "7", "1800")
        png = OUT / "check" / (svg.stem + ".png")
        qa = json.loads(png.with_suffix(".qa.json").read_text(encoding="utf-8"))
        require(qa["flowPreview"] is None, "Unexpected formula preview for unmarked SVG")
        if svg in layouts:
            require(set(qa["typography"]["mainFonts"]) == {layouts[svg]}, f"Check font in {svg.name}")
            require(not qa["missingIds"] and not qa["duplicateIds"], f"Check references in {svg.name}")
        with Image.open(png) as im:
            width = im.width * 25.4 / im.info["dpi"][0]
            require(abs(width - 178) < 0.05, f"Unexpected print width {width}")
            if svg.name == "final.svg":
                # Check that the novel view has rendered instead of a blank panel.
                box = im.convert("RGB").crop((1490, 610, 1740, 800))
                require(box.getextrema()[0][0] < 160, "Missing view C")
    run(node, "tests/browser.cjs")


if __name__ == "__main__":
    main()
