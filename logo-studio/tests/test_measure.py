"""The checker judges the file itself."""
from __future__ import annotations

import runpy
import unittest

import support
from logostudio import Art, circle, rect, ring, stroke, text
from logostudio.measure import check, check_art, smallest_height, twins
from logostudio.sheets import contact, look

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'


def codes(svg: str, small: bool = False) -> list[str]:
    return [f.code for f in check(svg, small).findings if f.level != "note"]


class FileTests(unittest.TestCase):
    def test_good_mark_has_no_faults(self) -> None:
        moon = Art().add(circle(500, 500, 400) - circle(660, 420, 330)).svg(0.1)
        self.assertEqual(codes(moon, small=True), [])

    def test_empty_logos_are_stopped(self) -> None:
        """The old path's own full-run test accepts the first one."""
        for svg in ("<svg id='candidates/A.svg'/>", HEAD + "</svg>",
                    HEAD + '<circle cx="50" cy="50" r="0.5"/></svg>',
                    HEAD + '<rect width="100" height="100" fill="#fff"/></svg>'):
            with self.subTest(svg):
                self.assertTrue(set(codes(svg)) & {"no-size", "empty"})

    def test_unreadable_and_tricky_files_are_stopped(self) -> None:
        self.assertEqual(codes("not svg"), ["unreadable"])
        self.assertEqual(codes('<!DOCTYPE svg [<!ENTITY a "b">]>' + HEAD + "</svg>"), ["unreadable"])

    def test_live_text_and_pictures_are_not_outlines(self) -> None:
        for tag in ('<text y="50" font-size="40">Hi</text>', '<image href="a.png"/>'):
            self.assertIn("not-outlines", codes(HEAD + '<circle cx="50" cy="50" r="30"/>' + tag + "</svg>"))

    def test_two_colours_of_one_darkness_are_named(self) -> None:
        def codes_of(one: str, two: str, gap: float = 0) -> list[str]:
            art = Art().add(rect(0, 0, 100, 100), one).add(rect(100 + gap, 0, 100, 100), two)
            return [f.code for f in check_art(art).findings]
        self.assertIn("same-darkness", codes_of("#c8102e", "#0a7a3c"))
        self.assertNotIn("same-darkness", codes_of("#c8102e", "#f4c430"))
        self.assertNotIn("same-darkness", codes_of("#c8102e", "#0a7a3c", 300))  # far apart, no shared edge

    def test_a_dent_says_where_it_is(self) -> None:
        dent = HEAD + '<path d="M20 80L20 50C22 30 40 20 60 20L80 20L80 80Z"/></svg>'
        said = [f.text for f in check(dent).findings if f.code == "bump"]
        self.assertEqual(len(said), 1)
        self.assertIn("near (20, 50)", said[0])

    def test_part_outside_the_picture(self) -> None:
        self.assertIn("cut-off", codes(HEAD + '<circle cx="90" cy="50" r="30"/></svg>'))

    def test_group_moves_are_followed(self) -> None:
        inside = HEAD + '<g transform="translate(50 50)"><circle r="30"/></g></svg>'
        self.assertEqual(codes(inside), [])
        for move in ("rotate(20 50 50)", "scale(1.2) translate(-8,-8)", "matrix(1 0 0 1 3 0)",
                     "skewX(8) translate(-6 0)"):
            with self.subTest(move):
                body = '<circle cx="50" cy="50" r="22"/></g></svg>'
                self.assertNotIn("cut-off", codes(HEAD + f'<g transform="{move}">' + body))
        away = '<g transform="translate(60 0)"><circle cx="50" cy="50" r="22"/></g></svg>'
        self.assertIn("cut-off", codes(HEAD + away))

    def test_old_ribbon_is_a_fake_curve_and_the_new_stroke_is_not(self) -> None:
        points = ((100, 500), (300, 100), (700, 900), (900, 500))
        old = runpy.run_path(str(support.OLD_TOOLS / "bezier.py"))  # the current logo-maker tool
        path = old["ribbon_path_d"]([points], [(0, 60), (1, 60)])
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><path d="{path}"/></svg>'
        self.assertIn("fake-curve", codes(svg))
        self.assertEqual(codes(Art().add(stroke([(100, 500), (300, 300), (700, 700), (900, 500)],
                                                60)).svg(0.1)), [])

    def test_missing_extremes(self) -> None:
        bulge = HEAD + '<path d="M20 80C20 0 80 0 80 80Z"/></svg>'
        self.assertIn("extremes", codes(bulge))

    def test_faint_colour_and_live_stroke(self) -> None:
        self.assertIn("faint", codes(HEAD + '<circle cx="50" cy="50" r="30" fill="#ffee88"/></svg>'))
        self.assertIn("live-stroke", codes(
            HEAD + '<circle cx="50" cy="50" r="30" fill="none" stroke="#000" stroke-width="9"/></svg>'))


