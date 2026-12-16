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
                prefixes = set()
                for line in checks:
                    digest, name = line.split("  ")
                    path = dest / name
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                    prefix = "" if name.startswith("embodied-figmaster-") else "EmbodiedFigMaster/"
                    if prefix:
                        self.assertRegex(name, r"^EmbodiedFigMaster-[0-9.]+-source\.zip$")
                    prefixes.add(prefix)
                    with zipfile.ZipFile(path) as archive:
                        files = archive.namelist()
                        home = prefix + "embodied-figmaster/"
                        entry = archive.read(home + "SKILL.md").decode("utf-8")
                        for plate in ("landmark.png", "contact.png"):
                            study = "references/" + plate
                            self.assertIn("(" + study + ")", entry)
                            self.assertEqual(archive.read(home + study), (ROOT / "embodied-figmaster" / study).read_bytes())
                        self.assertFalse(any(p.startswith(home + "references/slide") for p in files))
                        self.assertNotIn(home + "references/private-plates.md", files)
                        self.assertEqual(
                            [p for p in files if p.endswith("/SKILL.md")],
                            [prefix + "embodied-figmaster/SKILL.md"],
                        )
                        self.assertIn(prefix + "embodied-figmaster/LICENSE", files)
                        image = "embodied-figmaster/references/both.jpg"
                        self.assertEqual(archive.read(prefix + image), (ROOT / image).read_bytes())
                        self.assertNotIn(prefix + "embodied-figmaster/references/case.png", files)
                        self.assertTrue(all(n.startswith(prefix or "embodied-figmaster/") for n in files))
                        self.assertFalse(
                            any(
                                set(n.split("/"))
                                & {"..", "assets", "build", ".git", "__pycache__", "node_modules"}
                                for n in files
                            )
                        )
                self.assertEqual(prefixes, {"", "EmbodiedFigMaster/"})
            self.assertEqual(
                (work / "first" / "SHA256SUMS.txt").read_bytes(),
                (work / "second" / "SHA256SUMS.txt").read_bytes(),
            )
