"""Run with python -m unittest discover -s tests -p test_install.py."""

import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile


ROOT = Path(__file__).resolve().parents[1]
NAME = "method-figure"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.repo = self.base / "release"
        self.tool = self.repo / "tools" / "install.py"
        self.tool.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "tools" / "install.py", self.tool)
        self.source = self.repo / NAME
        shutil.copytree(ROOT / NAME, self.source, symlinks=True)
        self.dest = self.base / "skills folder"
        self.target = self.dest / NAME

    def cli(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", self.tool, *args],
            cwd=self.base,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0 if ok else 2, result.stdout + result.stderr)
        return result.stdout if ok else result.stderr

    def test_preview_never_writes(self):
        self.cli("--apply", ok=False)
        self.cli("--dest", self.dest, "--ap", ok=False)
        for flags in ([], ["--upgrade"]):
            self.assertIn("Preview", self.cli("--dest", self.dest, *flags))
        self.assertFalse(self.dest.exists())
        self.assertEqual(list(self.base.iterdir()), [self.repo])

    def test_embodied_is_an_independent_install(self):
        name = "embodied-figmaster"
        shutil.copytree(ROOT / name, self.repo / name)
        args = ("--dest", self.dest, "--skill", name)
        self.cli(*args)
        self.assertFalse(self.dest.exists())
        self.cli(*args, "--apply")
        self.assertFalse(self.target.exists())
        self.cli("--dest", self.dest, "--apply")
        self.assertIn("up to date", self.cli(*args, "--apply"))
        for rel in ("SKILL.md", "references/both.jpg", "scripts/svg-check.cjs"):
            self.assertEqual((self.dest / name / rel).read_bytes(), (ROOT / name / rel).read_bytes())
        self.assertEqual((self.target / "SKILL.md").read_bytes(), (self.source / "SKILL.md").read_bytes())
        self.cli("--dest", self.dest, "--skill", "../other", "--apply", ok=False)

    def test_complete_install_ignores_cache_and_repeat_is_a_noop(self):
        cache = self.source / "scripts" / "__pycache__"
        cache.mkdir(exist_ok=True)
        (cache / "ignored.pyc").write_bytes(b"bytecode")
        (self.source / "ignored.pyc").touch()
        (self.source / "empty").mkdir()
        self.cli("--dest", self.dest, "--apply")
        self.assertFalse((self.target / "scripts" / "__pycache__").exists())
        self.assertFalse((self.target / "ignored.pyc").exists())
        self.assertTrue((self.target / "empty").is_dir())
        for rel in ("SKILL.md", "agents/openai.yaml", "scripts/pen.py", "references/atelier.md"):
            self.assertEqual((self.target / rel).read_bytes(), (self.source / rel).read_bytes())
        marker = self.target / "__pycache__"
        marker.mkdir()
        stamp = self.target.stat().st_mtime_ns
        self.assertIn("up to date", self.cli("--dest", self.dest, "--apply", "--upgrade"))
        self.assertEqual(stamp, self.target.stat().st_mtime_ns)
        self.assertTrue(marker.exists())
        self.assertEqual(list(self.dest.iterdir()), [self.target])

    def test_upgrade_requires_both_flags_and_backup_restores_local_changes(self):
        self.cli("--dest", self.dest, "--apply")
        (self.target / "SKILL.md").write_bytes(b"customized")
        extra = self.target / "local.bin"
        extra.write_bytes(b"\x00\xff")
        self.assertIn("--upgrade", self.cli("--dest", self.dest, "--apply", ok=False))
        self.cli("--dest", self.dest, "--upgrade")
        self.assertEqual(list(self.dest.iterdir()), [self.target])
        self.assertEqual(extra.read_bytes(), b"\x00\xff")
        result = self.cli("--dest", self.dest, "--apply", "--upgrade")
        (backup,) = self.dest.glob("method-figure-backup-*.zip")
        self.assertIn(backup.name, result)
        self.assertFalse(extra.exists())
        self.assertEqual(
            (self.target / "SKILL.md").read_bytes(), (self.source / "SKILL.md").read_bytes()
        )
        restored = self.base / "restored"
        with zipfile.ZipFile(backup) as archive:
            archive.extractall(restored)
        self.assertEqual((restored / NAME / "SKILL.md").read_bytes(), b"customized")
        self.assertEqual((restored / NAME / "local.bin").read_bytes(), b"\x00\xff")

    def test_bad_destinations_and_unrelated_files_are_refused(self):
        self.cli("--dest", self.dest.anchor, ok=False)
        for dest in (
            "",
            self.repo,
            self.source,
            self.source / "inner",
            self.target,
            self.dest / ".." / "escape",
        ):
            with self.subTest(dest=dest):
                self.cli("--dest", dest, "--apply", "--upgrade", ok=False)
        self.assertFalse(self.dest.exists())
        self.dest.mkdir()
        self.target.write_text("unrelated", encoding="utf-8")
        self.cli("--dest", self.dest, "--apply", "--upgrade", ok=False)
        self.assertEqual(self.target.read_text(encoding="utf-8"), "unrelated")
        self.target.unlink()
        self.target.mkdir()
        self.cli("--dest", self.dest, "--apply", "--upgrade", ok=False)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_cannot_nest_in_another_skill(self):
        other = self.base / "other"
        other.mkdir()
        (other / "SKILL.md").touch()
        self.cli("--dest", other / "nested" / "skills", "--apply", ok=False)
        self.assertFalse((other / "nested").exists())

    def test_links_in_parent_source_or_target_are_refused(self):
        self.cli("--dest", self.dest, "--apply")
        real = self.base / "real"
        real.mkdir()
        for link in (self.base / "alias", self.source / "alias", self.target / "alias"):
            with self.subTest(link=link):
                if os.name == "nt":
                    # Directory junctions work without Windows developer mode.
                    subprocess.run(
                        ["cmd.exe", "/d", "/c", "mklink", "/J", "alias", "real"],
                        cwd=self.base,
                        check=True,
                        capture_output=True,
                    )
                    if link.parent != self.base:
                        (self.base / "alias").rename(link)
                else:
                    link.symlink_to(real, target_is_directory=True)
                dest = link / "sub" if link.parent == self.base else self.dest
                self.assertIn("Link", self.cli("--dest", dest, "--apply", "--upgrade", ok=False))
                if os.name == "nt":
                    link.rmdir()
                else:
                    link.unlink()
        self.assertEqual(list(real.iterdir()), [])

    def test_failed_swap_rolls_back(self):
        self.cli("--dest", self.dest, "--apply")
        custom = self.target / "local"
        custom.write_bytes(b"keep")
        install = runpy.run_path(str(self.tool))["install"]
        rename = Path.rename

        def fail_swap(path, target):
            if path.name == "new" and target == self.target:
                raise OSError("simulated failure")
            return rename(path, target)

        with patch.object(Path, "rename", fail_swap), self.assertRaisesRegex(OSError, "simulated"):
            install(str(self.dest), apply=True, upgrade=True)
        self.assertEqual(custom.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
