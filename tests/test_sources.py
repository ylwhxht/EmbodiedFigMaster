"""CLI integration tests. Run from the repository root with unittest discover -s tests."""

import base64
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parents[1] / "embodied-figmaster" / "scripts"
PILLOW = importlib.util.find_spec("PIL") is not None


def png(red=100, level=6):
    """Generate a one-pixel PNG without any fixture library or image dependency."""

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes([0, red, 30, 50, 200]), level))
        + chunk(b"IEND", b"")
    )


def image(data, name="art"):
    payload = base64.b64encode(data).decode("ascii")
    return f'<image id="{name}" width="1" height="1" href="data:image/png;base64,{payload}"/>'


def svg(path, body):
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'xmlns:xlink="http://www.w3.org/1999/xlink">' + body + "</svg>",
        encoding="utf-8",
    )
    return path


class SourcesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tools = self.root / "skill" / "scripts"
        self.tools.mkdir(parents=True)
        for name in ("inspect_layers.py", "check_sources.py"):
            shutil.copyfile(SCRIPTS / name, self.tools / name)
        self.new = self.root / "new"
        self.new.mkdir()
        (self.new / "fresh.png").write_bytes(png())
        self.figure = svg(self.root / "figure.svg", image(png()))

    def cli(self, *args, inspect=False, code=0, no_pillow=False):
        name = "inspect_layers.py" if inspect else "check_sources.py"
        cmd = [sys.executable, "-X", "utf8"]
        if no_pillow:
            cmd.append("-S")
        cmd += [self.tools / name, self.figure, *args]
        if not inspect:
            cmd += ["--new-dir", self.new]
        report = self.root / "logs" / "audit.json"
        report.unlink(missing_ok=True)
        cmd += ["--json" if inspect else "--out", report]
        p = subprocess.run(cmd, capture_output=True, encoding="utf-8", timeout=15)
        self.assertNotIn("Traceback", p.stderr)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        if code == 2:
            return p.stderr
        return json.loads(report.read_text(encoding="utf-8"))

    def test_new_only_and_known_only(self):
        self.assertEqual(self.cli()[0]["imageTrace"][0]["matchedBy"], "bytes")
        self.assertIn("unregistered asset", str(self.cli(inspect=True)[0]["warnings"]))
        self.assertIn(
            "unregistered asset", str(self.cli("--known-only", inspect=True, code=1)[0]["failures"])
        )
        assets = self.tools.parent / "assets"
        assets.mkdir()
        (assets / "local.png").write_bytes(png())
        self.assertFalse(self.cli("--known-only", inspect=True)[0]["failures"])
        self.assertIn("local.png", self.cli(code=1)[0]["imageTrace"][0]["excludedMatches"])
        refs = self.tools.parent / "references"
        refs.mkdir()
        (refs / "sample.png").write_bytes(png())
        self.assertIn("reference embedded", str(self.cli(inspect=True, code=1)[0]["failures"]))

    def test_old_directory_svg_and_old_file(self):
        legacy = self.root / "old" / "nested"
        legacy.mkdir(parents=True)
        old = svg(legacy / "legacy.SVG", image(png(), "old"))
        row = self.cli("--exclude", legacy.parent, code=1)[0]["imageTrace"][0]
        self.assertIn("nested/legacy.SVG#old", row["excludedMatches"])
        self.assertEqual(row["matches"], ["fresh.png"])
        self.assertIn(
            "legacy.SVG#old",
            self.cli("--exclude", old, code=1)[0]["imageTrace"][0]["excludedMatches"],
        )

    def test_direct_and_nested_use_instances(self):
        svg(
            self.figure,
            '<defs><symbol id="s"><use href="#art"/></symbol>'
            + image(png(8), "unused")
            + "</defs>"
            + image(png())
            + '<use id="first" xlink:href="#s"/><use id="second" href="#s"/>'
            + image(png(), "copy"),
        )
        r = self.cli()[0]
        self.assertEqual(
            (r["imagePlacements"], r["localImageReferences"], r["uniqueRasterAssets"]), (4, 2, 1)
        )
        self.assertEqual(len(set(r["imageTrace"][0]["placements"])), 4)
        self.assertIn("unused image", str(r["warnings"]))
        self.assertEqual(self.cli(inspect=True)[0]["assets"][0]["uses"], 4)

    def test_shared_definition_only_counts_its_instances(self):
        svg(
            self.figure,
            "<defs>"
            + image(png())
            + "</defs>"
            + '<use href="#art"/><use href="#art"/><use href="#art" opacity="0"/>',
        )
        r = self.cli()[0]
        self.assertEqual(
            (r["imagePlacements"], r["localImageReferences"], r["uniqueRasterAssets"]), (2, 2, 1)
        )
        self.assertEqual(self.cli(inspect=True)[0]["assets"][0]["uses"], 2)

    def test_unplaced_images_and_empty_svg(self):
        for body in (
            "",
            "<defs>" + image(png()) + "</defs>",
            '<g style="display:none">' + image(png()) + "</g>",
        ):
            with self.subTest(body=body):
                svg(self.figure, body)
                self.assertEqual(self.cli(code=1)[0]["imagePlacements"], 0)
                self.assertTrue(self.cli(inspect=True, code=1)[0]["failures"])

    def test_vector_only_has_no_raster_evidence(self):
        svg(self.figure, '<path d="M0 0L1 1"/>')
        self.assertEqual(self.cli(inspect=True)[0]["vectors"], 1)
        self.assertIn("no placed raster", str(self.cli(code=1)[0]["errors"]))

    def test_missing_project_asset_and_second_directory(self):
        svg(self.figure, image(png(42)))
        self.assertIn("no matching project asset", str(self.cli(code=1)[0]["errors"]))
        extra = self.root / "more"
        extra.mkdir()
        (extra / "extra.png").write_bytes(png(42))
        self.assertEqual(self.cli("--new-dir", extra)[0]["imageTrace"][0]["matches"], ["extra.png"])

    def test_malformed_input_does_not_abort_batch(self):
        bad = self.root / "bad.svg"
        bad.write_text("<svg>", encoding="utf-8")
        for body, message in (
            ('<image href="data:image/png;base64,???"/>', "bad image encoding"),
            ('<image href="asset.png"/>', "not an embedded raster"),
            ('<use href="#unknown"/>', "missing local use target"),
            ('<use id="a" href="#a"/>', "cyclic use"),
            ('<g id="same"/><g id="same"/>', "duplicate id"),
            ("<script/>", "non-static content"),
        ):
            with self.subTest(message=message):
                svg(self.figure, image(png()) + body)
                a, b = self.cli(bad, code=1)
                self.assertIn(message, str(a["errors"]))
                self.assertIn("cannot read SVG", str(b["errors"]))

    @unittest.skipUnless(PILLOW, "pixel comparison needs Pillow")
    def test_reencoded_match_and_exclusion(self):
        self.assertNotEqual(png(), png(level=0))
        svg(self.figure, image(png(level=0)))
        self.assertEqual(self.cli()[0]["imageTrace"][0]["matchedBy"], "decoded pixels")
        old = self.root / "old.png"
        old.write_bytes(png())
        self.assertEqual(
            self.cli("--exclude", old, code=1)[0]["imageTrace"][0]["excludedMatches"], ["old.png"]
        )

    @unittest.skipUnless(PILLOW, "decoding needs Pillow")
    def test_invalid_raster_reports(self):
        svg(self.figure, image(b"not pixels"))
        self.assertIn("image decode failed", str(self.cli(code=1)[0]["errors"]))
        self.assertIn("image decode failed", str(self.cli(inspect=True, code=1)[0]["failures"]))
        (self.new / "broken.png").write_bytes(b"not pixels")
        self.assertIn("broken.png", self.cli(code=2))

    def test_byte_only_fallback(self):
        r = self.cli(no_pillow=True)[0]
        self.assertFalse(r["pixelComparison"])
        self.assertIn("Pillow unavailable", str(r["warnings"]))
        self.assertIsNone(r["imageTrace"][0]["decodedSha256"])
        svg(self.figure, image(png(level=0)))
        self.assertIn(
            "no matching project asset", str(self.cli(code=1, no_pillow=True)[0]["errors"])
        )
        svg(self.figure, image(b"not pixels"))
        self.assertIn(
            "unrecognized raster signature", str(self.cli(code=1, no_pillow=True)[0]["errors"])
        )


if __name__ == "__main__":
    unittest.main()
