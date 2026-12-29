"""Shapes, strokes and letters: real curves, few points, right picture."""
from __future__ import annotations

import math
import unittest

import numpy as np
import support
from logostudio import (Art, Shape, circle, corner, curve, heights, letters, polygon, rect, repeat,
                        ring, stroke, text, toward)
from logostudio.art import path_data, render
from logostudio.bezier import missing_extremes
from logostudio.lettering import _font, _outline, _shaped


def extremes(shape: Shape) -> int:
    return sum(len(missing_extremes(s, 1)) for c in shape.contours for s in c)


def curves(shape: Shape) -> int:
    return sum(len(s) == 4 for c in shape.contours for s in c)


class ShapeTests(unittest.TestCase):
    def test_circle_is_four_curves_and_the_right_size(self) -> None:
        shape = circle(500, 500, 400)
        self.assertEqual(shape.points, 4)
        self.assertEqual(shape.bounds, (100, 100, 900, 900))
        self.assertAlmostEqual(shape.area / (math.pi * 400 ** 2), 1, places=2)

    def test_cutting_keeps_curves_and_points_on_the_edges(self) -> None:
        moon = circle(500, 500, 400) - circle(660, 420, 330)
        self.assertEqual((curves(moon), moon.points), (7, 7))
        self.assertEqual(extremes(moon), 0)

    def test_join_cut_and_overlap_areas(self) -> None:
        a, b = rect(0, 0, 100, 100), rect(50, 0, 100, 100)
        self.assertAlmostEqual((a | b).area, 15000, places=3)
        self.assertAlmostEqual((a - b).area, 5000, places=3)
        self.assertAlmostEqual((a & b).area, 5000, places=3)
        self.assertEqual((a - Shape()).area, a.area)
        self.assertEqual((a & Shape()).points, 0)

    def test_joined_boxes_become_one_plain_box(self) -> None:
        self.assertEqual((rect(0, 0, 100, 100) | rect(50, 0, 100, 100)).points, 4)

    def test_ring_has_a_hole(self) -> None:
        self.assertAlmostEqual(ring(0, 0, 100, 50).area / (math.pi * 7500), 1, places=2)

    def test_rounded_corners_never_cross(self) -> None:
        shape = polygon([(0, 0), (100, 0), (50, 80)], radius=500)
        left, top, right, bottom = shape.bounds
        self.assertTrue(left >= -0.01 and top >= -0.01 and right <= 100.01 and bottom <= 80.01)

    def test_smooth_curve_through_a_square_of_points_is_a_circle(self) -> None:
        shape = curve([(500, 100), (900, 500), (500, 900), (100, 500)])
        self.assertAlmostEqual(shape.area / (math.pi * 400 ** 2), 1, places=2)

    def test_corner_stays_sharp_and_toward_is_obeyed(self) -> None:
        shape = curve([corner(500, 80), (820, 560), toward(500, 920, 180), (180, 560)])
        self.assertAlmostEqual(shape.bounds[3], 920, delta=0.5)
        self.assertEqual(extremes(shape), 0)

    def test_moving_keeps_the_shape(self) -> None:
        moon = circle(500, 500, 400) - circle(660, 420, 330)
        for changed in (moon.mirror(), moon.flip(), moon.rotate(37), moon.move(9, -4)):
            self.assertAlmostEqual(changed.area / moon.area, 1, places=3)
            self.assertEqual(extremes(changed), 0)
        self.assertAlmostEqual((moon.mirror() | rect(0, 0, 1, 1)).area, moon.area + 1, delta=5)

    def test_fit_centres_without_stretching(self) -> None:
        box = rect(3, 7, 40, 20).fit(0, 0, 100, 100).bounds
        self.assertEqual([round(v, 6) for v in box], [0, 25, 100, 75])

    def test_repeat_turns_around_the_point(self) -> None:
        left, top, right, bottom = repeat(circle(500, 200, 60), 4, (500, 500)).bounds
        self.assertEqual([round(v) for v in (left, top, right, bottom)], [140, 140, 860, 860])


