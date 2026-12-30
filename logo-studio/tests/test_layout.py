"""Code puts the name beside or under the symbol, so designers can keep drawing."""
from __future__ import annotations

import unittest

import support
from logostudio import Art, above, beside, circle, rect, ring, text
from logostudio.measure import check_art
from logostudio.structure import check_structure

UNIT = 40
SYMBOLS = {"ring": ring(0, 0, 300, 230), "tall": rect(0, 0, 200, 700) - rect(60, 60, 80, 500),
           "wide": rect(0, 0, 900, 300) | circle(200, 0, 150), "moon": circle(0, 0, 300) - circle(120, -60, 240)}


class Layout(unittest.TestCase):
    def test_every_layout_is_clean_for_every_shape_and_script(self) -> None:
        for word in ("Naseem", "نسيم"):
            name = text(word, support.FONT, 300, 700)
            for kind, shape in SYMBOLS.items():
                for place in (beside, above):
                    with self.subTest(f"{place.__name__} {kind} {word}"):
                        art = place(Art().add(shape, "#0f4c4a"), name, "#181818", UNIT)
                        faults = [f.code for f in check_structure(art, UNIT) if f.code != "weight"]
                        faults += [f.code for f in check_art(art).findings if f.level != "note"]
                        self.assertEqual(faults, [])
                        self.assertEqual(art.colours, ["#0f4c4a", "#181818"])

    def test_the_gap_and_the_size_can_be_chosen(self) -> None:
        name = text("Naseem", support.FONT, 300, 700)
        near, far = (beside(Art().add(SYMBOLS["ring"]), name, "#111111", UNIT, gap=gap) for gap in (2, 4))
        self.assertAlmostEqual(far.bounds[2] - near.bounds[2], 2 * UNIT, delta=0.5)
        with self.assertRaises(ValueError):
            beside(Art().add(SYMBOLS["ring"]), name, "#111111", UNIT, gap=1.3)


if __name__ == "__main__":
    unittest.main()
