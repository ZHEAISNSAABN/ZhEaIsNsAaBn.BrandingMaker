import unittest

from similarity import edit_distance, normalize, nysiis, signals, soundex


class T(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Réveni!"), "reveni")

    def test_edit(self):
        self.assertEqual(edit_distance("reveni", "reveny"), 1)

    def test_soundex_homophone(self):
        self.assertEqual(soundex("Smith"), soundex("Smyth"))

    def test_nysiis_published_examples(self):
        expected = {"Knight": "NAGT", "Macintosh": "MCANT", "Smith": "SNAT",
                    "Schmidt": "SNAD", "Brown": "BRAN", "Lawson": "LASAN",
                    "Phillips": "FALAP", "Mitchell": "MATCAL"}
        self.assertEqual({name: nysiis(name) for name in expected}, expected)
        self.assertEqual(nysiis("نور"), "")

    def test_arabic_names_compared_as_text(self):
        different = signals("نور", "سلام")
        self.assertFalse(different["normalized_equal"])
        self.assertFalse(different["substring"])
        self.assertTrue(signals("أحمد", "احمد")["normalized_equal"])
        self.assertTrue(signals("مدرسة", "مدرسه")["normalized_equal"])

    def test_empty_never_matches(self):
        self.assertFalse(signals("!!", "??")["normalized_equal"])

    def test_signals(self):
        s = signals("Reveni", "Reveni Reminder")
        self.assertTrue(s["substring"])
        self.assertFalse(signals("Reveni", "Zebra")["normalized_equal"])


if __name__ == "__main__":
    unittest.main()
