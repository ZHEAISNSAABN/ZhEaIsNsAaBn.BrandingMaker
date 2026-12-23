import unittest

from run_validator import validate


class TestRunValidator(unittest.TestCase):
    def test_blocks(self):
        self.assertTrue(validate({"winner": "X", "stages": {}})["block_delivery"])

    def test_assumed(self):
        stages = {
            name: {}
            for name in [
                "homework",
                "rooms",
                "provenance",
                "dirty",
                "orbit_search",
                "availability",
                "decision",
                "skipped_gates_disclosure",
            ]
        }
        stages["intake"] = {
            "approver": {"source": "assumed"},
            "timing": {"source": "user-stated"},
        }
        stages["winner_checked"] = ["X"]
        run = {"winner": "X", "label": "provisional", "capabilities": {}, "stages": stages}
        self.assertFalse(validate(run)["ok"])


if __name__ == "__main__":
    unittest.main()
