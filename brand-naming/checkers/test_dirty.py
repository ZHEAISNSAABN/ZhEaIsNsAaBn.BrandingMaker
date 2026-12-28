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

    def test_uncovered_script_is_unknown_not_clean(self):
        result = check("نور")
        self.assertEqual(result["verdict"], "unknown")
        self.assertEqual(result["scripts_without_list"], ["ARABIC"])

    def test_franco_digits_are_letters(self):
        cells = {"ar-latn": {"3ars": 2}}
        self.assertEqual(check("3ars", cells)["verdict"], "kill-review")
        self.assertEqual(check("Ars", cells)["verdict"], "no-hit")

    def test_regulated_term_only_flags(self):
        self.assertEqual(check("BankFlow")["verdict"], "flag")
        self.assertEqual(check("بنك النور")["verdict"], "flag")
        self.assertEqual(check("Secure")["verdict"], "no-hit")

    def test_empty_cells_reported(self):
        self.assertIn("political", check("Erraseal")["empty_cells"])

    def test_sureness_zero_ignored(self):
        cells = {"en": {"adult": 0}}
        self.assertEqual(check("Adult", cells)["verdict"], "no-hit")


if __name__ == "__main__":
    unittest.main()
