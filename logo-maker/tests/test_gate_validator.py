import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from gate_validator import event_hash, validate  # noqa: E402

SHA = "a" * 64


def full_events():
    raw = [
        {"kind": "spec_attestation", "spec_version": "0.10",
         "spec_sha256": SHA},
        {"kind": "preflight", "capabilities": {
            "subagents": True, "search": True, "ai_hero": True,
            "network": True, "tools": True, "human_approver": True}},
        {"kind": "handoff", "approved": True},
    ]
    def gate(g):
        return {"kind": "gate", "gate": g, "status": "pass",
                "artifact": {"path": f"artifacts/{g}.md", "sha256": SHA}}

    def artifact(kind, **extra):
        return dict({"kind": kind,
                     "artifact": {"path": f"artifacts/{kind}.md",
                                  "sha256": SHA}}, **extra)

    raw += [gate("G0"), gate("G1"), gate("G2"),
            artifact("brief_signoff", signed_by="Hassan"),
            gate("G3"), artifact("moodboard"), gate("G4"),
            artifact("palette"), gate("G5"),
            artifact("construction_record", candidate="A"), gate("G6")]
    raw += [
        {"kind": "checker", "name": "contrast", "value": 3.4,
         "pairs": [{"fg": "ink", "bg": "ground", "value": 4.5},
                   {"fg": "accent", "bg": "ground", "value": 3.4}]},
        {"kind": "checker", "name": "cvd", "value": 3.4},
        {"kind": "size_proof", "px": 16,
         "artifact": {"path": "proof/16.png", "sha256": SHA}},
        {"kind": "size_proof", "px": 32,
         "artifact": {"path": "proof/32.png", "sha256": SHA}},
        {"kind": "font", "family": "Noto Sans", "licence": "OFL-1.1",
         "source": "fonts.google.com"},
        {"kind": "disclosure", "skipped": [], "degraded": []},
        {"kind": "package", "kit": True},
    ]
    events, prev = [], ""
    for i, event in enumerate(raw):
        event = dict(event, seq=i + 1,
                     ts=f"2026-12-23T08:{i:02d}:00+02:00")
        event["hash"] = event_hash(event, prev)
        prev = event["hash"]
        events.append(event)
    return events


def rechain(events):
    prev = ""
    for event in events:
        event.pop("hash", None)
        event["hash"] = event_hash(event, prev)
        prev = event["hash"]
    return events


class GateValidatorTest(unittest.TestCase):
    def test_full_run_passes(self):
        self.assertEqual(validate(full_events()), [])

    def test_low_contrast_blocks(self):
        events = full_events()
        for e in events:
            if e.get("name") == "contrast":
                e["value"] = 2.8
        self.assertTrue(any("contrast" in p for p in validate(rechain(events))))

    def test_degraded_host_kit_blocked(self):
        events = full_events()
        events[1]["capabilities"]["ai_hero"] = False
        self.assertTrue(any("ai_hero" in p for p in validate(rechain(events))))

    def test_missing_disclosure_blocks(self):
        events = [e for e in full_events() if e["kind"] != "disclosure"]
        self.assertTrue(any("disclosure" in p
                            for p in validate(rechain(events))))

    def test_provisional_handoff_no_kit(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        self.assertTrue(any("handoff" in p for p in validate(rechain(events))))

    def test_degraded_gate_note_does_not_count(self):
        events = full_events()
        for e in events:
            if e.get("gate") == "G5":
                e["status"] = "degraded"
        self.assertTrue(any("G5" in p for p in validate(rechain(events))))

    def test_gate_without_artifact_blocks(self):
        events = full_events()
        for e in events:
            if e.get("gate") == "G1":
                e.pop("artifact")
        self.assertTrue(any("artifact" in p for p in validate(rechain(events))))

    def test_backfilled_timestamps_block(self):
        events = full_events()
        for e in events:
            e["ts"] = "2026-12-23T08:00:00+02:00"
        self.assertTrue(any("backfilled" in p
                            for p in validate(rechain(events))))

    def test_missing_spec_attestation_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "spec_attestation"]
        self.assertTrue(any("attestation" in p
                            for p in validate(rechain(events))))

    def test_unnamed_font_licence_blocks(self):
        events = full_events()
        for e in events:
            if e["kind"] == "font":
                e.pop("licence")
        self.assertTrue(any("licence" in p for p in validate(rechain(events))))

    def test_missing_16px_proof_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "size_proof" and e["px"] == 16)]
        self.assertTrue(any("16px" in p for p in validate(rechain(events))))

    def test_broken_hash_chain_blocks_kit(self):
        events = full_events()
        events[3]["artifact"]["path"] = "artifacts/tampered.md"
        self.assertTrue(any("hash chain" in p for p in validate(events)))

    def test_provisional_without_acceptance_blocks(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        problems = validate(rechain(events))
        self.assertTrue(any("not permission" in p for p in problems))

    def test_provisional_acceptance_by_approver_clears_stop(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope": "concept exploration only",
                          "seq": 0, "ts": "2026-12-23T07:59:00+02:00"})
        for i, e in enumerate(events):
            e["seq"] = i + 1
            e["ts"] = f"2026-12-23T08:{i:02d}:00+02:00"
        problems = validate(rechain(events))
        self.assertFalse(any("not permission" in p for p in problems))
        self.assertTrue(any("kit packaging blocked" in p
                            for p in problems))

    def test_self_granted_provisional_blocks(self):
        events = full_events()
        events[1]["capabilities"]["search"] = False
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "consumer", "scope": "all",
                          "seq": 0, "ts": "2026-12-23T07:59:00+02:00"})
        for i, e in enumerate(events):
            e["seq"] = i + 1
            e["ts"] = f"2026-12-23T08:{i:02d}:00+02:00"
        self.assertTrue(any("self-grant" in p
                            for p in validate(rechain(events))))

    def test_missing_brief_signoff_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "brief_signoff"]
        self.assertTrue(any("brief sign-off" in p
                            for p in validate(rechain(events))))

    def test_missing_moodboard_palette_construction_block(self):
        for kind in ("moodboard", "palette", "construction_record"):
            events = [e for e in full_events() if e["kind"] != kind]
            self.assertTrue(any(kind in p
                                for p in validate(rechain(events))), kind)

    def test_contrast_without_pairs_blocks(self):
        events = full_events()
        for e in events:
            if e.get("name") == "contrast":
                e.pop("pairs")
        self.assertTrue(any("all-pairs" in p
                            for p in validate(rechain(events))))

    def test_contrast_false_pass_claim_blocks(self):
        events = full_events()
        for e in events:
            if e.get("name") == "contrast":
                e["value"] = 4.5
                e["pairs"].append(
                    {"fg": "red", "bg": "blue", "value": 1.8})
        problems = validate(rechain(events))
        self.assertTrue(any("false pass" in p for p in problems))
        self.assertTrue(any("red on blue" in p for p in problems))

    def test_mid_run_through_g2_passes_early(self):
        events = full_events()[:6]
        self.assertEqual(validate(rechain(events), through="G2"), [])

    def test_mid_run_through_g3_without_signoff_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "brief_signoff"]
        problems = validate(rechain(events), through="G3")
        self.assertTrue(any("brief sign-off" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
