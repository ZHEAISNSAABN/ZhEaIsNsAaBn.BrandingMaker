import unittest

from dirty import check, load_cells


class DirtyTest(unittest.TestCase):
    def test_cells_seeded(self):
        cells = load_cells()
        self.assertGreater(len(cells["en"]), 1000)
        self.assertGreater(len(cells["ar-latn"]), 100)

    def test_clean_names_no_hit(self):
        for name in ("Erraseal", "SlopThreshold", "Winnowgate"):
            self.assertEqual(check(name)["verdict"], "no-hit")

    def test_exact_dirty_kill_review(self):
        cells = {"en": {"badword": 2}}
        self.assertEqual(check("Badword", cells)["verdict"], "kill-review")

    def test_sureness_zero_ignored(self):
        cells = {"en": {"adult": 0}}
        self.assertEqual(check("Adult", cells)["verdict"], "no-hit")


if __name__ == "__main__":
    unittest.main()
