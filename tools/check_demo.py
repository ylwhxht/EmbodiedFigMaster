"""Exercise a clean demo, its renderer and the editor from the repository root."""

from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build"
SCRIPTS = ROOT / "embodied-figmaster" / "scripts"


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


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
        '<text x="10" y="210">Recheck the grip before lifting</text>'
        '<text id="count" x="375" y="210">Single target</text></svg>',
        encoding="utf-8",
    )
    before = probe.read_bytes()
    run(node, SCRIPTS / "svg-check.cjs", probe, OUT / "check", "178", "7", "900")
    qa = json.loads((OUT / "check/embodied-labels.qa.json").read_text(encoding="utf-8"))
    require({x["id"] for x in qa["reviewWording"]} == {"summary", "list", "count"}, "Review label flags")
    require("repeated-count-headings" in qa["design"]["review"], "Repeated counts need a second read")
    require(probe.read_bytes() == before and qa["numberOfTexts"] == 7, "Labels were modified")
    without = OUT / "literal-count.svg"
    without.write_text(probe.read_text(encoding="utf-8").replace("Single target", "Chosen target"), encoding="utf-8")
    run(node, SCRIPTS / "svg-check.cjs", without, OUT / "check", "178", "7", "900")
    clean = json.loads((OUT / "check/literal-count.qa.json").read_text(encoding="utf-8"))
    require("repeated-count-headings" not in clean["design"]["review"], "Do not count literal prompts")


def check_mechanism(node):
    """Check what survives masking and what makes a return line actionable."""
    src = OUT / "mechanism.svg"
    dest = OUT / "check"

    def check(svg, issue=None):
        before = svg.encode("utf-8")
        src.write_bytes(before)
        result = subprocess.run([node, SCRIPTS / "svg-check.cjs", src, dest,
                                 "178", "7", "800", "--embodied"],
                                capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        require(result.returncode == int(issue is not None), result.stdout + result.stderr)
        require(src.read_bytes() == before, "Proof modified the authoring file")
        qa = json.loads(result.stdout)
        require(qa["design"]["issues"] == ([issue] if issue else []), qa["design"])
        return qa

    scene = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400">'
        '<rect width="800" height="400" fill="white"/>'
        '<g data-role="context"><rect x="10" y="10" width="120" height="50"/></g>'
        '<text x="5" y="340" font-size="32">Closed-loop execution</text>'
        '<g data-role="receiver" transform="translate(60,100)"><circle r="30"/></g>'
        '<g id="move" data-role="mechanism">'
        '<g data-role="evidence"><circle cx="520" cy="150" r="50"/></g>'
        '<path d="M430 200L480 170" stroke="black" stroke-width="3"/></g>'
        '<g id="return" data-role="feedback" transform="translate(10,10)">'
        '<path d="M620 180V250H50V125" fill="none" stroke="green" stroke-width="3"/>'
        '<path d="M50 125L44 140H56Z" fill="green"/></g></svg>'
    )
    result = check(scene)
    with Image.open(dest / result["mechanismPreview"]) as proof:
        gray = proof.convert("L")
        require(gray.getpixel((520, 150)) < 10, "Missing core evidence")
        require(gray.getpixel((50, 30)) > 245, "Peripheral context still visible")
        require(gray.crop((0, 300, 800, 390)).getextrema()[0] > 245, "Text still visible")
    check(scene.replace('role="evidence"', 'role="context"'), "missing-evidence:move")
    check(scene.replace('d="M430 200L480 170"', 'opacity="0" d="M430 200L480 170"'),
          "missing-operation:move")
    check(scene.replace("H50V125", "H260V125"), "check-feedback-end:return")
    check(scene.replace('data-role="feedback"', ''), "loop-without-return")
    check(scene.replace('data-role="mechanism"', ''), "missing-mechanism")
    extra = ''.join(f'<text x="220" y="{i*25+32}" fill="blue" font-weight="700">{i}</text>'
                    for i in range(10))
    warnings = check(scene.replace('</svg>', extra + '</svg>'))["design"]["review"]
    require(set(warnings) == {"bold-dominates", "color-dominates"}, warnings)


def check_clearance(node):
    """Compare the projected load with both openings and check the selected route."""
    svg = OUT / "clearance.svg"
    run(sys.executable, SCRIPTS / "illustrated.py", svg)
    root = ET.parse(svg).getroot()
    feasible = []
    for route in ("A", "B"):
        scene = root.find(f".//*[@id='{route}']")
        rack_l, rack_r = scene.findall("./{*}rect[@fill='#d4e1ed']")
        gap = float(rack_r.get("x")) - float(rack_l.get("x")) - float(rack_l.get("width"))
        cart = scene.find(f"./{{*}}g[@id='load-{route}']/{{*}}g")
        scale = float(re.search(r"scale\(([0-9.]+)\)", cart.get("transform"))[1])
        load = float(cart.find("./{*}rect[@fill='url(#kraft)']").get("width")) * scale
        shaded = scene.findall("./{*}rect[@fill='url(#hatch)']")
        if load < gap:
            feasible.append(route)
            require(not shaded, "Blocked area drawn in an open passage")
        else:
            covered = sum(float(r.get("width")) for r in shaded)
            require(len(shaded) == 2 and abs(covered - (load - gap)) < 0.01,
                    "Collision marks do not match the overhang")
    chosen = root.find(".//*[@id='chosen-route']/{*}text").text
    require(feasible == [chosen] == ["B"], "Route choice does not fit the load")
    before = svg.read_bytes()
    run(node, SCRIPTS / "svg-check.cjs", svg, OUT / "check", "178", "7", "1800", "--paper", "--embodied")
    qa = json.loads((OUT / "check/clearance.qa.json").read_text(encoding="utf-8"))
    require(len(qa["design"]["regions"]) == 2 and not qa["design"]["review"],
            "Inspect the example's visual hierarchy and clearance evidence")
    require(before == svg.read_bytes(), "Preview changed the SVG")
    for key in ("reviewWording", "offCanvasText", "duplicateIds", "missingIds", "smallText"):
        require(not qa[key], f"Review clearance demo {key}: {qa[key]}")
    require(qa["pdfPageMm"][0] == 178, "Wrong print width")
    require((OUT / "check/clearance.pdf").read_bytes().startswith(b"%PDF-"), "Missing PDF")
    with Image.open(OUT / "check/clearance.png") as im:
        require(abs(im.width * 25.4 / im.info["dpi"][0] - 178) < 0.05, "Unexpected print width")


def main():
    node = shutil.which("node")
    require(node, "Install Node.js 22.15 or newer")
    OUT.mkdir(parents=True, exist_ok=True)
    for script in SCRIPTS.glob("*.cjs"):
        run(node, "--check", script)
    check_embodied_labels(node)
    check_mechanism(node)
    check_clearance(node)
    check_flow_preview(node)
    check_type_roles(node)
    run(node, "tests/browser.cjs")


if __name__ == "__main__":
    main()
