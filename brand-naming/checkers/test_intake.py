import unittest

from intake import validate

FULL = {"what_naming": "product", "offer": "gate", "languages": ["en"],
        "audience": "devs", "geography": "global", "scripts": ["Latin"],
        "pronunciation_target": "en", "approver": "owner", "timing": "2026",
        "veto_holders": [], "budget": "unknown", "incumbent": "none",
        "forbidden": []}


class IntakeTest(unittest.TestCase):
    def test_complete(self):
        self.assertTrue(validate(FULL)["rooms_may_start"])

    def test_missing_language_blocks(self):
        bad = dict(FULL)
        del bad["languages"]
        result = validate(bad)
        self.assertFalse(result["rooms_may_start"])
        self.assertIn("languages", result["missing_required"])


if __name__ == "__main__":
    unittest.main()
