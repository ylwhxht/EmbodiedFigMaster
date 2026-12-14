"""Exercise a clean demo, its renderer and the editor from the repository root."""

from pathlib import Path
import json
import shutil
import subprocess
import sys

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build"
SCRIPTS = ROOT / "method-figure" / "scripts"


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def check_flow_preview(node):
    """Only the auxiliary equation may disappear. Check the original stays intact."""
    src = ROOT / "demo/nms-flow/selection.svg"
    before = src.read_bytes()
    run(node, SCRIPTS / "svg-check.cjs", src, OUT / "check", "178", "7", "1800")
    require(before == src.read_bytes(), "Preview changed the SVG")
    info = json.loads((OUT / "check/selection.qa.json").read_text(encoding="utf-8"))
    require(set(info["typography"]["mainFonts"]) == {"Times New Roman"}
            and info["typography"]["specialFonts"] == {"formula: Times New Roman": 1},
            "Expected a separate entry for the NMS score rule")
    require(info["formulaGroups"] == 1 and info["flowPreview"] == "selection.flow.png",
            "Missing separate preview with formula hidden")
    with Image.open(OUT / "check/selection.png") as original, Image.open(
        OUT / "check/selection.flow.png"
    ) as masked:
        require(original.size == masked.size == (1800, 862), "Layout changed")
        region = ImageChops.difference(original.convert("RGB"), masked.convert("RGB")).getbbox()
        require(region and region[0] >= 990 and region[1] >= 400
                and region[2] <= 1300 and region[3] <= 468,
                f"Changes outside the score rule: {region}")
        require(masked.convert("RGB").crop(region).getextrema() == ((255, 255),) * 3,
                "The equation is still visible")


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


def main():
    node = shutil.which("node")
    require(node, "Install Node.js 22.15 or newer")
    for f in [*SCRIPTS.glob("*.cjs"), ROOT / "demo/nerf/engine.cjs"]:
        run(node, "--check", f)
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
