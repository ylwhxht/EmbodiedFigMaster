"""Exercise editable output with independent assets, scaling and labels."""

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "embodied-figmaster" / "scripts"))
from pen import EDGE, K, Fig, width


class DrawingTest(unittest.TestCase):
    def test_review_layers_are_explicit(self):
        art = Fig()
        roles = ("score", "table", "calculation", "context", "formula",
                 "mechanism", "evidence", "feedback", "receiver")
        for index, role in enumerate(roles):
            with art.group(role, role=role):
                art.t(100, 50 + index * 50, "Illustration")
        with self.assertRaises(ValueError):
            with art.group("invalid", formula=True, role="context"):
                pass
        with self.assertRaises(ValueError):
            with art.group("invalid", role="arbitrary"):
                pass
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "layers.svg"
            art.save(out)
            tree = ET.parse(out)
            self.assertEqual([node.get("data-role") for node in tree.findall(".//{*}g")], list(roles))

    def test_typeface_is_scoped_to_the_figure(self):
        with tempfile.TemporaryDirectory() as folder:
            art = [Fig(font=face) for face in ("Arial", "Times New Roman", "Comic Sans MS")]
            for f in art:
                f.t(100, 40, "Read this")
                f.tab(300, 100, "Candidate")
                f.badge(90, 90, "A")
                f.t(300, 190, "Find the red car", role="prompt")
                f.eq(500, 200, "p_{1}")
                f.card(90, 220, 220, 130)
                output = Path(folder) / "figure.svg"
                f.save(output)
                root = ET.parse(output)
                labels = root.findall(".//{*}text")
                self.assertEqual([t.get("font-family").split(",")[0] for t in labels[:3]], [f.font]*3)
                self.assertEqual(labels[1].get("fill"), K)
                tab = root.find(".//*[@id='tab']/{*}rect")
                self.assertAlmostEqual(float(tab.get("width")), width("Candidate", 30, True, font=f.font) + 38)
                self.assertEqual(tab.get("stroke"), EDGE)
                self.assertEqual(labels[3].get("data-role"), "prompt")
                self.assertIn("monospace", labels[3].get("font-family"))
                self.assertEqual(labels[4].get("data-role"), "math")
                card = root.find(".//*[@id='callout']")
                self.assertEqual(len(card), 1)
                self.assertEqual(card[0].get("stroke"), EDGE)

    def test_optional_math_keeps_context_and_identifiers_visible(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "labels.svg"
            f = Fig()
            with f.group("action"):
                f.t(240, 80, "Select the closest point", name="verb")
                f.eq(240, 130, "p_{1}", name="point")
                with f.group("distance", formula=True):
                    f.eq(240, 180, "d = ‖p_{1} − q‖", name="expression")
                f.arrow([(150, 240), (330, 240)], name="next")
            f.save(out)
            tree = ET.parse(out)
            hidden = tree.findall(".//*[@data-role='formula']")
            self.assertEqual([e.get("id") for e in hidden], ["distance"])
            self.assertEqual([e.get("id") for e in hidden[0]], ["expression"])
            self.assertEqual([e.get("id") for e in tree.find(".//*[@id='action']")],
                             ["verb", "point", "distance", "next"])

    def test_layers_are_editable_and_lossless(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "figure.svg"
            art = Fig(title="Goal & action", mm=89)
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
        sample = ROOT / "embodied-figmaster" / "references" / "chair.png"
        with self.assertRaises(ValueError):
            Fig().img(sample, 0, 0, 100, 100)
