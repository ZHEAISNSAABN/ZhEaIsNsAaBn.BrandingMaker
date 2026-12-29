import contextlib
import hashlib
import io
import itertools
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(
    0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
# sibling tool import after sys.path setup
from approval import event_picker_sha256  # noqa: E402
# sibling tool import after sys.path setup
from gate_validator import (  # noqa: E402
    VALIDATOR_VERSION, contrast_ratio, cvd_ratio, event_hash,
    evidence_sha256, main as validator_main, validate)

SHA = "a" * 64
FIXTURE = pathlib.Path(tempfile.mkdtemp(prefix="logo-ledger-"))
PALETTE = {"ink": "#111111", "ground": "#ffffff", "accent": "#d84315"}


def write_artifact(name, data):
    path = FIXTURE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, (dict, list)):
        data = json.dumps(data)
    path.write_text(data, encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"path": str(path), "sha256": digest}


def svg_artifact(name, colours):
    rects = "".join(
        f'<rect fill="{hex_value}" width="10" height="10"/>'
        for hex_value in colours.values())
    return write_artifact(
        name, f'<svg xmlns="http://www.w3.org/2000/svg">{rects}</svg>')


PALETTE_ARTIFACT = write_artifact("palette.json", {"colours": [
    {"name": name, "hex": hex_value}
    for name, hex_value in PALETTE.items()]})
SVG_A = svg_artifact("candidate-a.svg", PALETTE)
SVG_B = svg_artifact("candidate-b.svg", PALETTE)
DIAGNOSTIC = write_artifact("search-diagnostic.json", {
    "searches": 12, "pages_opened": 9,
    "stuffed_queries_rejected": 0, "provisional_claims": 3})
ZERO_DIAGNOSTIC = write_artifact("search-diagnostic-zero.json", {
    "searches": 0, "pages_opened": 0,
    "stuffed_queries_rejected": 0, "provisional_claims": 0})
# Real SearchUnsearchable 2.5.4 round_log format: mode full
# with target_depth, category tree declared before searching,
# declared first (arms hooks), then attestation;: type query/page/
# event, kind is a subfield, every event seq/at/depth and the one
# generated invocation_id for the whole log, queries carry
# results + executed_at execution evidence, timestamps sequential
# with varied gaps (not batch-written, no uniform-spacing dodge),
# script events evidence required scripts, attestation declares
# enforcement hook, pages labelled extract_page.
# Logo consumes search as ai_consumer: audience declared on the
# attestation, structured fields back, decision recorded with NO
# presentation/picker event and no human_summary. A blocked page
# is not an opened page.
def round_log_entries():
    entries = []
    second = [0]
    gaps = iter([2, 3, 5, 2, 4, 7, 3, 6, 2, 5, 4, 3] * 12)

    def stamp():
        second[0] += next(gaps)
        return f"2026-12-23T10:{second[0] // 60:02d}:{second[0] % 60:02d}+00:00"

    def add(entry):
        entry["seq"] = len(entries) + 1
        entry["invocation_id"] = "inv-rl-round-1"
        entry["at"] = stamp()
        entry["depth"] = 1
        entries.append(entry)
        return entry

    add({"type": "event", "kind": "mode", "mode": "full",
         "target_depth": 1, "message": "full"})
    add({"type": "event", "kind": "attestation",
         "skill_version": "2.5.4", "expected_version": "2.5.4",
         "audience": "ai_consumer", "enforcement": "hook",
         "message": "loaded 2.5.4"})
    for name in ("letterform", "emblem"):
        add({"type": "event", "kind": "category",
             "category": name, "message": name})
    add({"type": "event", "kind": "sections_read",
         "sections": ["trigger_modes", "presentation_contract",
                      "phase_0", "phase_1", "phase_2", "phase_3",
                      "phase_4", "phase_5", "provisional_ledger",
                      "merged_intake_extraction"],
         "message": "core sections read"})
    for name in ("query_intake", "round_log", "extract_page",
                 "provisional_ledger"):
        add({"type": "event", "kind": "script", "script": name,
             "message": f"{name} ran"})
    for i in range(12):
        at = stamp()
        add({"type": "query", "query": f"logo types {i}",
             "kind": "chart" if i % 2 else "text", "words": 3,
             "category": "letterform" if i % 2 else "emblem",
             "results": 9, "executed_at": at,
             "intake_gate": "passed",
             "source": "hook_recorder", "sig": "sig-fixture"})
    for i in range(9):
        add({"type": "page", "url": f"https://example.invalid/{i}",
             "status": "opened", "method": "extract_page",
             "category": "letterform" if i % 2 else "emblem"})
    add({"type": "page", "url": "https://example.invalid/x",
         "status": "blocked"})
    for i in range(3):
        add({"type": "event", "kind": "provisional",
             "message": f"claim {i}"})
    add({"type": "event", "kind": "decision",
         "message": "depth=1 injected attribute"})
    return entries


def round_log_artifact(name, entries):
    return write_artifact(
        name, "\n".join(json.dumps(e) for e in entries))


ROUND_LOG = round_log_artifact("round-log.jsonl", round_log_entries())
SHORT_ROUND_LOG = write_artifact("round-log-short.jsonl", "\n".join(
    [json.dumps({"type": "query", "query": "logo types",
                 "kind": "text"}) for _ in range(3)]
    + [json.dumps({"type": "page", "status": "opened"})
       for _ in range(2)]))
HOMEWORK = write_artifact("design-type-homework.md",
                          "letterform abstract emblem specimens")
JUDGE_PACKET = write_artifact("judge-packet.json", {
    "criteria": ["reads at 16px", "distinct in field"],
    "candidates": [{"candidate": "A"}, {"candidate": "B"}]})
LEAKY_PACKET = write_artifact("judge-packet-leaky.json", {
    "criteria": ["reads at 16px"],
    "candidates": [{"candidate": "A", "rationale": "our favourite",
                    "prior_score": 9},
                   {"candidate": "B"}]})
CHECKER_ARTIFACTS = {
    name: write_artifact(f"checker-{name}.json",
                         {"tool": "checkers.py", "result": "pass"})
    for name in ("contrast", "cvd", "construction")}
REBUILD_A = write_artifact("candidate-a-rebuild.svg",
                           "<svg><text>typeset</text></svg>")
MICRO = {c: write_artifact(f"candidate-{c.lower()}-micro-16.svg",
                           "<svg><rect width='16'/></svg>")
         for c in ("A", "B")}
ONE_COLOUR = {c: write_artifact(f"candidate-{c.lower()}-one-colour.svg",
                                "<svg><rect fill='#111111'/></svg>")
              for c in ("A", "B")}
JUDGE_VERDICT_FILE = write_artifact("judge-verdict.json", {
    "judge": "GuardSeat", "verdict": "A", "ranking": ["A", "B"],
    "candidate_sha256": {"A": SVG_A["sha256"],
                         "B": SVG_B["sha256"]}})
PRESENT_RECEIPT = write_artifact("present-receipt.json", {
    "decision": "select-finalist", "validator_version": "0.34.0",
    "generated_by": "present.py",
    "sheet": {"path": "visual-pick-sheet.md",
              "sha256": "PLACEHOLDER"},
    "candidates": {"A": SVG_A["sha256"], "B": SVG_B["sha256"]},
    "evidence_log_sha256": SHA, "open_flags": []})
COLD_READ_FILE = write_artifact("type-fit-cold-read.json", {
    "reader": "ColdReader", "context": "fresh_context",
    "unprimed": True, "result": "pass"})
VISUAL_SHEET = write_artifact(
    "visual-pick-sheet.md",
    "A ribbon at 64px 32px 16px and one-colour; "
    "B arch at 64px 32px 16px and one-colour")


PRESENT_RECEIPT = write_artifact("present-receipt.json", {
    "decision": "select-finalist", "validator_version": "0.34.0",
    "generated_by": "present.py",
    "sheet": {"path": VISUAL_SHEET["path"],
              "sha256": VISUAL_SHEET["sha256"]},
    "candidates": {"A": SVG_A["sha256"], "B": SVG_B["sha256"]},
    "evidence_log_sha256": SHA, "open_flags": []})


def visual_sheet(decision):
    return {"kind": "visual_pick_sheet", "decision": decision,
            "artifact": VISUAL_SHEET,
            "candidates": [
                {"label": "A", "sizes_px": [64, 32, 16],
                 "one_colour": True},
                {"label": "B", "sizes_px": [64, 32, 16],
                 "one_colour": True}]}


def checker_event(name, palette=PALETTE):
    ratio = contrast_ratio if name == "contrast" else cvd_ratio
    pairs = [{"fg": fg, "bg": bg,
              "value": round(ratio(palette[fg], palette[bg]), 2)}
             for fg, bg in itertools.combinations(palette, 2)]
    return {"kind": "checker", "name": name, "tool": "checkers.py",
            "artifact": CHECKER_ARTIFACTS[name], "result": "pass",
            "candidates": ["A", "B"],
            "value": min(pair["value"] for pair in pairs),
            "pairs": pairs}


def picker(decision, options=None):
    return {"kind": "decision_picker", "presentation": "host_picker",
            "decision": decision, "title": decision,
            "status_line": "full run, not provisional",
            "provisional_visible": False, "tap_reply": True,
            "picker_used": True, "native_picker": True,
            "image_options": True,
            "options": options or [
                {"candidate": "A", "label": "A - ribbon",
                 "tradeoff": "distinct, harder at 16px",
                 "recommended": True},
                {"candidate": "B", "label": "B - arch",
                 "tradeoff": "safe, closer to field",
                 "recommended": False}]}


