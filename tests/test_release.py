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
                skills = ["embodied-figmaster", "method-figure"]
                self.assertEqual(len(checks), len(skills) + 1)
                packaged = set()
                for line in checks:
                    digest, name = line.split("  ")
                    path = dest / name
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                    single = next((s for s in skills if name.startswith(s + "-")), None)
                    prefix = "" if single else "FigMaster-Skill/"
                    expected = [single] if single else skills
                    packaged.add(single)
                    with zipfile.ZipFile(path) as archive:
                        files = archive.namelist()
                        self.assertEqual(
                            [p for p in files if p.endswith("/SKILL.md")],
                            [prefix + s + "/SKILL.md" for s in expected],
                        )
                        for skill in expected:
                            self.assertIn(prefix + skill + "/LICENSE", files)
                        if "embodied-figmaster" in expected:
                            image = "embodied-figmaster/references/both.jpg"
                            self.assertEqual(archive.read(prefix + image), (ROOT / image).read_bytes())
                            self.assertNotIn(prefix + "embodied-figmaster/references/case.png", files)
                        self.assertTrue(all(n.startswith(prefix or single + "/") for n in files))
                        self.assertFalse(
                            any(
                                set(n.split("/"))
                                & {"..", "assets", "build", ".git", "__pycache__", "node_modules"}
                                for n in files
                            )
                        )
                self.assertEqual(packaged, {*skills, None})
            self.assertEqual(
                (work / "first" / "SHA256SUMS.txt").read_bytes(),
                (work / "second" / "SHA256SUMS.txt").read_bytes(),
            )
