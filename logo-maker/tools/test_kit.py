"""Tests for kit generator. Run: python3 -m unittest test_kit -v"""

import json
import pathlib
import tempfile
import unittest

from kit import (
    design_tokens,
    file_inventory,
    generate_kit,
    guidelines_skeleton,
    missing_files,
    provenance_ledger_template,
)

MANIFEST = [
    {
        "variant": "master",
        "keeps": ["symbol", "wordmark"],
        "formats": ["svg", "pdf"],
        "colourways": ["colour", "reversed"],
        "file_stem": "horus-master",
    },
    {
        "variant": "micro",
        "keeps": ["symbol-core"],
        "formats": ["svg"],
        "colourways": ["one-colour"],
        "file_stem": "horus-micro",
    },
]
PALETTE = {"primary": "#b45309", "ink": "#111827"}
TYPE = {"display": {"family": "Example Sans", "weight": 700}}


class KitTests(unittest.TestCase):
    def test_inventory_cross_product(self):
        rows = file_inventory(MANIFEST)
        self.assertEqual(len(rows), 5)
        self.assertIn("horus-master-reversed.pdf", [r["file"] for r in rows])

    def test_tokens_dtcg_shape(self):
        tokens = design_tokens(PALETTE, TYPE)
        primary = tokens["color"]["primary"]
        self.assertEqual(primary["$type"], "color")
        self.assertEqual(primary["$value"], {
            "colorSpace": "srgb", "components": [0.7059, 0.3255, 0.0353],
            "hex": "#b45309"})
        display = tokens["font"]["display"]
        self.assertEqual(display["family"]["$type"], "fontFamily")
        self.assertEqual(display["weight"]["$value"], 700)

    def test_missing_files_named(self):
        rows = file_inventory(MANIFEST)
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / rows[0]["file"]).write_text("<svg/>")
            missing = missing_files(rows, tmp)
        self.assertEqual(missing, [r["file"] for r in rows[1:]])

    def test_bad_hex_rejected(self):
        with self.assertRaises(ValueError):
            design_tokens({"primary": "amber"}, TYPE)

    def test_empty_palette_rejected(self):
        with self.assertRaises(ValueError):
            design_tokens({}, TYPE)

    def test_guidelines_sections(self):
        text = guidelines_skeleton("Horus Constructors", MANIFEST, PALETTE, TYPE)
        for section in (
            "Clear space",
            "Minimum size",
            "Misuse",
            "Accessibility",
            "proof required",
        ):
            self.assertIn(section, text)

    def test_ledger_never_clear(self):
        text = provenance_ledger_template("Horus Constructors")
        self.assertIn("Never original/unique/clear", text)
        self.assertIn("element exclusivity", text)

    def test_generate_kit_bundle(self):
        kit = generate_kit("Horus Constructors", MANIFEST, PALETTE, TYPE)
        self.assertEqual(
            json.loads(kit["tokens.json"])["color"]["ink"]["$value"]["hex"], "#111827"
        )
        self.assertTrue(kit["inventory"])


if __name__ == "__main__":
    unittest.main()
