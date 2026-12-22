"""Tests for construction tools. Run: python3 -m unittest test_tools"""

import unittest

from svg_builder import Grid, Mark, colourway
from variants import manifest_gaps, variant_manifest
from wordmark import SignatureEdit, WordmarkSpec


class TestSvgBuilder(unittest.TestCase):
    def test_grid_view_box(self):
        self.assertEqual(
            Grid(unit=8, width_units=16, height_units=16).view_box, "0 0 128 128"
        )

    def test_rect_scales_by_unit(self):
        svg = Mark(Grid(unit=8)).rect(1, 2, 3, 4).render()
        self.assertIn('x="8"', svg)
        self.assertIn('width="24"', svg)
        self.assertIn('fill="#000000"', svg)  # one-colour default

    def test_reversed_colourway(self):
        svg = Mark(Grid()).circle(8, 8, 4).render("reversed")
        self.assertIn('fill="#ffffff"', svg)
        self.assertIn('fill="#000000"', svg)  # ground

    def test_custom_colourway_roles(self):
        mark = Mark(Grid()).rect(0, 0, 4, 4, role="primary")
        mark.rect(4, 0, 4, 4, role="accent")
        svg = mark.render(colourway_map=colourway("#111111", accent="#ff0000"))
        self.assertIn("#111111", svg)
        self.assertIn("#ff0000", svg)

    def test_polygon_and_path(self):
        mark = Mark(Grid()).polygon([(0, 0), (4, 0), (2, 4)])
        mark.path([("M", [1, 1]), ("L", [5, 1]), ("Z", [])])
        svg = mark.render()
        self.assertIn("<polygon", svg)
        self.assertIn('d="M8 8 L40 8 Z"', svg)

    def test_validate_warnings(self):
        self.assertTrue(Mark(Grid()).validate())  # empty
        thin = Mark(Grid(), stroke_units=0.25, min_gap_units=0.5).line(0, 0, 4, 4)
        self.assertTrue(any("stroke" in w for w in thin.validate()))
        self.assertEqual(Mark(Grid()).rect(0, 0, 4, 4).validate(), [])

    def test_title_for_accessibility(self):
        svg = Mark(Grid()).rect(0, 0, 4, 4).render(title="Horus mark")
        self.assertIn("<title>Horus mark</title>", svg)
        self.assertIn('role="img"', svg)


class TestWordmark(unittest.TestCase):
    def test_valid_spec(self):
        spec = WordmarkSpec(
            "HORUS", "Example Sans", tracking_em=0.02, kerning_em={"HO": -0.01}
        )
        self.assertEqual(spec.validate(), [])

    def test_arabic_tracking_rejected(self):
        spec = WordmarkSpec("حورس", "Example Arabic", script="arabic", tracking_em=0.05)
        self.assertTrue(any("joining" in p for p in spec.validate()))

    def test_kerning_pair_must_occur(self):
        spec = WordmarkSpec("HORUS", "Example Sans", kerning_em={"AV": -0.02})
        self.assertTrue(any("AV" in p for p in spec.validate()))

    def test_positions_use_widths_tracking_kerning(self):
        spec = WordmarkSpec(
            "AV", "Example Sans", tracking_em=0.1, kerning_em={"AV": -0.05}
        )
        xs = spec.positions({"A": 0.7, "V": 0.72})
        self.assertEqual(xs, [0.0, 0.75])
        self.assertEqual(spec.total_width_em({"A": 0.7, "V": 0.72}), 1.47)

    def test_missing_width_raises(self):
        spec = WordmarkSpec("AV", "Example Sans")
        with self.assertRaises(ValueError):
            spec.positions({"A": 0.7})

    def test_signature_edit_validation(self):
        bad = SignatureEdit(9, "", "guess")
        spec = WordmarkSpec("HORUS", "Example Sans", signature_edits=[bad])
        self.assertEqual(len(spec.validate()), 3)


class TestVariants(unittest.TestCase):
    def test_manifest_family(self):
        names = [e["variant"] for e in variant_manifest("horus")]
        for expected in (
            "master",
            "primary-horizontal",
            "stacked",
            "symbol",
            "micro",
            "favicon",
            "app-icon",
            "social-avatar",
        ):
            self.assertIn(expected, names)

    def test_app_icon_is_layered_not_square(self):
        app = next(e for e in variant_manifest("horus") if e["variant"] == "app-icon")
        self.assertIn("apple-layered-1024", app["formats"])
        self.assertIn("android-monochrome", app["formats"])

    def test_no_symbol_no_symbol_variants(self):
        names = [e["variant"] for e in variant_manifest("wordy", has_symbol=False)]
        self.assertNotIn("symbol", names)
        self.assertIn("wordmark-only", names)

    def test_manifest_gaps(self):
        entries = variant_manifest("horus")
        delivered = [e["file_stem"] for e in entries[:-1]]
        self.assertEqual(manifest_gaps(entries, delivered), [entries[-1]["file_stem"]])

    def test_invalid_slug(self):
        with self.assertRaises(ValueError):
            variant_manifest("bad slug!")


if __name__ == "__main__":
    unittest.main()
