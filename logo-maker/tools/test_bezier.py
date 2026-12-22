import unittest

from bezier import cubic_point, gradient_def, ribbon_outline, ribbon_path_d, ribbon_svg

SEG = ((0, 0), (30, -40), (70, 40), (100, 0))
SEG2 = ((100, 0), (130, 30), (160, -30), (190, 0))


class BezierTest(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(cubic_point(*SEG, 0), (0, 0))
        self.assertEqual(cubic_point(*SEG, 1), (100, 0))

    def test_t_out_of_range(self):
        with self.assertRaises(ValueError):
            cubic_point(*SEG, 1.5)

    def test_outline_width(self):
        left, right = ribbon_outline([SEG], [(0, 20), (1, 20)], samples_per_segment=10)
        self.assertEqual(len(left), 11)
        mid = 5
        dist = (
            (left[mid][0] - right[mid][0]) ** 2 + (left[mid][1] - right[mid][1]) ** 2
        ) ** 0.5
        self.assertAlmostEqual(dist, 20, places=6)

    def test_width_profile_tapers(self):
        left, right = ribbon_outline([SEG], [(0, 30), (1, 10)], samples_per_segment=10)
        def width(i):
            return ((left[i][0] - right[i][0]) ** 2 + (left[i][1] - right[i][1]) ** 2) ** 0.5
        self.assertAlmostEqual(width(0), 30, places=6)
        self.assertAlmostEqual(width(-1), 10, places=6)

    def test_chained_segments(self):
        left, _ = ribbon_outline([SEG, SEG2], [(0, 12), (1, 12)], samples_per_segment=8)
        self.assertEqual(len(left), 17)

    def test_unchained_rejected(self):
        with self.assertRaises(ValueError):
            ribbon_outline([SEG, ((0, 0), (1, 1), (2, 2), (3, 3))], [(0, 10)])

    def test_path_closed(self):
        d = ribbon_path_d([SEG], [(0, 16), (1, 16)])
        self.assertTrue(d.startswith("M "))
        self.assertTrue(d.endswith(" Z"))

    def test_gradient_stops_validated(self):
        with self.assertRaises(ValueError):
            gradient_def("g", [(0, "#000")])
        with self.assertRaises(ValueError):
            gradient_def("g", [(0, "#000"), (2, "#fff")])

    def test_svg_accessible_gradient(self):
        svg = ribbon_svg(
            [SEG],
            [(0, 18), (1, 18)],
            [(0, "#00e5ff"), (1, "#2962ff")],
            "0 -60 100 120",
            "Hero ribbon",
        )
        self.assertIn('role="img"', svg)
        self.assertIn("<title>Hero ribbon</title>", svg)
        self.assertIn("linearGradient", svg)
        self.assertIn('fill="url(#hero)"', svg)


if __name__ == "__main__":
    unittest.main()
