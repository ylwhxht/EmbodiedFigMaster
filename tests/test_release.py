"""Test the public archive layout, its digests and reproducibility."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    def test_portable_archives(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            for run in ["first", "second"]:
                dest = work / run
                subprocess.run(
                    [sys.executable, ROOT / "tools/release.py", "--out", dest], check=True
                )
                checks = (dest / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
                self.assertEqual(len(checks), 2)
                for line in checks:
                    digest, name = line.split("  ")
                    path = dest / name
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                    prefix = "" if name.startswith("method-figure-") else "Method-Figure-Skill/"
                    with zipfile.ZipFile(path) as archive:
                        files = archive.namelist()
                        self.assertEqual(
                            [p for p in files if p.endswith("/SKILL.md")],
                            [prefix + "method-figure/SKILL.md"],
                        )
                        self.assertIn(prefix + "method-figure/LICENSE", files)
                        self.assertTrue(
                            all(n.startswith(prefix or "method-figure/") for n in files)
                        )
                        self.assertFalse(
                            any(
                                set(n.split("/"))
                                & {"..", "assets", "build", ".git", "__pycache__", "node_modules"}
                                for n in files
                            )
                        )
            self.assertEqual(
                (work / "first" / "SHA256SUMS.txt").read_bytes(),
                (work / "second" / "SHA256SUMS.txt").read_bytes(),
            )