def full_events():
    raw = [
        {"kind": "spec_attestation", "spec_version": "0.18",
         "spec_sha256": SHA,
         "spec_bytes_read": 57800, "spec_total_bytes": 57800,
         "spec_sections": ["consumer entrypoint", "gates",
                           "v0.18 amendment"],
         "modules": [{"name": "09-consumer-layer.md",
                      "sha256": SHA, "bytes_read": 12000,
                      "total_bytes": 12000,
                      "sections": ["ledger", "v0.18"]}],
         "knowledge_packs": [{"name": "packs/icon-rules.md",
                              "sha256": SHA, "bytes_read": 3000,
                              "total_bytes": 3000,
                              "sections": ["icon rules"]}],
         "checkers_tools": [{"name": "gate_validator.py",
                             "sha256": SHA, "bytes_read": 90000,
                             "total_bytes": 90000,
                             "sections": ["validate"]}]},
        {"kind": "preflight", "capabilities": {
            "subagents": True, "search": True, "ai_hero": True,
            "network": True, "tools": True, "human_approver": True,
            "native_picker": True, "image_options": True,
            "enforcement_hooks": True}},
        {"kind": "handoff", "approved": True},
    ]

    def gate(g):
        return {"kind": "gate", "gate": g, "status": "pass",
                "artifact": {"path": f"artifacts/{g}.md", "sha256": SHA}}

    def run(g):
        return {"kind": "validator_run", "through": g, "result": "pass"}

    def artifact(kind, **extra):
        return dict({"kind": kind,
                     "artifact": {"path": f"artifacts/{kind}.md",
                                  "sha256": SHA}}, **extra)

    treatment = {"redraw": True, "wordmark": True, "tier": "hero"}
    raw += [gate("G0"), run("G0"),
            {"kind": "search_diagnostic", "artifact": DIAGNOSTIC,
             "round_log": ROUND_LOG,
             "searchunsearchable_used": True, "searches": 12,
             "pages_opened": 9, "stuffed_queries_rejected": 0,
             "provisional_claims": 3},
            gate("G1"), run("G1"), gate("G2"), run("G2"),
            picker("brief-signoff"),
            artifact("brief_signoff", signed_by="Hassan",
                     scope_tokens=["brief"],
                     approval={"source": "user_prompt_submit",
                               "clear_yes": True,
                               "prompt_sha256": "b" * 64,
                               "prompt_ts":
                               "2026-12-23T08:10:30+02:00"}),
            gate("G3"), run("G3"),
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "good"},
            artifact("moodboard"),
            visual_sheet("direction"),
            picker("direction"),
            {"kind": "design_type_room",
             "sealing_level": "fresh_context",
             "types_considered": ["letterform", "abstract", "emblem"],
             "chosen_type": "letterform", "artifact": HOMEWORK},
            gate("G4"), run("G4"),
            {"kind": "palette", "artifact": PALETTE_ARTIFACT},
            gate("G5"), run("G5"),
            {"kind": "construction_record", "candidate": "A",
             "artifact": SVG_A},
            {"kind": "construction_record", "candidate": "B",
             "artifact": SVG_B},
            gate("G6"), run("G6"),
            checker_event("contrast"), checker_event("cvd"),
            {"kind": "checker", "name": "construction",
             "tool": "checkers.py",
             "artifact": CHECKER_ARTIFACTS["construction"],
             "result": "pass", "candidates": ["A", "B"]},
            {"kind": "comparison", "candidates": [
                {"candidate": "A", "treatment": dict(treatment),
                 "design_type": "letterform", "artifact": SVG_A,
                 "lettering_source": "typeset",
                 "micro_artifact": dict(MICRO["A"], px=16),
                 "one_colour_artifact": ONE_COLOUR["A"]},
                {"candidate": "B", "treatment": dict(treatment),
                 "design_type": "letterform", "artifact": SVG_B,
                 "lettering_source": "typeset",
                 "micro_artifact": dict(MICRO["B"], px=16),
                 "one_colour_artifact": ONE_COLOUR["B"]}]},
            {"kind": "judge_packet", "judge": "GuardSeat",
             "sealing_level": "fresh_context",
             "blind": True, "artifact": JUDGE_PACKET},
            {"kind": "judge_verdict", "judge": "GuardSeat",
             "packet_sha256": JUDGE_PACKET["sha256"],
             "verdict_artifact": JUDGE_VERDICT_FILE,
             "blind": True, "ranking": ["A", "B"]},
            {"kind": "type_fit_cold_read", "reader": "ColdReader",
             "sealing_level": "fresh_context", "result": "pass",
             "verdict_artifact": COLD_READ_FILE, "blind": True},
            visual_sheet("select-finalist"),
            {"kind": "present_receipt",
             "decision": "select-finalist",
             "artifact": PRESENT_RECEIPT},
            picker("select-finalist"),
            {"kind": "selection", "candidate": "A",
             "selected_by": "Hassan", "decision": "select-finalist",
             "approval": {"source": "user_prompt_submit",
                          "clear_yes": True,
                          "prompt_sha256": "c" * 64,
                          "prompt_ts":
                          "2026-12-23T08:37:30+02:00"}},
            {"kind": "size_proof", "px": 16,
             "artifact": {"path": "proof/16.png", "sha256": SHA}},
            {"kind": "size_proof", "px": 32,
             "artifact": {"path": "proof/32.png", "sha256": SHA}},
            {"kind": "font", "family": "Noto Sans", "licence": "OFL-1.1",
             "source": "fonts.google.com"},
            {"kind": "disclosure", "skipped": [], "degraded": [],
             "picker_used": True, "native_picker": True,
             "diagnostic_status": "provisional",
             "batch_written": False, "provisional": False,
             "reported_counts": {"searches": 12, "pages_opened": 9,
                                 "candidates": 2,
                                 "gates_passed": 7}},
            {"kind": "package", "kit": True},
    ]
    return restamp(raw)


def _bind_pass(events, index, only_existing=False):
    event = events[index]
    if event.get("kind") == "gate" and event.get("status") == "pass":
        if only_existing and "evidence_sha256" not in event:
            return
        event["validator_version"] = VALIDATOR_VERSION
        event["evidence_sha256"] = evidence_sha256(events[:index])
    elif event.get("kind") == "validator_run" and \
            event.get("result") == "pass":
        if only_existing and "evidence_sha256" not in event:
            return
        gate_at = next((i for i, e in enumerate(events[:index])
                        if e.get("kind") == "gate"
                        and e.get("gate") == event.get("through")
                        and e.get("status") == "pass"), None)
        if gate_at is None:
            return
        event["validator_version"] = VALIDATOR_VERSION
        event["evidence_sha256"] = evidence_sha256(
            events[:gate_at + 1])


def restamp(events):
    prev = ""
    for i, event in enumerate(events):
        event["seq"] = i + 1
        event.setdefault("invocation_id", f"inv-{i + 1}")
        event["ts"] = f"2026-12-23T08:{i:02d}:00+02:00"
        _bind_pass(events, i)
        event.pop("hash", None)
        event["hash"] = event_hash(event, prev)
        prev = event["hash"]
    return events


def rechain(events):
    prev = ""
    for i, event in enumerate(events):
        _bind_pass(events, i, only_existing=True)
        event.pop("hash", None)
        event["hash"] = event_hash(event, prev)
        prev = event["hash"]
    return events


def find(events, kind, **match):
    return next(e for e in events if e["kind"] == kind
                and all(e.get(k) == v for k, v in match.items()))


