import tempfile
import unittest
import pathlib

import arabic
import calibration
import clocks
import decision
import defensive
import identity
import ledger
import meaning


class TestGaps(unittest.TestCase):
    def test_ledger_attractor(self):
        with tempfile.TemporaryDirectory() as d:
            path = str(pathlib.Path(d) / "ledger.json")
            ledger.record(path, "r1", [{"name": "Winnowgate", "root": "winnow"}])
            out = ledger.record(path, "r2", [{"name": "Winnowmark", "root": "winnow"}])
            self.assertEqual(out["attractors"], ["winnow"])

    def test_clocks(self):
        self.assertGreater(clocks.paris_priority("2026-01-01", "2026-02-01")["days_left"], 0)
        self.assertEqual(clocks.watch_escalation("2020-01-01", "2026-01-01")["acquiescence_risk"], "high")
        with self.assertRaises(ValueError):
            clocks.docket("unknown", "2026-01-01", 6, "2026-02-01")

    def test_months_are_calendar_months(self):
        self.assertEqual(
            clocks.paris_priority("2026-09-01", "2026-10-01")["priority_deadline_approx"],
            "2027-03-01")
        self.assertEqual(
            clocks.docket("filing", "2026-01-31", 1, "2026-02-01")["due"], "2026-02-28")
        self.assertEqual(
            clocks.docket("filing", "2026-12-15", 12, "2027-01-01")["due"], "2027-12-15")

    def test_arabic_normalize(self):
        self.assertEqual(arabic.normalize_ar("أحمد"), "احمد")
        self.assertEqual(arabic.normalize_ar("مدرسة"), "مدرسه")
        self.assertTrue(arabic.definiteness_flag(["شركة", "النور"])["flag"])

    def test_defensive_includes_hallucinated(self):
        out = defensive.claim_list("erraseal", hallucinated=["eraseal"])
        self.assertIn("eraseal", out["forms"])

    def test_identity_missing(self):
        self.assertFalse(identity.validate({"display": "X"})["complete"])

    def test_calibration_smoke_label(self):
        out = calibration.score([{"expected": "kill", "actual": "pass"}])
        self.assertEqual(out["false_pass"], 1)
        self.assertIn("smoke", out["label"])

    def test_decision_cycle_and_shrink(self):
        out = decision.condorcet({("a", "b"): "a", ("b", "c"): "b", ("a", "c"): "c"})
        self.assertTrue(out["cycle"])
        self.assertLess(decision.shrink(90, 60, 0.5, 8)["shrunk"], 90)

    def test_meaning_orbit(self):
        out = meaning.meaning_orbit([{"form": "seal", "gloss": "closure",
                                      "equivalents": ["sceau"]}])
        self.assertIn("sceau trademark", out["queries"])


if __name__ == "__main__":
    unittest.main()