class StrokeTests(unittest.TestCase):
    WAVE = ((100, 500), (300, 250), (600, 750), (900, 500))

    def test_curved_stroke_has_curved_edges_and_few_points(self) -> None:
        shape = stroke(self.WAVE, 90)
        self.assertGreater(curves(shape), 8)
        self.assertLess(shape.points, 24)
        self.assertEqual(sum(len(s) == 2 for c in shape.contours for s in c), 2)  # the two ends

    def test_width_is_kept(self) -> None:
        shape = stroke([(0, 0), (1000, 0)], 80)
        self.assertEqual([round(v, 3) for v in shape.bounds], [0, -40, 1000, 40])

    def test_swelling_shows_no_corner_in_the_middle(self) -> None:
        shape = stroke([toward(0, 0, 0), toward(1000, 0, 0)], [(0, 20), (.5, 200), (1, 20)])
        flat = [s for c in shape.contours for s in c if len(s) == 4]
        middle = [s for s in flat if abs(s[0][0] - 500) < 2 or abs(s[-1][0] - 500) < 2]
        self.assertTrue(middle)
        for segment in middle:
            handle = segment[1] if abs(segment[0][0] - 500) < 2 else segment[2]
            self.assertAlmostEqual(abs(handle[1]), 100, delta=1)

    def test_sharp_and_round_joins(self) -> None:
        bend = [corner(100, 900), corner(500, 100), corner(900, 900)]
        self.assertLess(stroke(bend, 100).bounds[1], stroke(bend, 100, joins="round").bounds[1])
        self.assertAlmostEqual(stroke(bend, 100, joins="round").bounds[1], 50, delta=0.5)

    def test_closed_square_stroke_has_square_corners(self) -> None:
        square = [corner(200, 200), corner(800, 200), corner(800, 800), corner(200, 800)]
        shape = stroke(square, 100, closed=True)
        self.assertEqual([round(v, 3) for v in shape.bounds], [150, 150, 850, 850])
        self.assertEqual(shape.points, 8)


class LetterTests(unittest.TestCase):
    WORDS = ("نسيم", "محمد", "القاهرة", "سلسبيل", "شمس", "ياسمين", "مصر", "نور", "غيث", "بنك")

    @staticmethod
    def picture(paths: str, box: str) -> np.ndarray:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">'
               f'<path d="{paths}"/></svg>')
        return np.asarray(render(svg, width=500).getchannel("A")) > 127

    def test_merging_never_changes_an_arabic_word(self) -> None:
        """skia-pathops lost half of the seen in the first word; the picture must match."""
        for word in self.WORDS:
            with self.subTest(word):
                face = _font(support.FONT, 700)
                infos, places = _shaped(face, word, {})
                raw, x = Shape(), 0.0
                for info, place in zip(infos, places):
                    raw.contours += _outline(face, info.codepoint, 0.4, x, 0).contours
                    x += place.x_advance * 0.4
                merged = text(word, support.FONT, 0.4 * face.face.upem, 700)
                box = f"-20 -500 {x + 40:.0f} 800"
                before = self.picture(path_data(raw), box)
                after = self.picture(path_data(merged), box)
                self.assertLess((before ^ after).sum() / before.sum(), 0.005)
                self.assertLess(len(merged.contours), len(raw.contours))

    def test_kashida_widens_and_stays_joined(self) -> None:
        plain = text("نسيم", support.FONT, 400, 700)
        wide = text("نسيم", support.FONT, 400, 700, kashida={2: 1})
        self.assertGreater(wide.width, plain.width + 20)
        self.assertEqual(len(wide.contours), len(plain.contours))

    def test_spacing_arabic_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "kashida"):
            text("نسيم", support.FONT, spacing=20)

    def test_missing_letter_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "no shape"):
            text("Z", support.FONT)

    def test_kern_moves_only_what_follows(self) -> None:
        loose = letters("Nas", support.FONT, 400, kern={0: 100})
        plain = letters("Nas", support.FONT, 400)
        self.assertEqual(loose[0].bounds, plain[0].bounds)
        self.assertAlmostEqual(loose[1].bounds[0] - plain[1].bounds[0], 40, places=3)

    def test_heights_are_measured(self) -> None:
        found = heights(support.FONT, 400, 700)
        self.assertGreater(found["capital"], found["small"])
        self.assertIn("tooth", found)


class ArtTests(unittest.TestCase):
    def test_white_layers_become_holes_in_one_colour(self) -> None:
        art = Art().add(rect(0, 0, 100, 100), "#0f4c4a").add(rect(25, 25, 50, 50), "#ffffff")
        self.assertAlmostEqual(art.one_colour("#000000").layers[0].shape.area, 7500, places=3)

    def test_bad_colour_and_empty_shape_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            Art().add(rect(0, 0, 1, 1), "red")
        with self.assertRaises(ValueError):
            Art().add(Shape(), "#000000")

    def test_put_scales_from_the_top_left(self) -> None:
        art = Art().put(Art().add(rect(50, 50, 100, 40)), 10, 20, scale=2)
        self.assertEqual(art.bounds, (10, 20, 210, 100))

    def test_same_script_same_file(self) -> None:
        def draw() -> str:
            return Art().add(circle(5, 5, 4) - circle(6, 4, 3)).svg(0.1)
        self.assertEqual(draw(), draw())


if __name__ == "__main__":
    unittest.main()
