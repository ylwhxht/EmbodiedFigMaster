"""Cross-check the example against its input and the patch identities shown in SVG."""

import base64
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1] / "demo" / "mae"


class MaskedExample(unittest.TestCase):
    def test_positions_and_loss(self):
        data = json.loads((ROOT / "trace.json").read_text(encoding="utf-8"))
        doc = ElementTree.parse(ROOT / "figmaster.svg")
        nodes = {e.get("id"): e for e in doc.iter() if e.get("id")}
        full = list(range(1, 17))
        order, inverse = data["shuffle"], data["inversePermutation"]
        self.assertEqual(sorted(order), full)
        self.assertEqual([order[j - 1] for j in inverse], full)
        visible = order[:4]
        self.assertEqual(visible, [12, 4, 5, 14])
        self.assertEqual(data["masked"], sorted(order[4:]))
        self.assertAlmostEqual(sum(data["lossWeights"]), 1.0)
        self.assertEqual(len(data["lossWeights"]), 16)
        for i in full:
            token = f"z{i}" if i in visible else "m"
            slot = nodes[f"decoder-slot-{i}"]
            self.assertEqual("".join(slot.itertext()).strip(), token)
            self.assertEqual(data["decoderSlots"][i - 1], token)
            self.assertEqual(f"encoded-patch-{i}" in nodes, i in visible)
            self.assertEqual(f"crop-target-{i}" in nodes, i not in visible)
            self.assertAlmostEqual(data["lossWeights"][i - 1], 0 if i in visible else 1 / 12)
        image = nodes["fox-photo"]
        href = image.get("href") or image.get("{http://www.w3.org/1999/xlink}href")
        self.assertEqual(base64.b64decode(href.split(",", 1)[1]), (ROOT / "input.png").read_bytes())
