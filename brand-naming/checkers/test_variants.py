import unittest

import similarity
import variants

from variants import arabic_romanizations, expand, respellings


class T(unittest.TestCase):
    def test_normalize_matches_similarity(self):
        for name in ("Réveni!", "أحمد", "مدرسة", "شـركة", "My Brand 2", ""):
            self.assertEqual(variants.normalize(name), similarity.normalize(name))

    def test_ph_f(self):
        self.assertIn("fone", respellings("Phone"))

    def test_p_b_arabic(self):
        self.assertIn("bixel", arabic_romanizations("Pixel"))

    def test_camel_substrings(self):
        e = expand("SlopThreshold")
        self.assertIn("slop", e["substrings_initials"])
        self.assertIn("st", e["substrings_initials"])

    def test_exact(self):
        self.assertEqual(expand("Reveni")["exact"], "reveni")


if __name__ == "__main__":
    unittest.main()
