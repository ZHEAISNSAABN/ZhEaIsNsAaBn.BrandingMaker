import checkers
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

    def test_machado_keeps_greys_and_darkens_red(self):
        for kind in ("protanopia", "deuteranopia", "tritanopia"):
            self.assertEqual(simulate_cvd("#808080", kind), "#808080")
        red = contrast_ratio(simulate_cvd("#c62828", "protanopia"),
                             simulate_cvd("#111111", "protanopia"))
        self.assertLess(red, 3.0)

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


class TestV06(unittest.TestCase):
    def test_traced(self):
        svg = "<svg viewBox='0 0 10 10'>" + "<path d='M0 0L1 1'/>" * 150 + "</svg>"
        self.assertEqual(checkers.classify_svg_origin(svg)["origin"], "traced-suspect")

    def test_outlined_lettering_alone_not_traced(self):
        svg = ("<svg viewBox='0 0 10 10'>"
               "<g class='wordmark-lettering'>"
               + "<path d='M0 0L1 1L2 2Z'/>" * 150
               + "</g></svg>")
        result = checkers.classify_svg_origin(svg)
        self.assertEqual(result["origin"], "native-suspect")
        self.assertEqual(result["lettering_paths"], 150)
        self.assertEqual(result["traced_paths"], 0)

    def test_unsafe(self):
        self.assertEqual(checkers.classify_svg_origin("<svg><script>x</script></svg>")["severity"], "kill")

    def test_canary_attrition(self):
        self.assertEqual(checkers.canary_scan("hi CAN1", ["CAN1"]), ["CAN1"])
        self.assertTrue(checkers.diversity_attrition([("G4", 6, 1)])[0]["recollapse"])

    def test_loo_shrink(self):
        self.assertTrue(checkers.leave_one_out_stability({"a": 9, "b": 5})["stable"])
        self.assertLess(checkers.winner_curse_shrink({"a": 10, "b": 0})["a"], 10)

    def test_provenance_homework(self):
        self.assertFalse(checkers.validate_provenance([{"source_type": "ai"}])["ok"])
        self.assertTrue(checkers.homework_order_ok(1, 2))

    def test_arabic_matrix_profile(self):
        self.assertFalse(checkers.arabic_checks("test", 2)["letter_spacing_ok"])
        self.assertTrue(checkers.colour_pair_matrix(["#000000", "#ffffff"])[0]["ok"])
        svg = "<svg viewBox='0 0 10 10'><path d='M0 0L1 1'/></svg>"
        self.assertTrue(checkers.check_profile(svg, "#000000", "#ffffff", "screen")["contrast_ok"])
