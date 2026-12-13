"""Exercise a clean demo, its renderer and the editor from the repository root."""

from pathlib import Path
import json
import shutil
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build"
SCRIPTS = ROOT / "method-figure" / "scripts"


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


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
    for svg in [data / "final.svg", ROOT / "demo/decoder-mask/decoder-mask.svg"]:
        run(node, SCRIPTS / "svg-check.cjs", svg, OUT / "check", "178", "7", "1800")
        png = OUT / "check" / (svg.stem + ".png")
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
