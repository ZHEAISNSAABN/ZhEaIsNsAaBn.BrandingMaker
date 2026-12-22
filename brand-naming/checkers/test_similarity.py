import unittest

from similarity import edit_distance, normalize, signals, soundex


class T(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Réveni!"), "reveni")

    def test_edit(self):
        self.assertEqual(edit_distance("reveni", "reveny"), 1)

    def test_soundex_homophone(self):
        self.assertEqual(soundex("Smith"), soundex("Smyth"))

    def test_signals(self):
        s = signals("Reveni", "Reveni Reminder")
        self.assertTrue(s["substring"])
        self.assertFalse(signals("Reveni", "Zebra")["normalized_equal"])


if __name__ == "__main__":
    unittest.main()