class GateValidatorTest(unittest.TestCase):
    def test_full_run_passes(self):
        self.assertEqual(validate(full_events()), [])

    def test_low_contrast_claim_blocks(self):
        events = full_events()
        find(events, "checker", name="contrast")["value"] = 2.8
        self.assertTrue(any("contrast" in p
                            for p in validate(rechain(events))))

    def test_degraded_host_kit_blocked(self):
        events = full_events()
        events[1]["capabilities"]["ai_hero"] = False
        self.assertTrue(any("ai_hero" in p
                            for p in validate(rechain(events))))

    def test_missing_disclosure_blocks(self):
        events = [e for e in full_events() if e["kind"] != "disclosure"]
        self.assertTrue(any("disclosure" in p
                            for p in validate(restamp(events))))

    def test_provisional_handoff_no_kit(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        self.assertTrue(any("handoff" in p
                            for p in validate(rechain(events))))

    def test_degraded_gate_note_does_not_count(self):
        events = full_events()
        find(events, "gate", gate="G5")["status"] = "degraded"
        self.assertTrue(any("G5" in p for p in validate(rechain(events))))

    def test_gate_without_artifact_blocks(self):
        events = full_events()
        find(events, "gate", gate="G1").pop("artifact")
        self.assertTrue(any("artifact" in p
                            for p in validate(rechain(events))))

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
                            for p in validate(restamp(events))))

    def test_unnamed_font_licence_blocks(self):
        events = full_events()
        find(events, "font").pop("licence")
        self.assertTrue(any("licence" in p
                            for p in validate(rechain(events))))

    def test_missing_16px_proof_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "size_proof" and e["px"] == 16)]
        self.assertTrue(any("16px" in p
                            for p in validate(restamp(events))))

    def test_broken_hash_chain_blocks_kit(self):
        events = full_events()
        find(events, "gate", gate="G0")["artifact"]["path"] = "tampered.md"
        self.assertTrue(any("hash chain" in p for p in validate(events)))

    def test_provisional_without_acceptance_blocks(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        problems = validate(rechain(events))
        self.assertTrue(any("not permission" in p for p in problems))
        self.assertTrue(any("provisional_handoff" in p for p in problems))

    def test_provisional_acceptance_exact_scope_clears_stop(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope_tokens": ["provisional_handoff",
                                           "concept_exploration"]})
        problems = validate(restamp(events))
        self.assertFalse(any("not permission" in p for p in problems))
        self.assertTrue(any("kit packaging blocked" in p
                            for p in problems))

    def test_self_granted_provisional_blocks(self):
        events = full_events()
        events[1]["capabilities"]["search"] = False
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "consumer",
                          "scope_tokens": ["degraded:search"]})
        self.assertTrue(any("self-grant" in p
                            for p in validate(restamp(events))))

    def test_brief_acceptance_does_not_cover_degraded(self):
        events = full_events()
        events[1]["capabilities"]["subagents"] = False
        events[1]["capabilities"]["search"] = False
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope": "Accepted the brief",
                          "scope_tokens": ["brief"]})
        problems = validate(restamp(events))
        self.assertTrue(any("scope stretched" in p for p in problems))
        self.assertTrue(any("degraded:subagents" in p for p in problems))

    def test_free_text_scope_alone_blocks(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope": "concept exploration only"})
        self.assertTrue(any("exact scope_tokens" in p
                            for p in validate(restamp(events))))

    def test_missing_brief_signoff_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "brief_signoff"]
        self.assertTrue(any("brief sign-off" in p
                            for p in validate(restamp(events))))

    def test_missing_moodboard_palette_construction_block(self):
        for kind in ("moodboard", "palette", "construction_record"):
            events = [e for e in full_events() if e["kind"] != kind]
            self.assertTrue(any(kind in p
                                for p in validate(restamp(events))), kind)

    def test_contrast_without_pairs_blocks(self):
        events = full_events()
        find(events, "checker", name="contrast").pop("pairs")
        self.assertTrue(any("all-pairs" in p
                            for p in validate(rechain(events))))

    def test_contrast_false_pass_claim_blocks(self):
        events = full_events()
        find(events, "checker", name="contrast")["value"] = 4.5
        self.assertTrue(any("false pass" in p
                            for p in validate(rechain(events))))

    def test_omitted_pair_blocks(self):
        events = full_events()
        checker = find(events, "checker", name="contrast")
        checker["pairs"] = [p for p in checker["pairs"]
                            if {p["fg"], p["bg"]} != {"accent", "ground"}]
        problems = validate(rechain(events))
        self.assertTrue(any("omitted" in p for p in problems))

    def test_separate_pair_list_blocks(self):
        events = full_events()
        find(events, "disclosure")["light_shadow_pairs"] = [
            {"fg": "yellow", "bg": "bone", "value": 1.2}]
        problems = validate(rechain(events))
        self.assertTrue(any("separate pair list" in p for p in problems))

    def test_split_checker_events_block(self):
        events = full_events()
        events.append(dict(find(events, "checker", name="cvd")))
        problems = validate(restamp(events))
        self.assertTrue(any("split" in p for p in problems))

    def test_hand_filled_pair_value_blocks(self):
        events = full_events()
        checker = find(events, "checker", name="cvd")
        checker["pairs"][0]["value"] += 0.5
        problems = validate(rechain(events))
        self.assertTrue(any("recomputed" in p and "hand-filled" in p
                            for p in problems))

    def test_low_recomputed_pair_blocks_despite_dark_line(self):
        palette = {"ink": "#111111", "yellow": "#f2c200",
                   "bone": "#f5efe0"}
        events = full_events()
        find(events, "palette")["artifact"] = write_artifact(
            "palette-bakery.json", {"colours": [
                {"name": n, "hex": h} for n, h in palette.items()]})
        bakery_svg = svg_artifact("candidate-bakery.svg", palette)
        for e in events:
            if e["kind"] in ("construction_record",):
                e["artifact"] = bakery_svg
            if e["kind"] == "comparison":
                for entry in e["candidates"]:
                    entry["artifact"] = bakery_svg
            if e["kind"] == "checker":
                e.update(checker_event(e["name"], palette))
        checker = find(events, "checker", name="contrast")
        for pair in checker["pairs"]:
            if {pair["fg"], pair["bg"]} == {"yellow", "bone"}:
                pair["separated_by_dark_line"] = True
        problems = validate(rechain(events))
        self.assertTrue(any("yellow" in p and "below 3.0" in p
                            for p in problems))
        self.assertTrue(any(p.startswith("checker cvd")
                            and "below 3.0" in p for p in problems))

    def test_palette_artifact_contents_checked(self):
        events = full_events()
        find(events, "palette")["artifact"] = {
            "path": str(FIXTURE / "does-not-exist.json"), "sha256": SHA}
        problems = validate(rechain(events))
        self.assertTrue(any("cannot be opened" in p for p in problems))

    def test_batched_gate_timestamps_block(self):
        events = full_events()
        g4 = find(events, "gate", gate="G4")
        find(events, "gate", gate="G5")["ts"] = g4["ts"]
        problems = validate(rechain(events))
        self.assertTrue(any("strictly increasing" in p
                            or "not after" in p for p in problems))

    def test_missing_validator_run_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "validator_run"
                          and e["through"] == "G4")]
        problems = validate(restamp(events))
        self.assertTrue(any("validator --through G4" in p
                            for p in problems))

    def test_unequal_fidelity_comparison_blocks(self):
        events = full_events()
        comparison = find(events, "comparison")
        comparison["candidates"][1]["treatment"] = {
            "redraw": True, "wordmark": True, "tier": "hero"}
        comparison["candidates"][0]["treatment"] = {
            "redraw": False, "wordmark": True, "tier": "colour-fix"}
        problems = validate(rechain(events))
        self.assertTrue(any("unequal fidelity" in p for p in problems))

    def test_missing_search_diagnostic_blocks_claim(self):
        events = [e for e in full_events()
                  if e["kind"] != "search_diagnostic"]
        problems = validate(restamp(events))
        self.assertTrue(any("search_diagnostic" in p for p in problems))

    def test_zero_search_diagnostic_blocks(self):
        events = full_events()
        diagnostic = find(events, "search_diagnostic")
        diagnostic["artifact"] = ZERO_DIAGNOSTIC
        for field in ("searches", "pages_opened",
                      "stuffed_queries_rejected", "provisional_claims"):
            diagnostic[field] = 0
        problems = validate(rechain(events))
        self.assertTrue(any("never run" in p for p in problems))

    def test_web_search_substitution_blocks(self):
        events = full_events()
        events.insert(5, {"kind": "search", "method": "web_search"})
        problems = validate(restamp(events))
        self.assertTrue(any("substituted" in p for p in problems))

    def test_claimed_loaded_before_diagnostic_blocks(self):
        events = full_events()
        events.insert(3, {"kind": "note",
                          "searchunsearchable_loaded": True})
        problems = validate(restamp(events))
        self.assertTrue(any("claimed loaded before" in p
                            for p in problems))

    def test_picker_contract_blocks(self):
        events = full_events()
        picker = find(events, "decision_picker")
        picker["presentation"] = "chat_text"
        picker["options"][0].pop("tradeoff")
        picker["options"][1]["recommended"] = True
        problems = validate(rechain(events))
        self.assertTrue(any("numbered_list" in p for p in problems))
        self.assertTrue(any("trade-off" in p for p in problems))
        self.assertTrue(any("exactly one recommended" in p
                            for p in problems))

    def test_picker_provisional_must_be_visible(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope_tokens": ["provisional_handoff"]})
        problems = validate(restamp(events))
        self.assertTrue(any("provisional state on the picker" in p
                            for p in problems))

    def test_orchestrator_selection_blocks(self):
        events = full_events()
        find(events, "selection")["selected_by"] = "orchestrator"
        problems = validate(rechain(events))
        self.assertTrue(any("named Approver" in p for p in problems))

    def test_mid_run_through_g2_passes_early(self):
        events = full_events()
        cut = next(i for i, e in enumerate(events)
                   if e["kind"] == "gate" and e["gate"] == "G2")
        self.assertEqual(
            validate(restamp(events[:cut + 1]), through="G2"), [])

    def test_mid_run_through_g5_without_g4_validator_run_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "validator_run"
                          and e["through"] == "G4")]
        cut = next(i for i, e in enumerate(events)
                   if e["kind"] == "gate" and e["gate"] == "G5")
        problems = validate(restamp(events[:cut + 1]), through="G5")
        self.assertTrue(any("validator --through G4" in p
                            for p in problems))

    def test_mid_run_through_g3_without_signoff_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "brief_signoff"]
        problems = validate(restamp(events), through="G3")
        self.assertTrue(any("brief sign-off" in p for p in problems))


    def _with_depth(self, depth_events):
        events = [e for e in full_events()
                  if e["kind"] != "generation_depth"]
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "moodboard")
        return restamp(events[:at] + depth_events + events[at:])

    def test_generation_must_start_at_depth_4(self):
        for depth in (2, 6, 8):
            events = self._with_depth([
                {"kind": "generation_depth", "depth": depth,
                 "idea_quality": "good"}])
            self.assertTrue(
                any("depth" in p for p in validate(events)), depth)

    def test_missing_generation_depth_blocks(self):
        events = self._with_depth([])
        self.assertTrue(any("generation_depth" in p
                            for p in validate(events)))

    def test_weak_at_depth_4_without_escalation_blocks(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"}])
        self.assertTrue(any("escalat" in p for p in validate(events)))
        self.assertTrue(any("escalat" in p
                            for p in validate(events, through="G4")))

    def test_weak_at_depth_4_escalating_to_8_passes(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"},
            {"kind": "generation_depth", "depth": 8,
             "idea_quality": "good"}])
        self.assertEqual(validate(events), [])

    def test_no_good_after_8_without_disclosure_blocks(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"},
            {"kind": "generation_depth", "depth": 8,
             "idea_quality": "none_good"}])
        self.assertTrue(any("disclosure" in p
                            for p in validate(events)))

    def test_beyond_8_without_permission_blocks(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"},
            {"kind": "generation_depth", "depth": 8,
             "idea_quality": "none_good"},
            {"kind": "depth_disclosure", "depth": 8,
             "idea_quality": "none_good",
             "disclosed_to": "Hassan"},
            {"kind": "generation_depth", "depth": 12,
             "idea_quality": "good"}])
        self.assertTrue(any("permission" in p
                            for p in validate(events)))

    def test_beyond_8_self_granted_permission_blocks(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"},
            {"kind": "generation_depth", "depth": 8,
             "idea_quality": "none_good"},
            {"kind": "depth_disclosure", "depth": 8,
             "idea_quality": "none_good",
             "disclosed_to": "Hassan"},
            picker("beyond-depth-8"),
            {"kind": "depth_permission", "granted_by": "consumer",
             "scope_tokens": ["beyond_depth_8"]},
            {"kind": "generation_depth", "depth": 12,
             "idea_quality": "good"}])
        self.assertTrue(any("self-grant" in p
                            for p in validate(events)))

    def test_beyond_8_with_disclosure_and_permission_passes(self):
        events = self._with_depth([
            {"kind": "generation_depth", "depth": 4,
             "idea_quality": "weak"},
            {"kind": "generation_depth", "depth": 8,
             "idea_quality": "none_good"},
            {"kind": "depth_disclosure", "depth": 8,
             "idea_quality": "none_good",
             "disclosed_to": "Hassan"},
            picker("beyond-depth-8"),
            {"kind": "depth_permission", "granted_by": "Hassan",
             "scope_tokens": ["beyond_depth_8"]},
            {"kind": "generation_depth", "depth": 12,
             "idea_quality": "good"}])
        self.assertEqual(validate(events), [])


    def test_diagnostic_without_round_log_blocks(self):
        events = full_events()
        find(events, "search_diagnostic").pop("round_log")
        self.assertTrue(any("round_log" in p
                            for p in validate(rechain(events))))

    def test_hand_filled_counts_vs_round_log_block(self):
        events = full_events()
        find(events, "search_diagnostic")["round_log"] = SHORT_ROUND_LOG
        self.assertTrue(any("round_log computed" in p
                            for p in validate(rechain(events))))

    def test_missing_judge_packet_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] not in ("judge_packet", "judge_verdict")]
        self.assertTrue(any("judge_packet" in p
                            for p in validate(restamp(events))))

    def test_leaky_judge_packet_blocks(self):
        events = full_events()
        packet = find(events, "judge_packet")
        packet["artifact"] = LEAKY_PACKET
        find(events, "judge_verdict")["packet_sha256"] = \
            LEAKY_PACKET["sha256"]
        self.assertTrue(any("leaks stripped" in p
                            for p in validate(rechain(events))))

    def test_verdict_unbound_to_packet_blocks(self):
        events = full_events()
        find(events, "judge_verdict")["packet_sha256"] = SHA
        self.assertTrue(any("packet_sha256" in p
                            for p in validate(rechain(events))))

    def test_missing_design_type_room_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "design_type_room"]
        self.assertTrue(any("design_type_room" in p
                            for p in validate(restamp(events))))

    def test_cross_type_finalist_allowed(self):
        events = full_events()
        find(events, "comparison")["candidates"][1]["design_type"] = \
            "abstract"
        problems = validate(events, base_dir=str(FIXTURE))
        self.assertFalse(any("design_type" in p for p in problems),
                         problems)

    def test_unconsidered_design_type_blocks(self):
        events = full_events()
        find(events, "comparison")["candidates"][1]["design_type"] = \
            "pictorial"
        self.assertTrue(any("design_type" in p
                            for p in validate(
                                events, base_dir=str(FIXTURE))))

    def test_two_types_without_constraint_blocks(self):
        events = full_events()
        find(events, "design_type_room")["types_considered"] = \
            ["letterform", "abstract"]
        self.assertTrue(any("fewer than 3" in p
                            for p in validate(rechain(events))))

    def test_missing_type_fit_cold_read_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "type_fit_cold_read"]
        self.assertTrue(any("type_fit_cold_read" in p
                            for p in validate(restamp(events))))

    # --- v0.15 evidence gate ---

    def test_ai_lettering_without_rebuild_blocks(self):
        events = full_events()
        entry = find(events, "comparison")["candidates"][0]
        entry["lettering_source"] = "ai_generated"
        entry["ai_arabic"] = True
        problems = validate(rechain(events))
        self.assertTrue(any("AI-generated lettering" in p
                            and "exploration only" in p
                            for p in problems), problems)

    def test_ai_lettering_with_deterministic_rebuild_passes(self):
        events = full_events()
        entry = find(events, "comparison")["candidates"][0]
        entry["lettering_source"] = "ai_generated"
        entry["deterministic_rebuild"] = REBUILD_A
        entry["rebuild_method"] = "typeset_licensed_font"
        self.assertEqual(validate(rechain(events)), [])

    def test_undeclared_lettering_source_blocks(self):
        events = full_events()
        find(events, "comparison")["candidates"][1].pop(
            "lettering_source")
        self.assertTrue(any("lettering_source" in p
                            for p in validate(rechain(events))))

    def test_hand_computed_checker_alone_blocks(self):
        events = full_events()
        checker = find(events, "checker", name="contrast")
        for field in ("tool", "artifact", "result"):
            checker.pop(field)
        problems = validate(rechain(events))
        self.assertTrue(any("hand-computed values alone block" in p
                            for p in problems), problems)

    def test_missing_construction_checker_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "checker"
                          and e["name"] == "construction")]
        self.assertTrue(any("checker construction missing" in p
                            for p in validate(restamp(events))))

    def test_provisional_checker_skip_blocks_kit_only(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "checker"
                          and e["name"] == "construction")]
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "comparison")
        events.insert(at, {"kind": "checker_skip",
                           "tool": "construction",
                           "reason": "construction tool unavailable",
                           "provisional": True,
                           "accepted_by": "Hassan"})
        problems = validate(restamp(events))
        self.assertFalse(any("checker construction missing" in p
                             for p in problems), problems)
        self.assertTrue(any("kit packaging blocked: checker "
                            "construction skipped provisionally" in p
                            for p in problems), problems)

    def test_checker_skip_without_reason_or_approver_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "checker"
                          and e["name"] == "cvd")]
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "comparison")
        events.insert(at, {"kind": "checker_skip", "tool": "cvd",
                           "provisional": True,
                           "accepted_by": "consumer"})
        problems = validate(restamp(events))
        self.assertTrue(any("checker_skip cvd without a reason" in p
                            for p in problems), problems)
        self.assertTrue(any("without Approver acceptance" in p
                            for p in problems), problems)

    def test_correction_superseding_retained_failure_passes(self):
        events = full_events()
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "gate" and e["gate"] == "G1")
        events.insert(at, {"kind": "gate", "gate": "G1",
                           "status": "fail"})
        events.insert(at + 1, {"kind": "correction",
                               "supersedes_seq": 0,
                               "reason": "G1 failed on missing "
                                         "artifact, then passed"})
        restamp(events)
        events[at + 1]["supersedes_seq"] = events[at]["seq"]
        self.assertEqual(validate(rechain(events)), [])

    def test_correction_of_missing_seq_blocks(self):
        events = full_events()
        events.append({"kind": "correction", "supersedes_seq": 999,
                       "reason": "rewriting history"})
        problems = validate(restamp(events))
        self.assertTrue(any("supersedes_seq does not name" in p
                            for p in problems), problems)

    def test_deleted_event_seq_gap_blocks(self):
        events = full_events()
        del events[5]
        problems = validate(rechain(events))
        self.assertTrue(any("seq has a gap" in p
                            and "append-only" in p
                            for p in problems), problems)

    def test_same_second_gates_distinct_invocations_pass(self):
        events = full_events()
        g4 = next(i for i, e in enumerate(events)
                  if e["kind"] == "gate" and e["gate"] == "G4")
        g5 = next(i for i, e in enumerate(events)
                  if e["kind"] == "gate" and e["gate"] == "G5")
        minute = events[g4]["ts"][14:16]
        for offset, i in enumerate(range(g4, g5 + 1)):
            events[i]["ts"] = \
                f"2026-12-23T08:{minute}:00.{100 + offset * 100:03d}+02:00"
        self.assertEqual(validate(rechain(events)), [])

    def test_inherited_context_blind_claim_blocks(self):
        events = full_events()
        packet = find(events, "judge_packet")
        packet["sealing_level"] = "inherited_context"
        problems = validate(rechain(events))
        self.assertTrue(any("claims blind" in p
                            and "not blind" in p
                            for p in problems), problems)

    def test_inherited_context_disclosed_not_blind_passes(self):
        events = full_events()
        packet = find(events, "judge_packet")
        packet["sealing_level"] = "inherited_context"
        packet["blind"] = False
        packet["not_blind_disclosed"] = True
        find(events, "judge_verdict")["blind"] = False
        self.assertEqual(validate(rechain(events)), [])

    def test_missing_sealing_level_blocks(self):
        events = full_events()
        find(events, "design_type_room").pop("sealing_level")
        self.assertTrue(any("without sealing_level" in p
                            for p in validate(rechain(events))))

    def test_missing_micro_proof_blocks_before_selection(self):
        events = full_events()
        find(events, "comparison")["candidates"][1].pop(
            "micro_artifact")
        problems = validate(rechain(events))
        self.assertTrue(any("candidate B without a micro" in p
                            for p in problems), problems)

    def test_missing_one_colour_proof_blocks(self):
        events = full_events()
        find(events, "comparison")["candidates"][0].pop(
            "one_colour_artifact")
        problems = validate(rechain(events))
        self.assertTrue(any("candidate A without a one-colour" in p
                            for p in problems), problems)

    def test_plain_text_picker_blocks_when_native_supported(self):
        events = full_events()
        finalist = find(events, "decision_picker",
                        decision="select-finalist")
        finalist["presentation"] = "plain_text"
        finalist["fallback_reason"] = "typed in chat"
        problems = validate(rechain(events))
        self.assertTrue(any("rich picker is mandatory" in p
                            for p in problems), problems)

    def test_named_fallback_picker_passes_without_native(self):
        events = full_events()
        events[1]["capabilities"]["native_picker"] = False
        events[1]["capabilities"]["image_options"] = False
        for event in events:
            if event["kind"] == "decision_picker":
                event["presentation"] = "numbered_list"
                event["fallback_reason"] = \
                    "host has no native picker"
                event["image_options"] = False
                event["image_fallback_reason"] = \
                    "host picker has no image options; sheet first"
                event["tap_reply"] = False
                event["native_picker"] = False
        find(events, "disclosure")["native_picker"] = False
        self.assertEqual(validate(rechain(events)), [])

    def test_picker_without_title_status_or_tap_blocks(self):
        events = full_events()
        finalist = find(events, "decision_picker",
                        decision="select-finalist")
        finalist.pop("title")
        finalist.pop("status_line")
        finalist["tap_reply"] = False
        problems = validate(rechain(events))
        self.assertTrue(any("without a title" in p
                            for p in problems), problems)
        self.assertTrue(any("without a status_line" in p
                            for p in problems), problems)
        self.assertTrue(any("without tap reply" in p
                            for p in problems), problems)

    def test_missing_direction_picker_blocks(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "decision_picker"
                          and e["decision"] == "direction")]
        problems = validate(restamp(events))
        self.assertTrue(any("direction decision_picker" in p
                            for p in problems), problems)

    def test_provisional_acceptance_without_picker_blocks(self):
        events = full_events()
        events[2] = dict(events[2], approved=False, provisional=True)
        events.insert(3, {"kind": "provisional_acceptance",
                          "accepted_by": "Hassan",
                          "scope_tokens": ["provisional_handoff"]})
        problems = validate(restamp(events))
        self.assertTrue(any("provisional acceptance recorded "
                            "without a preceding decision_picker" in p
                            for p in problems), problems)


    def _with_round_log(self, name, entries):
        events = full_events()
        find(events, "search_diagnostic")["round_log"] = \
            round_log_artifact(name, entries)
        return validate(rechain(events))

    def test_query_without_execution_evidence_blocks(self):
        entries = round_log_entries()
        for entry in entries:
            if entry["type"] == "query":
                entry.pop("results")
                entry.pop("executed_at")
                break
        problems = self._with_round_log("round-log-unexecuted.jsonl",
                                        entries)
        self.assertTrue(any("execution evidence" in p
                            for p in problems))

    def test_asserted_depth_above_computed_blocks(self):
        entries = round_log_entries()
        for entry in entries:
            entry["depth"] = 4
        problems = self._with_round_log("round-log-depth4.jsonl",
                                        entries)
        self.assertTrue(any("computed depth" in p for p in problems))

    def test_batch_written_queries_block(self):
        # 2.3.6: six queries inside one second is batch-written,
        # however honest the single round invocation_id looks.
        entries = round_log_entries()
        queries = [e for e in entries if e["type"] == "query"]
        for offset, entry in enumerate(queries[:6]):
            entry["at"] = \
                f"2026-12-23T10:00:10.{offset * 100:03d}+00:00"
        problems = self._with_round_log("round-log-batched.jsonl",
                                        entries)
        self.assertTrue(any("batch_written" in p
                            for p in problems), problems)

    def test_single_round_invocation_many_queries_passes(self):
        # 2.3.6 honest shape: every event shares the one
        # generated invocation_id; 12 queries sharing it is not
        # a batch (the pre-2.3.6 logo rule false-blocked this).
        entries = round_log_entries()
        self.assertEqual(
            {e["invocation_id"] for e in entries},
            {"inv-rl-round-1"})
        problems = self._with_round_log("round-log-one-inv.jsonl",
                                        entries)
        self.assertFalse(any("batch_written" in p
                             or "invocation_id_evidence" in p
                             for p in problems), problems)

    def test_mixed_invocation_ids_block(self):
        entries = round_log_entries()
        entries[-1]["invocation_id"] = "inv-other-round"
        problems = self._with_round_log("round-log-mixed-inv.jsonl",
                                        entries)
        self.assertTrue(any("invocation_id_evidence" in p
                            and "multiple" in p
                            for p in problems), problems)

    def test_uniform_spacing_dodge_blocks(self):
        entries = round_log_entries()
        queries = [e for e in entries if e["type"] == "query"]
        for offset, entry in enumerate(queries[:7]):
            entry["at"] = \
                f"2026-12-23T10:00:{10 + offset * 2:02d}+00:00"
        problems = self._with_round_log("round-log-uniform.jsonl",
                                        entries)
        self.assertTrue(any("uniform_spacing_dodge" in p
                            for p in problems), problems)

    def test_missing_required_scripts_block(self):
        entries = [e for e in round_log_entries()
                   if e.get("kind") != "script"]
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        problems = self._with_round_log("round-log-noscripts.jsonl",
                                        entries)
        self.assertTrue(any("missing_scripts" in p for p in problems))

    def _human_entries(self, presentation_mode=None):
        # Human-audience variant of the ai_consumer fixture: picker
        # presentation for the decision plus a Phase 5 summary
        # (provisional, because the fixture carries provisional
        # claims, and named provisional in the first line).
        entries = round_log_entries()
        for entry in entries:
            if entry.get("kind") == "attestation":
                entry["audience"] = "human"
        last = entries[-1]
        seq, at = last["seq"], last["at"]
        if presentation_mode:
            seq += 1
            entries.append({
                "type": "event", "kind": "presentation",
                "presentation_mode": presentation_mode,
                "message": "depth choice presented", "seq": seq,
                "invocation_id": "inv-rl-round-1", "at": at,
                "depth": 1})
        seq += 1
        entries.append({
            "type": "event", "kind": "human_summary",
            "message": "Provisional: logo types mapped.",
            "conclusions_status": "provisional",
            "next_step": "Approver picks direction",
            "seq": seq, "invocation_id": f"inv-rl-{seq}",
            "at": at, "depth": 1})
        return entries

    def test_plain_fallback_without_reason_blocks(self):
        entries = self._human_entries("plain_fallback")
        problems = self._with_round_log("round-log-plain.jsonl",
                                        entries)
        self.assertTrue(any("fallback_reason" in p for p in problems))

    def test_decision_without_presentation_blocks(self):
        entries = self._human_entries()
        problems = self._with_round_log("round-log-nopresent.jsonl",
                                        entries)
        self.assertTrue(any("presentation contract" in p
                            for p in problems))

    def test_missing_visual_pick_sheet_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "visual_pick_sheet"]
        problems = validate(restamp(events))
        self.assertTrue(any("visual_pick_sheet for direction missing"
                            in p for p in problems), problems)
        self.assertTrue(any("text wizard alone" in p
                            for p in problems), problems)

    def test_visual_sheet_after_picker_blocks(self):
        events = full_events()
        sheet_at = next(i for i, e in enumerate(events)
                        if e["kind"] == "visual_pick_sheet"
                        and e["decision"] == "direction")
        sheet = events.pop(sheet_at)
        picker_at = next(i for i, e in enumerate(events)
                         if e["kind"] == "decision_picker"
                         and e["decision"] == "direction")
        events.insert(picker_at + 1, sheet)
        problems = validate(restamp(events))
        self.assertTrue(any("presented after the picker" in p
                            for p in problems), problems)

    def test_visual_sheet_labels_must_match_picker(self):
        events = full_events()
        sheet = find(events, "visual_pick_sheet",
                     decision="select-finalist")
        sheet["candidates"][1]["label"] = "C"
        problems = validate(rechain(events))
        self.assertTrue(any("do not exactly match picker" in p
                            for p in problems), problems)

    def test_visual_sheet_sizes_and_one_colour_required(self):
        events = full_events()
        sheet = find(events, "visual_pick_sheet", decision="direction")
        sheet["candidates"][0]["sizes_px"] = [64]
        sheet["candidates"][1].pop("one_colour")
        problems = validate(rechain(events))
        self.assertTrue(any("does not declare sizes" in p
                            for p in problems), problems)
        self.assertTrue(any("without a one-colour showing" in p
                            for p in problems), problems)

    def test_visual_sheet_artifact_hash_verified(self):
        events = full_events()
        sheet = find(events, "visual_pick_sheet", decision="direction")
        sheet["artifact"] = dict(sheet["artifact"], sha256=SHA)
        problems = validate(rechain(events))
        self.assertTrue(any("visual_pick_sheet direction artifact"
                            in p for p in problems), problems)

    def test_picker_label_must_reference_seen_mark(self):
        events = full_events()
        picker_event = find(events, "decision_picker",
                            decision="select-finalist")
        picker_event["options"][0]["label"] = "ribbon (recommended)"
        problems = validate(rechain(events))
        self.assertTrue(any("does not reference a seen mark" in p
                            for p in problems), problems)

    def test_text_only_visual_picker_blocks(self):
        events = full_events()
        events[1]["capabilities"]["image_options"] = False
        picker_event = find(events, "decision_picker",
                            decision="direction")
        picker_event["image_options"] = False
        problems = validate(rechain(events))
        self.assertTrue(any("text-only picker for a visual choice"
                            in p for p in problems), problems)

    def test_image_options_required_when_host_supports(self):
        events = full_events()
        picker_event = find(events, "decision_picker",
                            decision="select-finalist")
        picker_event["image_options"] = False
        picker_event["image_fallback_reason"] = "typed instead"
        problems = validate(rechain(events))
        self.assertTrue(any("without image_options=true" in p
                            for p in problems), problems)

    def test_attestation_missing_category_blocks(self):
        events = full_events()
        find(events, "spec_attestation").pop("knowledge_packs")
        problems = validate(rechain(events))
        self.assertTrue(any("missing knowledge_packs category" in p
                            for p in problems), problems)

    def test_attestation_entry_without_hash_blocks(self):
        events = full_events()
        find(events, "spec_attestation")["modules"] = [
            {"name": "09-consumer-layer.md"}]
        problems = validate(rechain(events))
        self.assertTrue(any("without name+sha256" in p
                            for p in problems), problems)

    def test_attestation_none_with_reason_passes(self):
        events = full_events()
        attestation = find(events, "spec_attestation")
        attestation["knowledge_packs"] = {
            "none": True,
            "reason": "no pack applies to this refresh"}
        attestation["checkers_tools"] = {
            "none_reason": "no checker read before G0"}
        self.assertEqual(validate(rechain(events)), [])

    def test_attestation_empty_category_without_reason_blocks(self):
        events = full_events()
        find(events, "spec_attestation")["modules"] = []
        problems = validate(rechain(events))
        self.assertTrue(any("empty without a none-with-reason" in p
                            for p in problems), problems)

    def test_reported_counts_mismatch_blocks(self):
        events = full_events()
        find(events, "disclosure")["reported_counts"]["searches"] = 57
        problems = validate(rechain(events))
        self.assertTrue(any("does not equal validator-computed 12"
                            in p for p in problems), problems)

    def test_reported_candidate_and_gate_counts_computed(self):
        events = full_events()
        counts = find(events, "disclosure")["reported_counts"]
        counts["candidates"] = 3
        counts["gates_passed"] = 6
        problems = validate(rechain(events))
        self.assertTrue(any("reported candidates=3" in p
                            for p in problems), problems)
        self.assertTrue(any("reported gates_passed=6" in p
                            for p in problems), problems)

    def test_unknown_reported_count_blocks(self):
        events = full_events()
        find(events, "disclosure")["reported_counts"][
            "ideas_generated"] = 40
        problems = validate(rechain(events))
        self.assertTrue(any("not a validator-computed count" in p
                            for p in problems), problems)

    def test_hand_typed_count_claim_on_event_blocks(self):
        events = full_events()
        find(events, "disclosure")["pages_opened"] = 53
        problems = validate(rechain(events))
        self.assertTrue(any("reported pages_opened=53" in p
                            for p in problems), problems)


    # --- v0.18 0.1.5 fault fixes ---

    def test_inline_only_judge_verdict_blocks(self):
        events = full_events()
        find(events, "judge_verdict").pop("verdict_artifact")
        problems = validate(rechain(events))
        self.assertTrue(any("judge_verdict is inline-only" in p
                            for p in problems), problems)

    def test_verdict_absent_from_file_blocks(self):
        events = full_events()
        find(events, "judge_verdict")["verdict_artifact"] = \
            write_artifact("judge-verdict-empty.json",
                           {"judge": "GuardSeat",
                            "note": "looked at both"})
        problems = validate(rechain(events))
        self.assertTrue(any("absent from its verdict file" in p
                            for p in problems), problems)

    def test_verdict_file_hash_mismatch_blocks(self):
        events = full_events()
        verdict = find(events, "judge_verdict")
        verdict["verdict_artifact"] = dict(
            verdict["verdict_artifact"], sha256=SHA)
        problems = validate(rechain(events))
        self.assertTrue(any("judge_verdict verdict artifact" in p
                            and "do not match" in p
                            for p in problems), problems)

    def test_inline_ranking_mismatch_with_file_blocks(self):
        events = full_events()
        find(events, "judge_verdict")["ranking"] = ["B", "A"]
        problems = validate(rechain(events))
        self.assertTrue(any("inline ranking" in p
                            and "verdict file" in p
                            for p in problems), problems)

    def test_cold_read_inline_only_invented_pass_blocks(self):
        events = full_events()
        read = find(events, "type_fit_cold_read")
        read.pop("verdict_artifact")
        read["blind"] = False
        problems = validate(rechain(events))
        self.assertTrue(any("type_fit_cold_read is inline-only"
                            in p for p in problems), problems)

    def test_cold_read_file_without_reader_or_unprimed_blocks(self):
        events = full_events()
        find(events, "type_fit_cold_read")["verdict_artifact"] = \
            write_artifact("cold-read-anon.json",
                           {"result": "pass"})
        problems = validate(rechain(events))
        self.assertTrue(any("no reader identity" in p
                            for p in problems), problems)
        self.assertTrue(any("no reader context" in p
                            for p in problems), problems)
        self.assertTrue(any("no unprimed declaration" in p
                            for p in problems), problems)

    def test_cold_read_primed_reader_blocks(self):
        events = full_events()
        find(events, "type_fit_cold_read")["verdict_artifact"] = \
            write_artifact("cold-read-primed.json", {
                "reader": "ColdReader",
                "context": "inherited_context",
                "primed": True, "result": "pass"})
        problems = validate(rechain(events))
        self.assertTrue(any("reader was primed" in p
                            for p in problems), problems)

    def test_cold_read_outcome_absent_from_file_blocks(self):
        events = full_events()
        find(events, "type_fit_cold_read")["verdict_artifact"] = \
            write_artifact("cold-read-no-outcome.json", {
                "reader": "ColdReader",
                "context": "fresh_context", "unprimed": True})
        problems = validate(rechain(events))
        self.assertTrue(any("outcome absent from its verdict "
                            "file" in p for p in problems),
                        problems)

    def test_attestation_part_read_blocks(self):
        events = full_events()
        attestation = find(events, "spec_attestation")
        attestation["spec_bytes_read"] = 9000
        attestation["spec_total_bytes"] = 57800
        problems = validate(rechain(events))
        self.assertTrue(any("part-read" in p and "9000" in p
                            and "57800" in p
                            and "cannot attest as full read" in p
                            for p in problems), problems)

    def test_attestation_entry_part_read_blocks(self):
        events = full_events()
        entry = find(events, "spec_attestation")["modules"][0]
        entry["bytes_read"] = 2000
        problems = validate(rechain(events))
        self.assertTrue(any("modules" in p and "part-read" in p
                            for p in problems), problems)

    def test_attestation_partial_provisional_blocks_kit_only(self):
        events = full_events()
        attestation = find(events, "spec_attestation")
        attestation["spec_bytes_read"] = 9000
        attestation["spec_total_bytes"] = 57800
        attestation["spec_partial_read_provisional"] = True
        attestation["spec_unread_sections"] = ["v0.15", "v0.16"]
        for event in events:
            if event["kind"] == "decision_picker":
                event["provisional_visible"] = True
        find(events, "disclosure")["provisional"] = True
        problems = validate(rechain(events))
        self.assertFalse(any("part-read:" in p
                             for p in problems), problems)
        self.assertTrue(any("kit packaging blocked: SPEC "
                            "attestation is a partial read" in p
                            for p in problems), problems)

    def test_attestation_sections_missing_or_empty_blocks(self):
        events = full_events()
        attestation = find(events, "spec_attestation")
        attestation.pop("spec_sections")
        attestation["modules"][0]["sections"] = []
        problems = validate(rechain(events))
        self.assertTrue(any("SPEC SPEC.md sections missing" in p
                            for p in problems), problems)
        self.assertTrue(any("modules" in p
                            and "sections missing or empty" in p
                            for p in problems), problems)

    def test_attestation_bytes_missing_blocks(self):
        events = full_events()
        find(events, "spec_attestation")["checkers_tools"][0].pop(
            "bytes_read")
        problems = validate(rechain(events))
        self.assertTrue(any("without integer bytes_read" in p
                            for p in problems), problems)

    def test_attestation_path_file_hash_and_size_verified(self):
        module = write_artifact("attested-module.md",
                                "module text read fully")
        size = len((FIXTURE / "attested-module.md").read_bytes())
        events = full_events()
        find(events, "spec_attestation")["modules"] = [{
            "name": "attested-module.md", "path": module["path"],
            "sha256": module["sha256"], "bytes_read": size,
            "total_bytes": size, "sections": ["all"]}]
        self.assertEqual(validate(rechain(events)), [])
        find(events, "spec_attestation")["modules"][0][
            "total_bytes"] = size + 5000
        find(events, "spec_attestation")["modules"][0][
            "bytes_read"] = size + 5000
        problems = validate(rechain(events))
        self.assertTrue(any("does not equal the opened file "
                            "size" in p for p in problems),
                        problems)

    def test_batched_gates_one_invocation_despite_sleeps(self):
        events = full_events()
        for gate in ("G1", "G2", "G3"):
            find(events, "gate", gate=gate)["invocation_id"] = \
                "inv-one-command"
        problems = validate(rechain(events))
        self.assertTrue(any("batched in one invocation_id" in p
                            and "slept" in p
                            for p in problems), problems)

    def test_missing_invocation_id_gate_and_query_blocks(self):
        events = full_events()
        events.insert(6, {"kind": "query",
                          "query": "logo types chart"})
        restamp(events)
        find(events, "gate", gate="G2").pop("invocation_id")
        find(events, "query").pop("invocation_id")
        problems = validate(rechain(events))
        missing = [p for p in problems
                   if "without invocation_id" in p]
        self.assertEqual(len(missing), 2, problems)

    def test_ledger_queries_batched_one_invocation_blocks(self):
        events = full_events()
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "disclosure")
        for index in range(6):
            events.insert(at + index, {
                "kind": "query", "query": f"types {index}",
                "invocation_id": "inv-one-command"})
        problems = validate(restamp(events))
        self.assertTrue(any("queries batched in one "
                            "invocation_id" in p
                            for p in problems), problems)

    def test_round_log_query_missing_invocation_blocks(self):
        entries = round_log_entries()
        for entry in entries:
            if entry["type"] == "query":
                entry.pop("invocation_id")
                break
        problems = self._with_round_log(
            "round-log-noinvocation.jsonl", entries)
        self.assertTrue(any("invocation_id_evidence" in p
                            and "missing invocation_id" in p
                            for p in problems), problems)

    def test_computed_flags_mismatch_blocks(self):
        events = full_events()
        disclosure = find(events, "disclosure")
        disclosure["picker_used"] = False
        disclosure["native_picker"] = False
        disclosure["diagnostic_status"] = "evidenced"
        disclosure["batch_written"] = True
        disclosure["provisional"] = True
        problems = validate(rechain(events))
        for flag in ("picker_used", "native_picker",
                     "diagnostic_status", "batch_written",
                     "provisional"):
            self.assertTrue(
                any(f"claimed {flag}=" in p
                    and "computed" in p for p in problems),
                (flag, problems))

    def test_provisional_visible_claim_computed(self):
        events = full_events()
        picker_event = find(events, "decision_picker",
                            decision="direction")
        picker_event["provisional_visible"] = True
        problems = validate(rechain(events))
        self.assertTrue(any("claimed provisional_visible=True" in p
                            and "computed provisional_visible="
                            "False" in p for p in problems),
                        problems)

    def test_blind_claim_computed_from_packet(self):
        events = full_events()
        find(events, "judge_packet")["blind"] = False
        problems = validate(rechain(events))
        self.assertTrue(any("claimed blind=False" in p
                            and "computed blind=True" in p
                            for p in problems), problems)




    # --- v0.19 SearchUnsearchable 2.3.4 adoption ---
    def _round_log_variant(self, mutate, name):
        entries = round_log_entries()
        mutate(entries)
        events = full_events()
        for event in events:
            if event["kind"] == "search_diagnostic":
                event["round_log"] = round_log_artifact(name, entries)
        return validate(events, base_dir=str(FIXTURE))

    def test_stale_attestation_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "attestation":
                    e["skill_version"] = "2.3.0"
                    e["expected_version"] = "2.3.0"
        problems = self._round_log_variant(mutate, "rl-stale.jsonl")
        self.assertTrue(any("stale below expected" in p
                            for p in problems), problems)

    def test_missing_attestation_blocks(self):
        def mutate(entries):
            entries[:] = [e for e in entries
                          if e.get("kind") != "attestation"]
        problems = self._round_log_variant(mutate, "rl-noatt.jsonl")
        self.assertTrue(any("missing attestation" in p
                            for p in problems), problems)

    def test_missing_intake_gate_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("type") == "query":
                    e.pop("intake_gate", None)
                    break
        problems = self._round_log_variant(mutate, "rl-nointake.jsonl")
        self.assertTrue(any("intake_gate_evidence" in p
                            for p in problems), problems)

    def test_unread_core_sections_block(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "sections_read":
                    e["sections"] = ["trigger_modes"]
        problems = self._round_log_variant(mutate, "rl-sections.jsonl")
        self.assertTrue(any("core_sections_read" in p
                            for p in problems), problems)

    def test_stale_verdict_after_redraw_blocks(self):
        events = full_events()
        comparison = find(events, "comparison")
        comparison["candidates"][0]["artifact"] = REBUILD_A
        problems = validate(rechain(events))
        self.assertTrue(any("stale" in p and "re-judge" in p
                            for p in problems), problems)

    def test_unbound_verdict_blocks(self):
        events = full_events()
        find(events, "judge_verdict")["verdict_artifact"] = \
            write_artifact("judge-verdict-unbound.json", {
                "judge": "GuardSeat", "verdict": "A",
                "ranking": ["A", "B"]})
        problems = validate(rechain(events))
        self.assertTrue(any("does not bind candidate" in p
                            for p in problems), problems)

    def test_undisclosed_traced_suspect_blocks(self):
        events = full_events()
        find(events, "comparison")["candidates"][0]["origin"] = \
            "traced-suspect"
        problems = validate(rechain(events))
        self.assertTrue(any("undisclosed" in p
                            and "traced-suspect" in p
                            for p in problems), problems)

    def test_disclosed_flag_on_receipt_and_disclosure_passes(self):
        events = full_events()
        find(events, "comparison")["candidates"][0]["origin"] = \
            "traced-suspect"
        find(events, "disclosure")["disclosed_flags"] = \
            ["traced-suspect"]
        find(events, "present_receipt")["artifact"] = \
            write_artifact("present-receipt-flag.json", {
                "decision": "select-finalist",
                "validator_version": "0.34.0",
                "generated_by": "present.py",
                "sheet": {"path": VISUAL_SHEET["path"],
                          "sha256": VISUAL_SHEET["sha256"]},
                "candidates": {"A": SVG_A["sha256"],
                               "B": SVG_B["sha256"]},
                "evidence_log_sha256": SHA,
                "open_flags": ["traced-suspect"]})
        self.assertEqual(validate(rechain(events)), [])

    def test_concept_only_hero_tier_blocks(self):
        events = full_events()
        events[1]["mode"] = "concept_only"
        problems = validate(rechain(events))
        self.assertTrue(any("concept-only" in p
                            for p in problems), problems)

    def test_concept_only_named_concept_tier_no_kit_passes(self):
        events = [e for e in full_events()
                  if e["kind"] != "package"]
        events[1]["mode"] = "concept_only"
        for entry in find(events, "comparison")["candidates"]:
            entry["treatment"]["tier"] = "concept"
        for event in events:
            if event["kind"] == "decision_picker":
                event["status_line"] = \
                    "concept-only provisional run"
                event["provisional_visible"] = True
        find(events, "disclosure")["provisional"] = True
        self.assertEqual(validate(restamp(events)), [])

    def test_enforcement_none_is_provisional_and_blocks_kit(self):
        events = full_events()
        events[1]["capabilities"]["enforcement_hooks"] = False
        problems = validate(rechain(events))
        self.assertTrue(any("enforcement none" in p
                            for p in problems), problems)

    def test_finalist_picker_without_receipt_blocks(self):
        events = [e for e in full_events()
                  if e["kind"] != "present_receipt"]
        problems = validate(restamp(events))
        self.assertTrue(any("present_receipt" in p
                            for p in problems), problems)

    def test_stale_receipt_candidate_blocks(self):
        events = full_events()
        find(events, "present_receipt")["artifact"] = \
            write_artifact("present-receipt-stale.json", {
                "decision": "select-finalist",
                "validator_version": "0.34.0",
                "sheet": {"sha256": VISUAL_SHEET["sha256"]},
                "candidates": {"A": SHA, "B": SVG_B["sha256"]},
                "evidence_log_sha256": SHA, "open_flags": []})
        problems = validate(rechain(events))
        self.assertTrue(any("present_receipt candidate A" in p
                            for p in problems), problems)

    # --- v0.28 validator boundaries ---
    def test_hand_written_gate_pass_blocks(self):
        events = full_events()
        gate = find(events, "gate", gate="G0")
        gate.pop("validator_version")
        gate.pop("evidence_sha256")
        problems = validate(rechain(events))
        self.assertTrue(any("gate G0 pass is not validator-bound"
                            in p for p in problems), problems)

    def test_stale_gate_evidence_binding_blocks(self):
        events = full_events()
        find(events, "gate", gate="G0")["evidence_sha256"] = SHA
        problems = validate(events)
        self.assertTrue(any("gate G0 pass evidence_sha256"
                            in p for p in problems), problems)

    def test_unbound_validator_run_blocks(self):
        events = full_events()
        run = find(events, "validator_run", through="G0")
        run.pop("validator_version")
        run.pop("evidence_sha256")
        problems = validate(rechain(events))
        self.assertTrue(any("validator_run --through G0 pass is "
                            "not validator-bound" in p
                            for p in problems), problems)

    def test_sketch_tier_candidate_blocks(self):
        events = full_events()
        entry = find(events, "comparison")["candidates"][0]
        entry["source_tier"] = "sketch"
        problems = validate(rechain(events))
        self.assertTrue(any("comparison candidate A is sketch tier"
                            in p for p in problems), problems)

    def test_sketch_path_candidate_blocks(self):
        events = full_events()
        sketch = write_artifact("out/sketches/a.svg",
                                "<svg><rect fill='#111111'/></svg>")
        find(events, "comparison")["candidates"][0]["artifact"] = \
            sketch
        problems = validate(rechain(events))
        self.assertTrue(any("comparison candidate A is a sketch "
                            "artefact" in p for p in problems),
                        problems)

    def test_sketch_verdict_and_receipt_targets_block(self):
        events = full_events()
        sketch = write_artifact("sketch-a.svg",
                                "<svg><rect fill='#111111'/></svg>")
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "comparison")
        events.insert(at, {"kind": "sketch", "artifact": sketch})
        verdict = write_artifact("judge-verdict-sketch.json", {
            "judge": "GuardSeat", "verdict": "A",
            "ranking": ["A", "B"],
            "candidate_sha256": {"A": sketch["sha256"],
                                 "B": SVG_B["sha256"]}})
        find(events, "judge_verdict")["verdict_artifact"] = verdict
        receipt = write_artifact("present-receipt-sketch.json", {
            "decision": "select-finalist",
            "validator_version": VALIDATOR_VERSION,
            "sheet": {"path": VISUAL_SHEET["path"],
                      "sha256": VISUAL_SHEET["sha256"]},
            "candidates": {"A": sketch["sha256"],
                           "B": SVG_B["sha256"]},
            "evidence_log_sha256": SHA, "open_flags": []})
        find(events, "present_receipt")["artifact"] = receipt
        problems = validate(restamp(events))
        self.assertTrue(any("judge_verdict target A is a sketch"
                            in p for p in problems), problems)
        self.assertTrue(any("present_receipt candidate A is a "
                            "sketch" in p for p in problems),
                        problems)

    def test_contrast_covering_only_b_blocks(self):
        events = full_events()
        find(events, "checker", name="contrast")["candidates"] = ["B"]
        problems = validate(rechain(events))
        self.assertTrue(any("checker contrast does not cover every "
                            "finalist" in p and "A" in p
                            for p in problems), problems)

    def test_cvd_covering_only_b_blocks(self):
        events = full_events()
        find(events, "checker", name="cvd")["candidates"] = ["B"]
        problems = validate(rechain(events))
        self.assertTrue(any("checker cvd does not cover every "
                            "finalist" in p and "A" in p
                            for p in problems), problems)

    def test_cvd_skip_never_satisfies_finalist(self):
        events = [e for e in full_events()
                  if not (e["kind"] == "checker"
                          and e["name"] == "cvd")]
        at = next(i for i, e in enumerate(events)
                  if e["kind"] == "comparison")
        events.insert(at, {"kind": "checker_skip", "tool": "cvd",
                           "reason": "checker unavailable",
                           "provisional": True,
                           "accepted_by": "Hassan"})
        problems = validate(restamp(events))
        self.assertTrue(any("checker cvd does not cover every "
                            "finalist" in p for p in problems),
                        problems)

    def test_own_script_contrast_blocks(self):
        events = full_events()
        checker = find(events, "checker", name="contrast")
        checker["tool"] = "my_contrast.py"
        checker["artifact"] = write_artifact(
            "checker-contrast-own.json",
            {"tool": "my_contrast.py", "result": "pass"})
        problems = validate(rechain(events))
        self.assertTrue(any("checker contrast tool" in p
                            and "not bundled checkers.py" in p
                            for p in problems), problems)

    # --- v0.22 SearchUnsearchable 2.3.6 adoption ---
    def test_undeclared_enforcement_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "attestation":
                    e.pop("enforcement", None)
        problems = self._round_log_variant(mutate, "rl-noenf.jsonl")
        self.assertTrue(any("enforcement_declared" in p
                            for p in problems), problems)

    def test_enforcement_none_provisional_claimed_evidenced_blocks(self):
        entries = round_log_entries()
        for e in entries:
            if e.get("kind") == "attestation":
                e["enforcement"] = "none"
        events = full_events()
        find(events, "search_diagnostic")["round_log"] = \
            round_log_artifact("rl-enf-none.jsonl", entries)
        find(events, "disclosure")["diagnostic_status"] = \
            "evidenced"
        problems = validate(rechain(events))
        self.assertTrue(any("diagnostic_status" in p
                            and "provisional" in p
                            for p in problems), problems)
        self.assertTrue(any("kit packaging blocked: "
                            "enforcement none" in p
                            for p in problems), problems)

    def test_host_fetch_only_verified_conclusions_block(self):
        entries = self._human_entries("native_picker")
        for e in entries:
            if e.get("kind") == "attestation":
                pass
            if e["type"] == "page" and e.get("status") == "opened":
                e["method"] = "host_fetch"
                e["source"] = "hook_recorder"
                e["sig"] = "sig-fixture"
            if e.get("kind") == "human_summary":
                e["conclusions_status"] = "verified"
                e["message"] = "Logo types mapped."
        problems = self._with_round_log(
            "round-log-hostfetch.jsonl", entries)
        self.assertTrue(any("host_fetch only" in p
                            for p in problems), problems)

    def test_host_fetch_pages_need_no_extract_page_script(self):
        entries = [e for e in round_log_entries()
                   if e.get("script") != "extract_page"]
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
            if entry["type"] == "page" \
                    and entry.get("status") == "opened":
                entry["method"] = "host_fetch"
                entry["source"] = "hook_recorder"
                entry["sig"] = "sig-fixture"
        problems = self._with_round_log(
            "round-log-hostfetch-noscript.jsonl", entries)
        self.assertFalse(any("missing_scripts" in p
                             for p in problems), problems)

    def test_invalid_page_method_blocks(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "page":
                    e["method"] = "snippet_guess"
                    break
        problems = self._round_log_variant(
            mutate, "rl-badmethod.jsonl")
        self.assertTrue(any("page_method_labelled" in p
                            for p in problems), problems)

    def test_tool_call_id_alias_is_invocation_evidence(self):
        events = full_events()
        gate = find(events, "gate", gate="G3")
        gate["tool_call_id"] = gate.pop("invocation_id")
        self.assertEqual(validate(rechain(events)), [])

    def test_round_log_tool_call_id_alias_passes(self):
        entries = round_log_entries()
        for entry in entries:
            entry["tool_call_id"] = entry.pop("invocation_id")
        events = full_events()
        find(events, "search_diagnostic")["round_log"] = \
            round_log_artifact("round-log-alias.jsonl", entries)
        self.assertEqual(validate(rechain(events)), [])

    # --- v0.25 SearchUnsearchable 2.3.9 adoption ---
    def test_unsigned_hook_query_blocks(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "query":
                    e.pop("sig", None)
                    break
        problems = self._round_log_variant(mutate, "rl-unsigned.jsonl")
        self.assertTrue(any("hook_evidence_source" in p
                            for p in problems), problems)

    def test_typed_duplicate_in_hook_mode_blocks(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "query":
                    e["source"] = "typed"
                    break
        problems = self._round_log_variant(mutate, "rl-typed.jsonl")
        self.assertTrue(any("hook_evidence_source" in p
                            for p in problems), problems)

    def test_stale_236_below_254_floor_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "attestation":
                    e["skill_version"] = "2.3.6"
                    e["expected_version"] = "2.3.6"
        problems = self._round_log_variant(mutate, "rl-stale239.jsonl")
        self.assertTrue(any("stale below" in p and "2.5.4" in p
                            for p in problems), problems)

    def test_browser_load_supported_ceiling_no_extract_script(self):
        entries = [e for e in round_log_entries()
                   if e.get("script") != "extract_page"]
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
            if entry["type"] == "page" \
                    and entry.get("status") == "opened":
                entry["method"] = "browser_load"
                entry["source"] = "hook_recorder"
                entry["sig"] = "sig-fixture"
        problems = self._with_round_log(
            "round-log-browserload.jsonl", entries)
        self.assertFalse(any("missing_scripts" in p
                             or "page_method" in p
                             for p in problems), problems)

    def test_vocabulary_orbit_needs_no_phonetic_script(self):
        def mutate(entries):
            entries.append({
                "type": "event", "kind": "vocabulary_orbit",
                "message": "vocabulary orbit synonyms tried"})
            for index, entry in enumerate(entries, start=1):
                entry["seq"] = index
                entry.setdefault("invocation_id", "inv-rl-round-1")
                entry.setdefault("at", entries[-2]["at"])
                entry.setdefault("depth", 1)
        problems = self._round_log_variant(mutate, "rl-vocab.jsonl")
        self.assertFalse(any("phonetic_orbit" in p
                             for p in problems), problems)

    def test_branch_log_parent_ref_without_parent_events_blocks(self):
        def mutate(entries):
            entries[:] = [e for e in entries
                          if e.get("kind") not in
                          ("attestation", "sections_read")]
            for index, entry in enumerate(entries, start=1):
                entry["seq"] = index
                entry["parent_log"] = "parent.jsonl"
        problems = self._round_log_variant(mutate, "rl-branch.jsonl")
        self.assertTrue(any("parent_log_problems" in p
                            for p in problems), problems)

    def test_depth_above_four_without_override_blocks(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "query":
                    e["depth"] = 5
                    break
        problems = self._round_log_variant(mutate, "rl-depth5.jsonl")
        self.assertTrue(any("depth_override" in p
                            for p in problems), problems)

    # --- v0.27 SearchUnsearchable 2.4.0 mode/arm adoption ---
    def test_undeclared_mode_blocks(self):
        def mutate(entries):
            entries[:] = [e for e in entries
                          if e.get("kind") != "mode"]
            for index, entry in enumerate(entries, start=1):
                entry["seq"] = index
        problems = self._round_log_variant(mutate, "rl-nomode.jsonl")
        self.assertTrue(any("mode_problems" in p
                            and "undeclared" in p
                            for p in problems), problems)

    def test_light_mode_blocks_design_round(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "mode":
                    e["mode"] = "light"
                    e["message"] = "light"
        problems = self._round_log_variant(mutate, "rl-light.jsonl")
        self.assertTrue(any("mode_problems" in p
                            for p in problems), problems)

    def test_mode_lowered_without_reason_blocks(self):
        def mutate(entries):
            entries.append({
                "type": "event", "kind": "mode", "mode": "light",
                "message": "light",
                "invocation_id": "inv-rl-round-1",
                "at": entries[-1]["at"], "depth": 1})
            for index, entry in enumerate(entries, start=1):
                entry["seq"] = index
        problems = self._round_log_variant(mutate, "rl-lowered.jsonl")
        self.assertTrue(any("lowered" in p
                            for p in problems), problems)

    def test_mode_after_first_query_blocks(self):
        def mutate(entries):
            mode = [e for e in entries if e.get("kind") == "mode"][0]
            entries.remove(mode)
            entries.append(mode)
            for index, entry in enumerate(entries, start=1):
                entry["seq"] = index
        problems = self._round_log_variant(mutate, "rl-latemode.jsonl")
        self.assertTrue(any("after the first query" in p
                            for p in problems), problems)

    def test_hook_declared_without_signed_event_blocks(self):
        def mutate(entries):
            for e in entries:
                e.pop("sig", None)
                if e.get("source") == "hook_recorder":
                    e["source"] = "typed"
        problems = self._round_log_variant(mutate, "rl-nosig.jsonl")
        self.assertTrue(any("no signed" in p
                            for p in problems), problems)

    # --- Claude review fixes on PR #103 (distinct evidence) ---
    def _depth8_entries(self, same_url=False, same_relation=False):
        entries = round_log_entries()
        queries = [e for e in entries if e["type"] == "query"]
        for i, query in enumerate(queries[:8]):
            query["category"] = f"category {i}"
            query["depth"] = i + 1
        pages = [e for e in entries if e["type"] == "page"
                 and e.get("status") == "opened"]
        if same_url:
            for page in pages:
                page["url"] = "https://example.invalid/same"
        last_at = entries[-1]["at"]
        extra = [{"type": "event", "kind": "depth_override",
                  "message": "depth 8 approved"}]
        extra += [{"type": "event", "kind": "relation",
                   "message": ("same relation" if same_relation
                               else f"relation {i}")}
                  for i in range(6)]
        for entry in extra:
            entry["invocation_id"] = "inv-rl-round-1"
            entry["at"] = last_at
            entry["depth"] = 8
            entries.append(entry)
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        return entries

    def test_same_url_opened_repeatedly_blocks_depth8(self):
        problems = self._with_round_log(
            "rl-depth8-same-url.jsonl",
            self._depth8_entries(same_url=True))
        self.assertTrue(any("computed depth" in p
                            for p in problems), problems)

    def test_same_relation_repeated_blocks_depth8(self):
        problems = self._with_round_log(
            "rl-depth8-same-relation.jsonl",
            self._depth8_entries(same_relation=True))
        self.assertTrue(any("computed depth" in p
                            for p in problems), problems)

    def test_name_orbit_without_phonetic_script_blocks(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "query":
                    e["category"] = "name orbit"
                    break
        problems = self._round_log_variant(mutate, "rl-nameorbit.jsonl")
        self.assertTrue(any("phonetic_orbit" in p
                            for p in problems), problems)

    def test_unsigned_blocked_host_page_passes_hook_mode(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "page" \
                        and e.get("status") == "blocked":
                    e["method"] = "host_fetch"
                    e.pop("source", None)
                    e.pop("sig", None)
        problems = self._round_log_variant(
            mutate, "rl-blocked-hostfetch.jsonl")
        self.assertFalse(any("hook_evidence_source" in p
                             for p in problems), problems)

    def test_unsigned_opened_host_page_blocks_hook_mode(self):
        def mutate(entries):
            for e in entries:
                if e["type"] == "page" \
                        and e.get("status") == "opened":
                    e["method"] = "host_fetch"
                    e.pop("source", None)
                    e.pop("sig", None)
                    break
        problems = self._round_log_variant(
            mutate, "rl-opened-hostfetch-unsigned.jsonl")
        self.assertTrue(any("hook_evidence_source" in p
                            for p in problems), problems)

    def test_fake_parent_log_blocks_depth8(self):
        entries = self._depth8_entries()
        for e in entries:
            if e["type"] == "query":
                e["depth"] = 8
        entries[0]["parent_log"] = "does-not-exist.jsonl"
        problems = self._with_round_log(
            "rl-depth8-fake-parent.jsonl", entries)
        self.assertTrue(any("parent_log_problems" in p
                            and "not found" in p
                            for p in problems), problems)
        self.assertTrue(any("computed depth" in p
                            for p in problems), problems)

    def test_real_parent_tree_union_with_branch(self):
        # Branch log: parent declares the tree and evidences
        # layer 1; branch evidences its layer-2 categories.
        parent = round_log_entries()
        for e in parent:
            if e.get("kind") == "mode":
                e["target_depth"] = 2
        insert_at = next(i for i, e in enumerate(parent)
                         if e["type"] == "query")
        subs = []
        for name, par in (("monogram", "letterform"),
                          ("seal", "emblem")):
            subs.append({"type": "event", "kind": "category",
                         "category": name, "parent": par,
                         "message": name, "depth": 2,
                         "invocation_id": "inv-rl-round-1",
                         "at": parent[insert_at]["at"]})
        parent[insert_at:insert_at] = subs
        for index, entry in enumerate(parent, start=1):
            entry["seq"] = index
        round_log_artifact("parent-real.jsonl", parent)
        entries = round_log_entries()
        for e in entries:
            if e.get("kind") == "mode":
                e["target_depth"] = 2
        queries = [e for e in entries if e["type"] == "query"]
        for i, query in enumerate(queries):
            query["category"] = "monogram" if i % 2 else "seal"
            query["depth"] = 2
        pages = [e for e in entries if e["type"] == "page"
                 and e.get("status") == "opened"]
        for i, page in enumerate(pages):
            page["category"] = "monogram" if i % 2 else "seal"
            page["url"] = f"https://branch.invalid/{i}"
        entries[0]["parent_log"] = "parent-real.jsonl"
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        problems = self._with_round_log(
            "rl-branch-real-parent.jsonl", entries)
        self.assertFalse(any("computed depth" in p
                             or "depth_open_branches" in p
                             or "depth_problems" in p
                             or "parent_log_problems" in p
                             for p in problems), problems)

    # --- v0.35 SearchUnsearchable 2.5.4 tree adoption ---
    def _tree2_entries(self, seal_page=True, seal_query=True,
                       close_emblem=None):
        entries = round_log_entries()
        for e in entries:
            if e.get("kind") == "mode":
                e["target_depth"] = 2
        insert_at = next(i for i, e in enumerate(entries)
                         if e["type"] == "query")
        subs = [{"type": "event", "kind": "category",
                 "category": "monogram", "parent": "letterform",
                 "message": "monogram", "depth": 2,
                 "invocation_id": "inv-rl-round-1",
                 "at": entries[insert_at]["at"]}]
        if close_emblem:
            subs.append({"type": "event", "kind": close_emblem,
                         "category": "emblem",
                         "message": "emblem closed", "depth": 1,
                         "invocation_id": "inv-rl-round-1",
                         "at": entries[insert_at]["at"]})
        else:
            subs.append({"type": "event", "kind": "category",
                         "category": "seal", "parent": "emblem",
                         "message": "seal", "depth": 2,
                         "invocation_id": "inv-rl-round-1",
                         "at": entries[insert_at]["at"]})
        entries[insert_at:insert_at] = subs
        queries = [e for e in entries if e["type"] == "query"]
        for i, query in enumerate(queries[:4]):
            query["category"] = ("letterform", "emblem",
                                 "monogram",
                                 "seal" if seal_query
                                 and not close_emblem
                                 else "emblem")[i]
            query["depth"] = 1 if i < 2 or (
                i == 3 and close_emblem) else 2
        pages = [e for e in entries if e["type"] == "page"
                 and e.get("status") == "opened"]
        for i, page in enumerate(pages[:4]):
            page["category"] = ("letterform", "emblem",
                                "monogram",
                                "seal" if seal_page
                                and not close_emblem
                                else "emblem")[i]
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        return entries

    def test_genuine_tree_depth2_passes(self):
        problems = self._with_round_log(
            "rl-tree2.jsonl", self._tree2_entries())
        self.assertEqual(problems, [])

    def test_open_branch_owed_blocks_target(self):
        problems = self._with_round_log(
            "rl-tree2-open.jsonl",
            self._tree2_entries(seal_page=False))
        self.assertTrue(any("depth_open_branches" in p
                            and "seal: no page opened" in p
                            for p in problems), problems)

    def test_covered_elsewhere_stays_owed(self):
        entries = self._tree2_entries(seal_page=False,
                                      seal_query=False)
        entries.append({
            "type": "event", "kind": "covered_elsewhere",
            "category": "seal", "message": "searched last round",
            "invocation_id": "inv-rl-round-1",
            "at": entries[-1]["at"], "depth": 2})
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        problems = self._with_round_log(
            "rl-tree2-covered.jsonl", entries)
        self.assertTrue(any("seal: covered elsewhere" in p
                            for p in problems), problems)

    def test_saturation_and_out_of_scope_close_branch(self):
        for kind in ("saturation", "out_of_scope"):
            problems = self._with_round_log(
                f"rl-tree2-{kind}.jsonl",
                self._tree2_entries(close_emblem=kind))
            self.assertFalse(any("computed depth" in p
                                 or "depth_open_branches" in p
                                 or "depth_problems" in p
                                 for p in problems),
                             (kind, problems))

    def test_flat_fake_depth_blocks(self):
        entries = round_log_entries()
        for e in entries:
            if e.get("kind") == "mode":
                e["target_depth"] = 4
            if e["type"] == "query":
                e["depth"] = 4
        problems = self._with_round_log("rl-flat4.jsonl", entries)
        self.assertTrue(any("computed depth" in p
                            for p in problems), problems)

    def test_stale_240_below_254_floor_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "attestation":
                    e["skill_version"] = "2.4.0"
                    e["expected_version"] = "2.4.0"
        problems = self._round_log_variant(mutate, "rl-stale240.jsonl")
        self.assertTrue(any("stale below" in p and "2.5.4" in p
                            for p in problems), problems)

    def test_typed_duplicate_excluded_and_blocks(self):
        entries = round_log_entries()
        typed = dict(next(e for e in entries
                          if e["type"] == "query"))
        typed.pop("source", None)
        typed.pop("sig", None)
        typed["at"] = entries[-1]["at"]
        entries.append(typed)
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        problems = self._with_round_log("rl-typed-dup.jsonl",
                                        entries)
        self.assertTrue(any("no_typed_duplicate_queries" in p
                            and "duplicate typed query" in p
                            for p in problems), problems)
        self.assertFalse(any("searches=" in p
                             for p in problems), problems)

    def test_target_depth_above_four_without_override_blocks(self):
        def mutate(entries):
            for e in entries:
                if e.get("kind") == "mode":
                    e["target_depth"] = 5
        problems = self._round_log_variant(
            mutate, "rl-target5.jsonl")
        self.assertTrue(any("depth_override" in p
                            for p in problems), problems)

    def test_target_depth_lowered_without_reason_blocks(self):
        entries = round_log_entries()
        for e in entries:
            if e.get("kind") == "mode":
                e["target_depth"] = 2
        entries.append({
            "type": "event", "kind": "mode", "mode": "full",
            "target_depth": 1, "message": "full",
            "invocation_id": "inv-rl-round-1",
            "at": entries[-1]["at"], "depth": 1})
        for index, entry in enumerate(entries, start=1):
            entry["seq"] = index
        problems = self._with_round_log("rl-target-lowered.jsonl",
                                        entries)
        self.assertTrue(any("target depth lowered" in p
                            for p in problems), problems)

    def test_receipt_from_validator_024_blocks_as_stale(self):
        events = full_events()
        receipt = find(events, "present_receipt")
        body = json.loads(open(receipt["artifact"]["path"]).read())
        body["validator_version"] = "0.24.0"
        receipt["artifact"] = write_artifact(
            "present-receipt-024.json", body)
        problems = validate(rechain(events))
        self.assertTrue(any("validator_version" in p
                            or "validator 0.34.0" in p
                            for p in problems), problems)


class DevReviewValidatorTest(unittest.TestCase):
    """Bugs 1, 2, 4: pair roles, evidence-hash, witnessed approval."""

    def _bakery(self, role=None, reason=None, cvd_role="same"):
        palette = {"ink": "#111111", "yellow": "#f2c200",
                   "bone": "#f5efe0"}
        events = full_events()
        find(events, "palette")["artifact"] = write_artifact(
            "palette-bakery.json", {"colours": [
                {"name": n, "hex": h} for n, h in palette.items()]})
        bakery_svg = svg_artifact("candidate-bakery.svg", palette)
        for e in events:
            if e["kind"] == "construction_record":
                e["artifact"] = bakery_svg
            if e["kind"] == "comparison":
                for entry in e["candidates"]:
                    entry["artifact"] = bakery_svg
            if e["kind"] == "checker":
                e.update(checker_event(e["name"], palette))
        for name in ("contrast", "cvd"):
            checker = find(events, "checker", name=name)
            pair_role = role if name == "contrast" or cvd_role == "same" \
                else cvd_role
            for pair in checker["pairs"]:
                if {pair["fg"], pair["bg"]} == {"yellow", "bone"} \
                        and pair_role:
                    pair["role"] = pair_role
                    if reason:
                        pair["reason"] = reason
            floored = [q["value"] for q in checker["pairs"]
                       if q.get("role") != "decorative"]
            checker["value"] = min(floored) if floored else 0
        return rechain(events)

    def test_decorative_pair_disclosed_not_floored(self):
        events = self._bakery(
            "decorative", "yellow disc and bone ground never adjacent "
            "in A or B; ink ring separates them")
        problems = validate(events)
        self.assertFalse(any("below 3.0" in p for p in problems),
                         problems)

    def test_decorative_without_reason_blocks(self):
        problems = validate(self._bakery("decorative"))
        self.assertTrue(any("decorative" in p and "reason" in p
                            for p in problems), problems)

    def test_pair_role_divergence_blocks(self):
        events = self._bakery("decorative", "never adjacent",
                              cvd_role="touching")
        problems = validate(events)
        self.assertTrue(any("role" in p for p in problems), problems)

    def test_all_decorative_blocks(self):
        events = self._bakery("decorative", "never adjacent")
        for name in ("contrast", "cvd"):
            checker = find(events, "checker", name=name)
            for pair in checker["pairs"]:
                pair["role"] = "decorative"
                pair["reason"] = "never adjacent"
            checker["value"] = 0
        problems = validate(rechain(events))
        self.assertTrue(any("decorative" in p for p in problems),
                        problems)

    def _ledger_file(self, events):
        path = FIXTURE / "evidence-hash-ledger.jsonl"
        path.write_text("\n".join(json.dumps(e) for e in events),
                        encoding="utf-8")
        return str(path)

    def test_evidence_hash_refuses_invalid_ledger(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = validator_main(
                ["gate_validator.py", "--evidence-hash",
                 "--through", "G6",
                 self._ledger_file([{"kind": "nonsense"}])])
        self.assertEqual(code, 1)
        self.assertIn("BLOCKED:", out.getvalue())
        self.assertNotIn('"evidence_sha256":', out.getvalue())

    def test_evidence_hash_valid_through_gate(self):
        events = full_events()
        gate_at = next(i for i, e in enumerate(events)
                       if e["kind"] == "gate" and e["gate"] == "G4")
        witness = FIXTURE / "witness.jsonl"
        witness.write_text(json.dumps({
            "prompt_sha256": "b" * 64,
            "ts": "2026-12-23T08:10:30+02:00"}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = validator_main(
                ["gate_validator.py", "--evidence-hash",
                 "--through", "G4", "--user-prompts", str(witness),
                 self._ledger_file(events[:gate_at + 1])])
        self.assertEqual(code, 0, out.getvalue())
        body = json.loads(out.getvalue())
        self.assertEqual(body["evidence_sha256"],
                         evidence_sha256(events[:gate_at + 1]))

    def test_witnessed_approval_matches_prompt(self):
        events = full_events()
        signoff = find(events, "brief_signoff")
        signoff["approval"] = {
            "source": "user_prompt_submit", "clear_yes": True,
            "prompt_sha256": "b" * 64,
            "prompt_ts": "2026-12-23T08:10:30+02:00"}
        events = rechain(events)
        witness = [{"prompt_sha256": "b" * 64,
                    "ts": "2026-12-23T08:10:30+02:00"},
                   {"prompt_sha256": "c" * 64,
                    "ts": "2026-12-23T08:37:30+02:00"}]
        problems = validate(events, user_prompts=witness)
        self.assertFalse(any("approval" in p for p in problems),
                         problems)
        problems = validate(events, user_prompts=[])
        self.assertTrue(any("approval" in p and "witness" in p
                            for p in problems), problems)

    def test_typed_approval_with_hooks_claimed_blocks(self):
        events = full_events()
        find(events, "brief_signoff")["approval"] = {
            "source": "typed_unwitnessed"}
        problems = validate(rechain(events), user_prompts=[])
        self.assertTrue(any("approval" in p for p in problems),
                        problems)

    def test_picker_tap_approval_and_rejection_label(self):
        events = full_events()
        shown = find(events, "decision_picker",
                     decision="brief-signoff")
        shown["options"] = [
            {"label": "Approve brief", "tradeoff": "draw next",
             "recommended": True, "approve": True},
            {"label": "Stop", "tradeoff": "revise"}]
        signoff = find(events, "brief_signoff")
        signoff["approval"] = {
            "source": "picker_tap",
            "prompt_sha256": "b" * 64,
            "prompt_ts": "2026-12-23T08:10:30+02:00",
            "option_label": "Approve brief"}
        witness = [{"prompt_sha256": "b" * 64, "source": "picker_tap",
                    "picker_sha256": event_picker_sha256(shown),
                    "ts": "2026-12-23T08:10:30+02:00"},
                   {"prompt_sha256": "c" * 64,
                    "ts": "2026-12-23T08:37:30+02:00"}]
        problems = validate(rechain(events), user_prompts=witness)
        self.assertFalse(any("approval" in p for p in problems),
                         problems)
        signoff["approval"]["option_label"] = "Stop"
        problems = validate(rechain(events), user_prompts=witness)
        self.assertTrue(any("approval" in p and "rejection" in p
                            for p in problems), problems)
        signoff["approval"]["option_label"] = "Approve brief"
        witness[0]["picker_sha256"] = "d" * 64
        problems = validate(rechain(events), user_prompts=witness)
        self.assertTrue(any("different question" in p
                            for p in problems), problems)

    def test_same_yes_witness_consumed_once_by_hash_and_ts(self):
        events = full_events()
        # Selection reuses the brief-signoff yes (same hash + ts);
        # a duplicated witness line must not double-count it.
        find(events, "selection")["approval"] = {
            "source": "user_prompt_submit", "clear_yes": True,
            "prompt_sha256": "b" * 64,
            "prompt_ts": "2026-12-23T08:10:30+02:00"}
        witness = [{"prompt_sha256": "b" * 64,
                    "ts": "2026-12-23T08:10:30+02:00"},
                   {"prompt_sha256": "b" * 64,
                    "ts": "2026-12-23T08:10:30+02:00"}]
        problems = validate(rechain(events), user_prompts=witness)
        self.assertTrue(any("selection approval" in p
                            for p in problems), problems)
        # A second yes at a different timestamp is a new witness.
        find(events, "selection")["approval"]["prompt_ts"] = \
            "2026-12-23T08:37:30+02:00"
        witness[1]["ts"] = "2026-12-23T08:37:30+02:00"
        problems = validate(rechain(events), user_prompts=witness)
        self.assertFalse(any("approval" in p for p in problems),
                         problems)



if __name__ == "__main__":
    unittest.main()
