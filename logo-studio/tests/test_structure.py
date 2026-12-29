"""Type, layout and one base unit: what the designer said was missing."""
from __future__ import annotations

import pathlib
import unittest

import support
import test_job
from logostudio import Art, circle, rect, ring, stroke, text
from logostudio.stages import main_colour
from logostudio.structure import check_structure, guides, is_stroke, letter_lines, sort_out, thickness
from logostudio.workshop import ScriptError, mark

UNIT = 40
WORD = text("Naseem", support.FONT, 400, 700).at(0, 0)
HIGH = WORD.height


def codes(art: Art, unit: float = UNIT) -> list[str]:
    return [fault.code for fault in check_structure(art, unit)]


def beside(down: float = 0, gap: float = 2 * UNIT, line: float = 50) -> Art:
    """A ring as tall as the word, `gap` before it."""
    symbol = ring(0, 0, HIGH / 2, HIGH / 2 - line).at(-(WORD.width + HIGH) / 2 - gap, down)
    return Art().add(symbol, "#111111").add(WORD, "#111111", lettering=True)


class Measuring(unittest.TestCase):
    def test_thickness_of_an_even_line(self) -> None:
        self.assertAlmostEqual(thickness(stroke([(0, 0), (1000, 0)], 50)), 50, delta=3)
        self.assertAlmostEqual(thickness(ring(0, 0, 100, 80)), 20, delta=0.5)

    def test_a_spot_has_no_line_weight(self) -> None:
        self.assertFalse(is_stroke(circle(0, 0, 50)) or is_stroke(rect(0, 0, 50, 60)))
        self.assertTrue(is_stroke(ring(0, 0, 50, 40)))

    def test_letter_lines_ignore_arabic_dots_and_tails(self) -> None:
        word = text("نسيم", support.FONT, 400, 700)
        top, foot = letter_lines(word)
        self.assertGreater(top, word.bounds[1] + 20)
        self.assertLess(foot, word.bounds[3] - 20)


class Rules(unittest.TestCase):
    def test_a_built_logo_passes(self) -> None:
        self.assertEqual(codes(beside()), [])

    def test_a_heavy_or_thin_symbol(self) -> None:
        self.assertEqual(codes(beside(line=85)), ["weight"])
        self.assertEqual(codes(beside(line=12)), ["weight"])

    def test_a_symbol_that_misses_every_line(self) -> None:
        self.assertEqual(codes(beside(down=HIGH * 0.32)), ["no-shared-line"])

    def test_a_symbol_may_meet_any_line_of_the_words(self) -> None:
        low = WORD.at(0, HIGH + UNIT)
        x = -(WORD.width + HIGH) / 2 - 2 * UNIT
        r, top = HIGH * 0.27, HIGH / 2 + UNIT  # smaller than a line, so only one line can match
        for name, y in (("middle of line two", HIGH + UNIT), ("foot on the top of line two", top - r)):
            with self.subTest(name):
                art = Art().add(ring(0, 0, r, r - 40).at(x, y))
                art.add(WORD, "#111111", lettering=True).add(low, "#111111", lettering=True)
                self.assertNotIn("no-shared-line", codes(art))

    def test_a_middle_on_an_edge_is_not_a_shared_line(self) -> None:
        """Comparing every kind with every kind let the first loose logo pass."""
        art = beside(down=letter_lines(WORD)[1])  # its middle sits on the foot of the letters
        self.assertEqual(codes(art), ["no-shared-line"])

    def test_a_random_gap_says_how_far_to_move(self) -> None:
        fault = check_structure(beside(gap=UNIT * 2.25), UNIT)[0]
        self.assertEqual(fault.code, "gap")
        self.assertIn("2.25 units", fault.text)

    def test_two_lines(self) -> None:
        def pair(dx: float, scale: float = 0.5) -> Art:
            low = WORD.scale(scale, around=(0, 0)).at(0, 0)
            low = low.at(dx - (WORD.width - low.width) / 2, (HIGH + low.height) / 2 + UNIT)
            return Art().add(WORD, "#111111", lettering=True).add(low, "#111111", lettering=True)
        self.assertEqual(codes(pair(0)), [])  # one shared edge is enough
        self.assertEqual(codes(pair(WORD.width / 2)), [])
        self.assertEqual(codes(pair(WORD.width * 0.15)), ["lines-apart"])
        self.assertEqual(codes(pair(0, 0.94)), ["almost-line"])

    def test_lone_symbols_and_emblems_have_no_layout(self) -> None:
        self.assertEqual(codes(Art().add(circle(0, 0, 90))), [])
        width = WORD.width
        badge = ring(0, 0, width * 0.75, width * 0.75 - 60)
        self.assertEqual(codes(Art().add(badge).add(WORD, "#111111", lettering=True)), [])

    def test_a_reason_keeps_a_broken_rule(self) -> None:
        faults = check_structure(beside(line=85), UNIT)
        self.assertEqual(sort_out(faults, {})[1], [])
        fix, kept = sort_out(faults, {"weight": "the heavy ring is the idea"})
        self.assertEqual((fix, kept), ([], ["weight: on purpose: the heavy ring is the idea"]))

    def test_the_guides_are_drawn(self) -> None:
        self.assertIn('stroke="#0a8f5b"', guides(beside(), UNIT))


