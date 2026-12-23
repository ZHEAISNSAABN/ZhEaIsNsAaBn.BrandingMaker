import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from gate_validator import validate  # noqa: E402


def full_events():
    events = [
        {"kind": "preflight", "capabilities": {
            "subagents": True, "search": True, "ai_hero": True,
            "network": True, "tools": True, "human_approver": True}},
        {"kind": "handoff", "approved": True},
        {"kind": "checker", "name": "contrast", "value": 4.5},
        {"kind": "checker", "name": "cvd", "value": 3.4},
        {"kind": "disclosure", "skipped": [], "degraded": []},
        {"kind": "package", "kit": True},
    ]
    events += [{"kind": "gate", "gate": g} for g in
               ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]]
    return events


class GateValidatorTest(unittest.TestCase):
    def test_full_run_passes(self):
        self.assertEqual(validate(full_events()), [])

    def test_low_contrast_blocks(self):
        events = full_events()
        events[2]["value"] = 2.8
        self.assertTrue(any("contrast" in p for p in validate(events)))

    def test_degraded_host_kit_blocked(self):
        events = full_events()
        events[0]["capabilities"]["ai_hero"] = False
        self.assertTrue(any("ai_hero" in p for p in validate(events)))

    def test_missing_disclosure_blocks(self):
        events = [e for e in full_events() if e["kind"] != "disclosure"]
        self.assertTrue(any("disclosure" in p for p in validate(events)))

    def test_provisional_handoff_no_kit(self):
        events = full_events()
        events[1] = {"kind": "handoff", "approved": False, "provisional": True}
        self.assertTrue(any("handoff" in p for p in validate(events)))


if __name__ == "__main__":
    unittest.main()
