import unittest

from checkers import (
    RENDER_SIZES,
    audit_svg,
    contrast_ratio,
    greyscale,
    meets_contrast,
    parse_hex,
    simulate_cvd,
)


class TestContrast(unittest.TestCase):
    def test_black_white_is_21(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#ffffff"), 21.0, places=6)

    def test_same_colour_is_1(self):
        self.assertAlmostEqual(contrast_ratio("#336699", "#336699"), 1.0, places=9)

    def test_no_rounding(self):
        # #767676 on white is ~4.54 (passes AA); #777777 ~4.48 (fails).
        self.assertTrue(meets_contrast("#767676", "#ffffff", 4.5))
        self.assertFalse(meets_contrast("#777777", "#ffffff", 4.5))

    def test_short_hex_and_invalid(self):
        self.assertEqual(parse_hex("#abc"), (170, 187, 204))
        with self.assertRaises(ValueError):
            parse_hex("#xyz")


class TestCvd(unittest.TestCase):
    def test_output_valid_hex(self):
        for kind in ("protanopia", "deuteranopia", "tritanopia"):
            parse_hex(simulate_cvd("#cc3322", kind))

    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            simulate_cvd("#cc3322", "nope")

    def test_greyscale(self):
        self.assertEqual(greyscale("#ffffff"), "#ffffff")
        self.assertEqual(greyscale("#000000"), "#000000")


class TestSvgAudit(unittest.TestCase):
    def test_clean_svg(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M0 0H100V100H0Z" fill="#112233"/></svg>'
        result = audit_svg(svg)
        self.assertEqual(result["view_box"], "0 0 100 100")
        self.assertFalse(result["has_raster_image"])
        self.assertEqual(result["warnings"], [])

    def test_raster_and_missing_viewbox_warn(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><image href="x.png"/></svg>'
        result = audit_svg(svg)
        self.assertTrue(result["has_raster_image"])
        self.assertEqual(len(result["warnings"]), 2)

    def test_render_sizes_include_micro(self):
        self.assertIn(16, RENDER_SIZES)
        self.assertIn(32, RENDER_SIZES)


if __name__ == "__main__":
    unittest.main()