class Job(test_job.Job):
    def script(self, extra: str) -> pathlib.Path:
        path = self.root / "a.py"
        path.write_text("from logostudio import *\nIDEA = 'one two three four'\ns = Art().add(circle(0, 0, 100))\n"
                        "LOGO = {'primary': s, 'symbol': s, 'small': s}\n" + extra, "utf-8")
        return path

    def test_unit_and_reasons_are_required_to_be_real(self) -> None:
        for extra, reason in (("", "set UNIT"), ("UNIT = 1", "set UNIT"),
                              ("UNIT = 20\nMEANT = {'weight': 'because'}", "4 words"),
                              ("UNIT = 20\nMEANT = {'ugly': 'I like it this way'}", "wrong: ugly")):
            with self.subTest(extra), self.assertRaises(ScriptError) as caught:
                mark(self.script(extra), self.root)
            self.assertIn(reason, str(caught.exception))
        self.assertEqual(mark(self.script("UNIT = 20"), self.root).unit, 20)

    def test_directions_name_type_and_layout(self) -> None:
        self.to_ideas()
        self.passes("back", "directions", "--why", "try another structure")
        self.write("directions.md", test_job.DIRECTIONS.replace("Type: name + symbol", "Type: nice one", 1))
        self.blocked("starts with one of wordmark", "ask")
        self.write("directions.md", test_job.DIRECTIONS.replace("Layout: side by side, because it lives on vans",
                                                                "Layout: stacked"))
        self.blocked("`Layout: ...`", "ask")

    def test_the_user_sees_every_direction_before_choosing(self) -> None:
        self.to_ideas()
        self.passes("back", "directions", "--why", "show me other sketches")
        self.write("directions.py", test_job.SKETCHES + "# changed\n")
        self.blocked("changed since the sketches", "ask")
        self.write("directions.py", test_job.SKETCHES.replace('"Tower": rect', '"Other": rect'))
        self.passes("look", "directions")
        self.blocked("sketch exactly these", "ask")
        self.write("directions.py", test_job.SKETCHES)
        self.passes("look", "directions")
        self.write("directions.md", test_job.DIRECTIONS.replace("word word", "new idea", 1))
        self.blocked("changed since the sketches", "ask")
        arabic = test_job.SKETCHES.replace('"Tower"', '"\u0628\u0631\u062c"')
        self.write("directions.py", arabic)
        self.write("directions.md", test_job.DIRECTIONS.replace("## Tower", "## \u0628\u0631\u062c"))
        self.passes("look", "directions")
        said = self.passes("ask")
        self.assertIn("sheets/directions.png", said.replace("\\", "/"))
        self.assertIn("1. \u0628\u0631\u062c", said)

    def test_a_loose_layout_is_stopped_and_a_reason_is_reported(self) -> None:
        self.to_draw()
        said = self.draw("marks/A.py", 660)
        self.assertIn("weight: on purpose: the solid moon", said)
        loose = test_job.MARK.replace(".at(place, 400)", ".at(place, 250)")
        self.write("marks/A.py", loose.format(x=680, font=support.FONT))
        said = self.passes("look", "A", "--fixed", "moved the words up a lot")
        self.assertIn("FIX   primary: no-shared-line", said)
        self.passes("report")
        self.assertIn("on purpose: the solid moon", (self.root / "logo/report.md").read_text("utf-8"))


class InUse(unittest.TestCase):
    def test_the_main_colour_is_never_empty_or_too_light(self) -> None:
        spot, dark = circle(0, 0, 50), circle(0, 0, 20)
        self.assertEqual(main_colour(Art()), "#181818")
        self.assertEqual(main_colour(Art().add(spot, "#ffffff")), "#181818")
        self.assertEqual(main_colour(Art().add(spot, "#ffe9a8")), "#181818")
        self.assertEqual(main_colour(Art().add(spot, "#ffe9a8").add(dark, "#0f4c4a")), "#0f4c4a")
        self.assertEqual(main_colour(Art().add(spot, "#d96a21")), "#d96a21")


if __name__ == "__main__":
    unittest.main()