class SmallTests(unittest.TestCase):
    def test_thin_ring_is_refused_and_heavy_ring_passes(self) -> None:
        self.assertIn("too-thin", codes(Art().add(ring(50, 50, 48, 46)).svg(), small=True))
        self.assertEqual(codes(Art().add(ring(50, 50, 48, 30)).svg(), small=True), [])

    def test_closing_hole(self) -> None:
        shape = rect(0, 0, 100, 100) - rect(49, 20, 2, 60)
        self.assertIn("holes-close", codes(Art().add(shape).svg(), small=True))

    def test_words_need_more_height_than_a_symbol(self) -> None:
        symbol = Art().add(circle(200, 200, 200))
        word = Art().put(symbol).add(text("Naseem", support.FONT, 120).move(450, 250), lettering=True)
        self.assertEqual(smallest_height(symbol), 16)
        self.assertGreaterEqual(smallest_height(word), 32)


class ArtworkTests(unittest.TestCase):
    @staticmethod
    def found(art: Art) -> list[str]:
        return [f.code for f in check_art(art).findings if f.level == "fix"]

    def test_detail_that_needs_colour(self) -> None:
        art = Art().add(rect(0, 0, 100, 100), "#0f4c4a").add(circle(50, 50, 20), "#e2743b")
        self.assertIn("needs-colour", self.found(art))

    def test_lines_that_touch_or_almost_touch(self) -> None:
        arabic = text("نسيم", support.FONT, 400, 700)
        latin = text("Naseem", support.FONT, 250, 600)
        crash = Art().add(arabic, lettering=True).add(latin.move(0, 250), lettering=True)
        clear = Art().add(arabic, lettering=True).add(latin.move(0, 420), lettering=True)
        self.assertIn("words-touch", self.found(crash))
        self.assertEqual(self.found(clear), [])

    def test_twins(self) -> None:
        marks = {"a": Art().add(circle(500, 500, 400) - circle(660, 420, 330)).svg(),
                 "b": Art().add(circle(50, 50, 40) - circle(66.5, 42, 33), "#cc0000").svg(),
                 "c": Art().add(rect(0, 0, 90, 30)).svg()}
        self.assertEqual(twins(marks), [("a", "b")])

    def test_sheets_are_drawn(self) -> None:
        svg = Art().add(circle(50, 50, 40), "#0f4c4a").svg(0.1)
        self.assertEqual(look({"primary": svg, "symbol": svg, "small": svg}, "A").size, (1000, 2426))
        self.assertGreater(contact({"1": svg, "2": svg}).width, 600)


class LibraryTests(unittest.TestCase):
    def test_pillow_is_only_used_on_our_own_pictures(self) -> None:
        """CVE-2026-137940 (no fix yet) needs ImageMath and a crafted image.

        The accepted scan finding rests on this: no ImageMath, and only
        two places open pictures, both on files this code just made.
        """
        opened = []
        for path in sorted((support.HERE.parent / "logostudio").glob("*.py")):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("ImageMath", source)
            opened += [path.name] * source.count("Image.open(")
        self.assertEqual(opened, ["art.py", "kit.py"])


if __name__ == "__main__":
    unittest.main()
