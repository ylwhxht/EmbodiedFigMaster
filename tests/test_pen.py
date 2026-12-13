"""Exercise editable output with independent assets, scaling and labels."""

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "method-figure" / "scripts"))
from pen import Fig


class DrawingTest(unittest.TestCase):
    def test_layers_are_editable_and_lossless(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "figure.svg"
            art = Fig(title="one & two", mm=89)
            art.t(180, 100, "A < B", name="test")
            art.eq(350, 150, "x_{1} + y^{2}", name="test")
            art.arrow([(10, 30), (100, 60)], name="read")
            art.save(out)
            root = ET.parse(out).getroot()
            self.assertEqual(root.get("width"), "89mm")
            self.assertEqual(root.find(".//*[@id='test']").text, "A < B")
            self.assertIn("1", [x.text for x in root.findall(".//{*}tspan")])
            ids = [e.get("id") for e in root.iter() if e.get("id")]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(len(root.find(".//*[@id='read']")), 2)

    def test_reject_ambiguous_geometry(self):
        f = Fig()
        with self.assertRaises(ValueError):
            f.arrow([(0, 0), (1, 1), (1, 1)])
        with self.assertRaises(ValueError):
            f.bar(0, 0, 100, 10, 1.1)
        with self.assertRaises(ValueError):
            Fig(0, 20)

    def test_example_is_not_a_clip_art_source(self):
        sample = ROOT / "method-figure" / "references" / "plates" / "nerf.png"
        with self.assertRaises(ValueError):
            Fig().img(sample, 0, 0, 100, 100)
