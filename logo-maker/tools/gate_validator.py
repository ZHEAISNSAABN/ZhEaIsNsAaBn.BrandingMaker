"""Gate validator: block kit packaging when a logo run ledger is incomplete.

v0.35: SearchUnsearchable 2.5.4 adoption (Prod bf106085).
Search depth is a tree: category parents set the layer, open branches stay owed, and typed duplicates never count beside signed recorder queries.
Expected version is 2.5.4 or newer; a 2.4.0 attestation reads
stale and the log may raise the floor, never lower it. Depth is
recomputed from the category tree, mirroring upstream
category_tree: a category event names its parent (no parent =
layer 1, whatever depth number is typed), every category in a
layer needs its own executed search and its own opened page
(one page URL evidences one category), and every category above
the goal layer must be split, saturated, or out_of_scope.
covered_elsewhere is named and still owed, never a close.
depth_open_branches names what is owed; target_depth is declared
on the mode event, lowering it needs a reason, and asserted or
target depth above 4 needs a recorded depth_override. A typed
query beside signed recorder queries is a duplicate: excluded
from searches, executed, categories, and depth, named in
duplicate_query_problems, and blocks as
no_typed_duplicate_queries. Validator version is 0.34.0:
receipts written by 0.33.0 must be re-made with present.py.

v0.28: validator boundaries. Validator boundaries hold: only a validator-bound pass counts, sketches never become candidates, and every finalist is contrast- and CVD-checked.
A gate pass binds validator_version plus evidence_sha256 over
the exact ledger prefix before the gate; validator_run binds
the prefix through the gate. Hand-written or stale passes do
not count. Sketch-tier/path/sha artefacts block as comparison
candidates, verdict targets, sheet entries, or receipt
candidates. Contrast/CVD checker events use bundled
checkers.py and name every comparison candidate; candidate
SVG colours enter the recomputed all-pairs floor. A checker
skip never satisfies a finalist picker.

v0.27: SearchUnsearchable 2.4.0 adoption (Prod 0445519a).
Search mode arms the round: mode full is declared before searching, a lowered mode needs a reason, and enforcement hook is declared only after a signed event is seen.
A logo design round declares mode full (round_log.py event mode
full) before the first query; undeclared, skip, or light mode,
a bad mode value, a mode lowered without a reason, or a query
before the mode event blocks as provisional. Claimed mode,
mode_history, and mode_problems are recomputed. Expected
version is 2.4.0 or newer; the log may raise the floor, never
lower it.

v0.25: SearchUnsearchable 2.3.9 adoption (Prod b31b0bf6).
Search evidence is signed in hook mode: unsigned hook logs are provisional, browser_load caps at supported, and a missing provisional ledger fails unless declared. This validator checks signature presence only (source hook_recorder plus a non-empty sig); cryptographic HMAC verification is SearchUnsearchable round_log.py check on the recorder machine.
Hook enforcement requires recorder-signed query and host-page
events (source hook_recorder plus sig); unsigned or typed
duplicates block as hook_evidence_source, and pre-2.3.9 unsigned
hook rounds read provisional, never back-signed. browser_load
pages need no extract_page and cap at supported like host_fetch.
Computed depth scales: depth N needs N categories, N opened
pages, N-2 relations, an executed query at every layer, and a
recorded depth_override above 4. vocabulary_orbit never requires
phonetic_orbit. A branch log referencing parent_log without
inherited attestation/sections/audience is provisional. Robots
failures are named blocked gaps; a missing provisional ledger
fails the spend/spec-lock check unless --allow-missing declares
no provisional claims. Expected version is 2.3.9 or newer; the
log may raise the floor, never lower it.

v0.22: SearchUnsearchable 2.3.6 adoption (Prod f7f10983).
Search invocation is generated: one invocation_id on every round-log event, host_fetch pages cap conclusions at supported, and enforcement none stays provisional.
The round-log invocation_id is one generated id per log file,
inherited by every event and never typed: missing or mixed ids
block (invocation_id_evidence), and many queries sharing the
round id is the honest shape, not a batch. Round-log batching
keys on timestamps again per the 2.3.6 schema: more than five
queries within one second, page events within 0.2 seconds, or
uniform-spacing sleep-paced query gaps block as batch_written.
(Ledger gate/query invocation batching is separate and stays:
one gate transition per ledger invocation.) Page method is
labelled extract_page or host_fetch; host_fetch pages need no
extract_page script, count at supported ceiling, and verified
conclusions over host_fetch-only pages block. Attestation
declares enforcement none or hook; undeclared blocks, and none
keeps diagnostic_status provisional and kit packaging blocked.
Expected SearchUnsearchable version was 2.3.6 or newer then.

v0.21: enforcement is code, not prose. Enforcement is code, not prose: picker and delivery are blocked until the validator passes, presentation carries a receipt, and a host without hooks is enforcement none and provisional.
Hook stages logo-direction (validator through G4) and
logo-finalist (through G6 plus a present.py receipt whose sheet,
candidate, evidence-log, open-flag, and validator-version hashes
recompute) deny untagged or failing picker/delivery calls during
an active run. Judge verdicts bind candidate file sha256 values:
a redrawn candidate cancels the verdict (stale verdict blocks
until re-judged). Every open defect flag, including
traced-suspect, is disclosed on the sheet/receipt and in the
disclosure or printed accepted ideas; undisclosed flags block.
Concept-only mode (host without an image tool) is named, uses
concept tier, never presents as hero, and blocks kit packaging.
Invocation evidence accepts SearchUnsearchable-written
invocation_id plus recorded tool-call id aliases; missing still
blocks. Outlined-lettering SVG segments are classified apart
from traced paths in checkers.classify_svg_origin.

v0.20: SearchUnsearchable 2.3.5 adoption (Prod d1231012).
Search audience is declared: ai_consumer rounds return structured fields with no picker, human rounds end with a Phase 5 human conclusion, or the run is provisional.
Audience is an injected attribute (human or ai_consumer on the
attestation or an audience event), never guessed: undeclared
blocks (human_conclusion floor). Logo runs consume
SearchUnsearchable as ai_consumer: structured fields back, no
picker or presentation event in the round log; the logo skill
owns presentation to the Approver. Human rounds require a
human_summary event (conclusions_status weakest label,
provisional named in the first line when anything is
provisional, next_step with owner). Core sections now include
phase_5; expected SearchUnsearchable version is 2.3.5.
Claimed summary disagreement blocks.

v0.19: SearchUnsearchable 2.3.4 adoption (Prod 23b3c5fe).
Search evidence is attested: loaded SearchUnsearchable version versus expected, intake gate passed per query, and core sections read, or the run is provisional.
The validator recomputes attestation (loaded skill_version versus
expected_version; missing, unparseable, or stale blocks),
intake_gate passed per query, and core sections_read from the
opened round_log artifact; claimed summary disagreement blocks.

v0.18: 0.1.5 fault fixes. Verdicts are file-bound: judge_verdict
and type_fit_cold_read reference a verdict artifact file
(path+sha256) the validator opens and hash-verifies, and the
verdict/ranking/reader outcome must exist inside that file -
inline-only claims, hash mismatches, and verdicts absent from
the file block; the cold-read file shows reader identity/context
and an unprimed declaration. Attestation is byte-bound:
spec_attestation (SPEC plus modules/packs/checkers entries)
records bytes_read, total_bytes, and sections covered per file;
referenced paths are opened and hash/size-verified, sections
missing/empty block, and bytes_read below total_bytes blocks
unless an explicit partial-read provisional names the unread
sections (part-read never attests as full read; partial blocks
kit packaging). Batching is invocation-bound, not time-bound:
gate/query ledger events and round-log queries carry an
invocation_id (the single script-run step that produced the
event); more than one gate transition or more than five queries
sharing one invocation_id blocks as batched regardless of
timestamp gaps or sleeps, and a missing invocation_id blocks.
Timestamps keep ordering duty only (seq/timestamp monotonic,
append-only); pure time-gap batch detection is removed.
Flags are computed, never hand-typed: blind, provisional_visible,
picker_used/native_picker, diagnostic_status, and batch_written
are recomputed from artifacts/events, and a claimed flag that
disagrees with the computed value blocks.

v0.17: visual-pick contract, extended SPEC attestation, computed-only
counts. Visual picks show the marks first: sheet/images before the
picker, options reference the seen A/B/C marks, and a text wizard
alone never decides a visual choice. Before any direction/finalist/
selection decision_picker, a visual_pick_sheet event for the same
decision (artifact path+sha256 opened and hash-verified, candidate
labels exactly matching the picker option references, each mark
declared at sizes including 16px and 32px plus one-colour) must be
presented with seq/timestamp strictly before the picker; picker
option labels must reference the seen marks. Host image options:
image_options=true when the host supports them, else a named
image_fallback_reason with the sheet delivered first; a text-only
picker for a visual choice blocks. spec_attestation (before G0)
must list modules, knowledge_packs, and checkers_tools read, each
entry name+sha256 or an explicit none-with-reason per category; a
missing category blocks (spec_version/spec_sha256 shape unchanged).
Reported counts are computed only: any reported_counts or count
claim in a ledger event must equal the validator-computed value
from the artifacts (round_log searches/pages, candidate counts,
gate counts); a hand-typed mismatch blocks, and reports cite
computed counts only.

v0.16: SearchUnsearchable 2.3.3 adoption (Prod 69aa4008).
SearchUnsearchable 2.3.3 evidence: a logged query is intention
until results and executed_at prove execution; asserted search
depth must be supported by computed category/page/relation depth;
batch-written round logs block; required scripts are evidenced or
named missing; decisions use the native picker or a named plain
fallback. The validator recomputes these floors from the opened
round_log artifact: execution_evidence (every query carries a
results count and executed_at; logged versus executed), computed
depth (category/page/relation evidence; asserted above computed
is provisional and blocks), batch timestamp detection (more than
5 queries within 1 second, page events within 0.2 seconds, seq/at
integrity), required-scripts evidence (missing_scripts named),
and the presentation contract (decision events need presentation
events, native_picker or plain_fallback with fallback_reason).
Claimed diagnostic summary fields that disagree with recomputation
block. References: SearchUnsearchable round-log-schema, diagnostic,
and depth references at 2.3.3.

v0.15: evidence gate. AI-generated lettering/wordmark/Arabic is
exploration only: a candidate carrying it cannot enter comparison
or selection unless a deterministic rebuild artifact (typeset
licensed font or vector redraw, path+sha256, opened and
hash-verified) is recorded before the comparison. Contrast, CVD,
and construction checker runs are recorded as checker-run evidence
(tool, artifact path+sha256, result pass) before selection, or as
an explicit provisional checker_skip naming the tool, the reason,
and the Approver acceptance; hand-computed values alone block,
and a provisionally skipped checker blocks kit packaging. The
ledger is append-only: seq is contiguous from 1 (a gap means a
deleted event), corrections are explicit correction events
superseding an earlier seq with a reason, failed events are
retained, timestamps strictly increase, and gate passes batched
in the same second block unless a correction supersedes one of
them. Sealing is recorded per room/judge as sealing_level
fresh_context / inherited_context / same_context; blind may be
claimed only for fresh_context with a blind packet, and inherited
or same context must disclose not blind (subagents that inherit
parent context are not blind). Equal fidelity includes proofs:
every comparison candidate carries a micro (16px) artifact and a
one-colour artifact before judge verdict and selection. Approver
decisions (direction, brief sign-off, provisional acceptance,
beyond-depth-8 permission, finalist selection) go through the
host native rich picker when supported - title, status line,
exactly one recommended option, trade-off subtitle, tap reply,
one decision per card - recorded as a decision_picker presentation
event; plain text or a numbered list is only a named fallback
with the reason recorded.

v0.14: clean-room evidence. Clean-room evidence: search counts are
computed from the round_log artifact, judges verdict only from blind
packets, and cross-type finalists are allowed at equal fidelity,
each declaring a design type from the room homework. The search_diagnostic counts are recomputed by the
validator from the opened SearchUnsearchable round_log artifact
(JSONL entries); hand-filled diagnostic counts that disagree with
the round_log, or a diagnostic with no round_log, block. Judging
requires a blind judge_packet artifact the validator opens: stripped
fields (rationale, preference, prior scores, incumbent, verdict,
recommendation, generator) anywhere in the packet block, and the
judge_verdict must bind to the packet sha256. Design-type fidelity:
a design_type_room event (>=3 types considered or a recorded
Approver constraint, chosen type, homework artifact) before G4,
cross-type finalists are allowed: every comparison candidate
declares a design_type from the types the room considered (or a
declared hybrid component) at equal fidelity, and a type-fit
cold-read pass by a
reader who is not the orchestrator/generator.

v0.13: depth rule (Hassan adopted). Depth rule: generation starts
at depth 4; weak ideas escalate to depth 8; no good ideas after
depth 8 means plain disclosure and ask the consumer/Approver for
permission before going beyond depth 8. Enforced from
generation_depth (depth + idea_quality good/weak/none_good),
depth_disclosure, and depth_permission (named consumer/Approver,
exact scope_tokens ["beyond_depth_8"]) ledger events. Off-ladder
depths block; weak at depth 4 without depth-8 escalation blocks
at G4; beyond depth 8 without prior disclosure + permission
blocks. Silence is not permission.

v0.12: validators check contents, not listings. Contrast and CVD pairs
are recomputed from the opened palette and SVG artifacts (file contents
opened, sha256 verified); every unordered pair of palette colours must
be listed in the single contrast event and the single cvd event, a
separate pair list anywhere else blocks, and a dark separating line
does not exempt a pair from listing or from the 3.0 floor. Gate pass
events must be sequential (G0..G6 in order, strictly increasing
timestamps; batched same-timestamp gates block) and each gate needs a
recorded validator_run pass (--through Gx) before the next gate.
Comparison must be equal-fidelity (identical redraw/wordmark/tier
treatment per candidate) or it is invalid. Approval scope is exact:
provisional acceptance carries scope_tokens naming each degraded
capability and the provisional handoff; accepting the brief accepts
only the brief. Search claims require a SearchUnsearchable diagnostic
artifact with counts; downloaded/part-read is not loaded and web
search is not a substitute. Selection needs a rich decision picker
(label + trade-off + one recommendation per option, host picker or
numbered list, provisional state visible, one decision) and a named
Approver; the orchestrator never judges its own shortlist.

v0.11: mid-run enforcement, not only final delivery. Provisional is a
state, not permission: provisional/degraded work requires an explicit
Approver provisional_acceptance event recorded before the first
gate/generation event; the consumer cannot self-grant it and silence
is not acceptance. Brief sign-off must precede G3 and any generation.
Moodboard artifact before G4, palette artifact before G5,
construction_record (per candidate, with artifact) before G6.

v0.10: validates artifacts and timestamps, not stage names. Every
event needs an ISO-8601 `ts` and increasing `seq`. Gate events count
only with status "pass" plus an artifact {path, sha256}. A
spec_attestation event must precede G0. Font events must name family,
licence, and source. Size proofs at 16px and 32px are required. Hash
chain: each event may carry `hash` = sha256(prev_hash + canonical
JSON without hash); kit packaging requires a verified chain.

v0.30: pair roles, evidence-hash validates, witnessed approval.
Contrast/CVD floor applies to touching, meaning, and undeclared
pairs; a pair declared decorative with a reason is listed and
recomputed but not floored (identical roles in both checker
events, every colour floored against at least one partner).
--evidence-hash validates before printing a binding and refuses
an invalid ledger. Approvals are witnessed, not typed: record
writes picker and acceptance events, a typed approval matches a
hook-witnessed user prompt or the run stays provisional, and kit
files live only in out/kit at full deliver.

v0.32: picker taps witness approval; approval binds the
approve option or a clear yes, a rejection never counts, and
one witness hash+ts is consumed once. Approvals are
witnessed, not typed: a picker tap or a clear-yes prompt
witnesses approval once, a rejection never counts, and
export --judge is read-only evidence, never delivery.

v0.33: a tap must answer the recorded question on its approve
option; a typed approval is a plain yes in full. Rules shared in
approval.py.

Usage: python3 gate_validator.py [--through Gx] <run-ledger.jsonl>
       python3 gate_validator.py --evidence-hash [--through Gx] <run-ledger.jsonl>
Artifact paths resolve relative to the ledger file. Exit 0 = allowed.
Exit 1 = blocked, reasons on stdout.
"""
import hashlib
import importlib.util
import itertools
import json
import os
import re
import sys
from datetime import UTC, datetime

# Shared approval rules, loaded by path: never another package that
# happens to be called approval, and it works under python -I.
_SPEC = importlib.util.spec_from_file_location(
    "branding_maker_approval", os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "approval.py"))
approval_rules = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(approval_rules)

REQUIRED_GATES = ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]
CHECKER_THRESHOLDS = {"contrast": 3.0, "cvd": 3.0}
KIT_BLOCKING_MISSING = ["subagents", "ai_hero", "search", "human_approver"]
REQUIRED_SIZE_PROOFS = [16, 32]
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
VALIDATOR_VERSION = "0.34.0"
INVOCATION_ALIASES = ("invocation_id", "tool_call_id", "toolCallId",
                      "call_id", "invocationId")
FINALIST_DECISIONS = {"finalist", "finalist-selection",
                      "select-finalist", "selection",
                      "choose-finalist", "logo-selection",
                      "logo-finalist"}
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
PROVISIONAL_WORDING = (
    "Provisional is a state, not permission: provisional/degraded work "
    "requires explicit Approver acceptance recorded in the ledger before "
    "proceeding; silence is not acceptance. Provisional handoff: concept "
    "exploration allowed, kit packaging blocked."
)
SELF_ACCEPTORS = {"consumer", "model", "self", "agent", "ai", "claude",
                  "orchestrator", "generator"}
ARTIFACT_GATES = [("moodboard", "G4"), ("palette", "G5"),
                  ("construction_record", "G6")]
PAIR_TOLERANCE = 0.05
SEALING_LEVELS = {"fresh_context", "inherited_context", "same_context"}
SEALED_KINDS = {"judge_packet", "design_type_room", "room",
                "territory_room", "design_room", "colour_room",
                "color_room", "type_room", "type_fit_cold_read"}
LETTERING_SOURCES = {"none", "typeset", "vector_redraw", "ai_generated"}
REBUILD_METHODS = {"typeset_licensed_font", "vector_redraw"}
CHECKER_RUN_TOOLS = ["contrast", "cvd", "construction"]
AI_LETTERING_FLAGS = ("ai_lettering", "ai_wordmark", "ai_arabic",
                      "ai_generated_lettering")
DIAGNOSTIC_COUNTS = ["searches", "pages_opened",
                     "stuffed_queries_rejected", "provisional_claims"]
VISUAL_DECISIONS = {"direction", "direction-pick", "choose-direction",
                    "logo-direction", "finalist", "finalist-selection",
                    "select-finalist", "selection", "choose-finalist",
                    "logo-selection"}
ATTESTATION_CATEGORIES = (
    ("modules", ("modules",)),
    ("knowledge_packs", ("knowledge_packs", "knowledge", "packs")),
    ("checkers_tools", ("checkers_tools", "checkers_and_tools",
                        "checkers", "tools")),
)
COUNT_CLAIM_KEYS = {
    "searches": "searches", "pages_opened": "pages_opened",
    "stuffed_queries_rejected": "stuffed_queries_rejected",
    "provisional_claims": "provisional_claims",
    "logged_queries": "logged_queries",
    "executed_queries": "executed_queries",
    "candidates": "candidates", "candidate_count": "candidates",
    "comparison_candidates": "candidates",
    "gates_passed": "gates_passed", "gate_count": "gates_passed",
}
# Machado et al. (2009) severity-1.0 matrices, same values as checkers/.
# They apply to linear RGB, not to gamma-encoded hex values.
_CVD_MATRICES = {
    "protanopia": ((0.152286, 1.052583, -0.204868),
                   (0.114503, 0.786281, 0.099216),
                   (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968),
                     (0.280085, 0.672501, 0.047413),
                     (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779),
                   (-0.078411, 0.930809, 0.147602),
                   (0.004733, 0.691367, 0.303900)),
}


def event_hash(event, prev_hash):
    payload = {k: v for k, v in event.items() if k != "hash"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev_hash + canonical).encode()).hexdigest()


def evidence_sha256(events):
    """Hash the exact ledger prefix a gate/validator pass binds."""
    canonical = json.dumps(events, sort_keys=True,
                           separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _binding_problem(event, prefix, label):
    if event.get("validator_version") != VALIDATOR_VERSION:
        return (f"{label} is not validator-bound: validator_version "
                f"{event.get('validator_version')!r} does not match "
                f"validator {VALIDATOR_VERSION} (a hand-written pass "
                "does not count)")
    if event.get("evidence_sha256") != evidence_sha256(prefix):
        return (f"{label} evidence_sha256 does not match the exact "
                "ledger prefix (hand-written or stale pass; record "
                "the binding from gate_validator.py --evidence-hash)")
    return None


def load_events(path):
    events = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                events.append(json.loads(line))
    return events


def _parse_ts(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _check_log_integrity(events, problems):
    stamps, seqs = _collect_order(events, problems)
    if stamps != sorted(stamps):
        problems.append("ledger timestamps out of order (backfilled log)")
    elif len(stamps) != len(set(stamps)):
        problems.append(
            "ledger timestamps not strictly increasing "
            "(timestamps come from execution; events batched at one "
            "timestamp are a backfilled log)")
    if len(stamps) > 2 and len(set(stamps)) == 1:
        problems.append("all ledger timestamps identical (backfilled log)")
    if seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
        problems.append("ledger seq not strictly increasing")
    elif seqs and seqs != list(range(1, len(seqs) + 1)):
        problems.append(
            "ledger seq has a gap (append-only ledger: a missing seq "
            "means a deleted event; delete/rewrite is forbidden, "
            "correct with a correction event superseding the seq)")
    return _verify_chain(events, problems)


def _check_corrections(events, problems):
    """Append-only corrections: supersede by seq, never delete/rewrite."""
    seen = {}
    for event in events:
        kind = event.get("kind")
        if kind in ("ledger_delete", "delete_event", "ledger_rewrite",
                    "rewrite_event"):
            problems.append(
                f"{kind} event in ledger (append-only: delete/rewrite "
                "is forbidden; failed events are retained and "
                "corrected by a correction event)")
        if kind == "correction":
            target = event.get("supersedes_seq")
            if not isinstance(target, int) or target not in seen:
                problems.append(
                    "correction event supersedes_seq does not name an "
                    "earlier retained event (corrections supersede by "
                    "seq; the superseded event stays in the ledger)")
            if not str(event.get("reason", "")).strip():
                problems.append(
                    "correction event without a reason (a correction "
                    "names supersedes_seq and why)")
        elif "supersedes_seq" in event:
            problems.append(
                f"{kind} event carries supersedes_seq (only an "
                "explicit correction event supersedes; silent "
                "rewrites block)")
        if isinstance(event.get("seq"), int):
            seen[event["seq"]] = event


def _collect_order(events, problems):
    stamps, seqs = [], []
    for event in events:
        stamp = _parse_ts(event.get("ts"))
        if stamp is None:
            problems.append(f"event {event.get('kind')} missing/invalid ts")
        else:
            stamps.append(stamp)
        if isinstance(event.get("seq"), int):
            seqs.append(event["seq"])
        else:
            problems.append(f"event {event.get('kind')} missing seq")
    return stamps, seqs


def _verify_chain(events, problems):
    prev, chained = "", 0
    for event in events:
        if "hash" not in event:
            continue
        chained += 1
        if event["hash"] != event_hash(event, prev):
            problems.append("ledger hash chain broken")
            break
        prev = event["hash"]
    return chained == len(events) and chained > 0


def _first(events, kind):
    return next((e for e in events if e.get("kind") == kind), None)


def _index(events, predicate):
    return next((i for i, e in enumerate(events) if predicate(e)), None)


def _gate_index(events, gate):
    return _index(events, lambda e: e.get("kind") == "gate"
                  and e.get("gate") == gate and e.get("status") == "pass")


def _check_preflight_handoff(events, problems):
    preflight = _first(events, "preflight")
    if preflight is None:
        problems.append("preflight missing")
        capabilities = {}
    else:
        capabilities = preflight.get("capabilities", {})
    handoff = _first(events, "handoff")
    if handoff is None:
        problems.append("handoff missing")
    elif not handoff.get("approved") and not handoff.get("provisional"):
        problems.append("handoff unapproved and not labelled provisional")
    return capabilities, handoff


def _check_attestation(events, base_dir, problems):
    """Byte/section-bound attestation. Returns True if part-read."""
    attestation = _first(events, "spec_attestation")
    if attestation is None:
        problems.append("SPEC attestation missing (SPEC.md not proven read)")
        return False
    if not attestation.get("spec_version"):
        problems.append("SPEC attestation missing spec_version")
    if not SHA256_RE.match(str(attestation.get("spec_sha256", ""))):
        problems.append("SPEC attestation missing valid spec_sha256")
    gate0 = _gate_index(events, "G0")
    if gate0 is not None and events.index(attestation) > gate0:
        problems.append("SPEC attestation after G0 (SPEC read too late)")
    spec_entry = {
        "name": "SPEC.md",
        "path": attestation.get("spec_path"),
        "sha256": attestation.get("spec_sha256"),
        "bytes_read": attestation.get(
            "spec_bytes_read", attestation.get("bytes_read")),
        "total_bytes": attestation.get(
            "spec_total_bytes", attestation.get("total_bytes")),
        "sections": attestation.get(
            "spec_sections", attestation.get("sections")),
        "partial_read_provisional": attestation.get(
            "spec_partial_read_provisional",
            attestation.get("partial_read_provisional")),
        "unread_sections": attestation.get(
            "spec_unread_sections",
            attestation.get("unread_sections")),
    }
    partial = _check_attestation_entry(
        spec_entry, "SPEC", base_dir, problems)
    for category, aliases in ATTESTATION_CATEGORIES:
        partial = _check_attestation_category(
            attestation, category, aliases, base_dir,
            problems) or partial
    return partial


def _attestation_none_reason(value):
    if isinstance(value, dict):
        reason = value.get("none_reason") or (
            value.get("reason") if value.get("none") is True else None)
        if reason and str(reason).strip():
            return str(reason).strip()
    return None


def _attestation_entries(value):
    if isinstance(value, dict):
        return value.get("items") or value.get("read")
    return value


def _attestation_entry_ok(entry):
    if not isinstance(entry, dict):
        return False
    name = entry.get("name") or entry.get("path")
    return bool(str(name or "").strip()) and bool(
        SHA256_RE.match(str(entry.get("sha256") or "")))


def _valid_sections(value):
    return isinstance(value, list) and bool(value) and all(
        str(section).strip() for section in value)


def _check_attestation_file(entry, label, base_dir, problems):
    """Open a referenced attestation file: hash and size verified."""
    path = entry.get("path")
    if not path:
        return
    full = path if os.path.isabs(str(path)) else os.path.join(
        base_dir, str(path))
    try:
        with open(full, "rb") as handle:
            data = handle.read()
    except OSError:
        problems.append(
            f"SPEC attestation {label} file {path} cannot be opened "
            "(attestation opens referenced files; a part-read or "
            "invented path blocks)")
        return
    if hashlib.sha256(data).hexdigest() != entry.get("sha256"):
        problems.append(
            f"SPEC attestation {label} file {path} contents do not "
            "match recorded sha256 (attested file changed or hash "
            "hand-filled)")
    total = entry.get("total_bytes")
    if isinstance(total, int) and total != len(data):
        problems.append(
            f"SPEC attestation {label} total_bytes {total} does not "
            f"equal the opened file size {len(data)} (total_bytes "
            "is the real file size, never hand-typed)")


def _check_attestation_entry(entry, label, base_dir, problems):
    """One attested file: bytes, sections, partial honesty.

    Returns True when an explicit partial-read provisional is
    recorded (part-read is provisional, never a full read).
    """
    if not _attestation_entry_ok(entry):
        problems.append(
            f"SPEC attestation {label} entry {entry!r} without "
            "name+sha256 (what was read is attested by name and "
            "hash, not by claim)")
        return False
    name = entry.get("name") or entry.get("path")
    label = f"{label} {name}"
    _check_attestation_file(entry, label, base_dir, problems)
    if not _valid_sections(entry.get("sections")):
        problems.append(
            f"SPEC attestation {label} sections missing or empty "
            "(attestation records the sections covered per file; "
            "a read claim with no sections blocks)")
    return _check_attestation_bytes(entry, label, problems)


def _valid_byte_count(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check_attestation_bytes(entry, label, problems):
    read, total = entry.get("bytes_read"), entry.get("total_bytes")
    if not (_valid_byte_count(read) and _valid_byte_count(total)):
        problems.append(
            f"SPEC attestation {label} without integer bytes_read "
            "and total_bytes (attestation is byte-bound: reading "
            "part of a file never attests as reading it)")
        return False
    if total <= 0 or read <= 0 or read > total:
        problems.append(
            f"SPEC attestation {label} bytes_read {read} of "
            f"total_bytes {total} is impossible (bytes_read is "
            "the bytes actually read, total_bytes the file size)")
        return False
    return _attestation_partial_state(entry, label, read, total,
                                      problems)


def _attestation_partial_state(entry, label, read, total, problems):
    partial = entry.get("partial_read_provisional") is True
    unread = entry.get("unread_sections")
    if read < total:
        if not partial or not _valid_sections(unread):
            problems.append(
                f"SPEC attestation {label} part-read: bytes_read "
                f"{read} of total_bytes {total} without an "
                "explicit partial-read provisional naming the "
                "unread sections (part-read cannot attest as "
                "full read; finish the read or record "
                "partial_read_provisional with unread_sections)")
        return True
    if partial or _valid_sections(unread):
        problems.append(
            f"SPEC attestation {label} claims a partial read "
            "although bytes_read equals total_bytes (partial "
            "state is computed from bytes, never hand-typed)")
    return False


def _check_attestation_category(attestation, category, aliases,
                                base_dir, problems):
    value = next((attestation[name] for name in aliases
                  if name in attestation), None)
    if value is None:
        problems.append(
            f"SPEC attestation missing {category} category (list "
            f"the {category} read, each name+sha256, or an explicit "
            "none-with-reason; a missing category blocks)")
        return False
    if _attestation_none_reason(value):
        return False
    entries = _attestation_entries(value)
    if not isinstance(entries, list) or not entries:
        problems.append(
            f"SPEC attestation {category} is empty without a "
            "none-with-reason (each category lists what was read "
            "as name+sha256, or none with the reason)")
        return False
    partial = False
    for entry in entries:
        if isinstance(entry, dict):
            partial = _check_attestation_entry(
                entry, category, base_dir, problems) or partial
        else:
            problems.append(
                f"SPEC attestation {category} entry {entry!r} "
                "without name+sha256 (what was read is attested "
                "by name and hash, not by claim)")
    return partial


def _artifact_ok(event):
    artifact = event.get("artifact") or {}
    return bool(artifact.get("path")) and bool(
        SHA256_RE.match(str(artifact.get("sha256", ""))))


def _open_artifact(event, base_dir, problems, label):
    """Open the artifact file and verify its contents hash. None=blocked."""
    return _open_artifact_dict(event.get("artifact") or {}, base_dir,
                               problems, label)


def _open_artifact_dict(artifact, base_dir, problems, label):
    artifact = artifact or {}
    path = str(artifact.get("path", ""))
    if not path:
        problems.append(f"{label} artifact path missing")
        return None
    full = path if os.path.isabs(path) else os.path.join(base_dir, path)
    try:
        with open(full, "rb") as handle:
            data = handle.read()
    except OSError:
        problems.append(
            f"{label} artifact {path} cannot be opened "
            "(validator checks contents, not listings)")
        return None
    if hashlib.sha256(data).hexdigest() != artifact.get("sha256"):
        problems.append(
            f"{label} artifact {path} contents do not match recorded "
            "sha256 (artifact changed or hash hand-filled)")
        return None
    return data


def _check_gates(events, problems, through_idx, pending_gate=None):
    passed = set()
    for index, event in enumerate(events):
        if event.get("kind") != "gate" or event.get("status") != "pass":
            continue
        if not _artifact_ok(event):
            problems.append(
                f"gate {event.get('gate')} pass without artifact path+sha256")
            continue
        binding = _binding_problem(
            event, events[:index], f"gate {event.get('gate')} pass")
        if binding:
            problems.append(binding)
            continue
        passed.add(event.get("gate"))
    required = REQUIRED_GATES if through_idx is None \
        else REQUIRED_GATES[:through_idx + 1]
    for gate in required:
        if gate == pending_gate:
            continue
        if gate not in passed:
            problems.append(f"gate {gate} missing pass with artifact")


def _check_gate_sequence(events, problems):
    gates = [(i, e.get("gate"), _parse_ts(e.get("ts")), e.get("seq"))
             for i, e in enumerate(events)
             if e.get("kind") == "gate" and e.get("status") == "pass"]
    order = [g for _, g, _, _ in gates]
    if order != REQUIRED_GATES[:len(order)]:
        problems.append(
            f"gate events out of sequence {order} "
            "(gates are sequential stops, not a batched log)")
    for first, second in zip(gates, gates[1:]):
        _check_gate_pair(events, first, second, problems)


def _check_gate_pair(events, first, second, problems):
    # Timestamps keep ordering duty only (v0.18): a same-second
    # pair with distinct invocation_ids is fast execution, not a
    # batch. Batching is judged by invocation_id sharing in
    # _check_invocation_batching, regardless of sleeps.
    _at_a, gate_a, ts_a, _seq_a = first
    _at_b, gate_b, ts_b, _seq_b = second
    if ts_a is None or ts_b is None:
        return
    if ts_b <= ts_a:
        problems.append(
            f"gate {gate_b} timestamp not after {gate_a} "
            "(gate timestamps are strictly increasing, from "
            "execution)")



def _invocation_id(entry):
    """Invocation evidence: SearchUnsearchable writes invocation_id;
    recorded tool-call id aliases are the same evidence (M6)."""
    for field in INVOCATION_ALIASES:
        value = str((entry or {}).get(field) or "").strip()
        if value:
            return value
    return ""


INVOCATION_KINDS = {"gate", "search", "query"}
MAX_QUERIES_PER_INVOCATION = 5


def _invocation_counts(events, problems):
    gates_by_invocation, queries_by_invocation = {}, {}
    for event in events:
        kind = event.get("kind")
        if kind not in INVOCATION_KINDS:
            continue
        invocation = _invocation_id(event)
        if not invocation:
            problems.append(
                f"{kind} event without invocation_id (batching is "
                "judged by invocation: each gate/query event "
                "records the script-run step that produced it; "
                "missing invocation_id blocks)")
            continue
        if kind == "gate" and event.get("status") == "pass":
            gates_by_invocation.setdefault(invocation, []).append(
                event.get("gate"))
        elif kind in ("search", "query"):
            queries_by_invocation[invocation] = \
                queries_by_invocation.get(invocation, 0) + 1
    return gates_by_invocation, queries_by_invocation


def _check_invocation_batching(events, problems):
    """Batching by invocation/evidence, not by time (v0.18).

    invocation_id names the single script-run step that produced
    the event. More than one gate transition, or more than five
    queries, sharing one invocation_id is one command logging
    many steps - batched however long it slept between writes.
    A gate/query event without invocation_id cannot prove it ran
    as its own step and blocks.
    """
    gates_by, queries_by = _invocation_counts(events, problems)
    for invocation, gates in sorted(gates_by.items()):
        if len(gates) > 1:
            problems.append(
                f"gate transitions {gates} batched in one "
                f"invocation_id {invocation!r} (one command "
                "logging many gates blocks however long it "
                "slept between writes; each gate is its own "
                "execution stop with its own invocation)")
    for invocation, count in sorted(queries_by.items()):
        if count > MAX_QUERIES_PER_INVOCATION:
            problems.append(
                f"{count} queries batched in one invocation_id "
                f"{invocation!r} (more than "
                f"{MAX_QUERIES_PER_INVOCATION} queries in one "
                "script-run step blocks regardless of timestamp "
                "gaps)")


def _validator_run_recorded(events, gate, gate_at, problems):
    next_gate = min(
        (i for i, e in enumerate(events)
         if i > gate_at and e.get("kind") == "gate"
         and e.get("status") == "pass"),
        default=len(events))
    recorded = False
    for run in events[gate_at + 1:next_gate]:
        if run.get("kind") != "validator_run" or \
                run.get("through") != gate or \
                run.get("result") != "pass":
            continue
        binding = _binding_problem(
            run, events[:gate_at + 1],
            f"validator_run --through {gate} pass")
        if binding:
            problems.append(binding)
        else:
            recorded = True
    return recorded


def _check_validator_runs(events, problems, through_idx):
    required = REQUIRED_GATES if through_idx is None \
        else REQUIRED_GATES[:through_idx]
    for gate in required:
        gate_at = _gate_index(events, gate)
        if gate_at is None:
            continue
        if not _validator_run_recorded(events, gate, gate_at,
                                       problems):
            problems.append(
                f"validator --through {gate} pass not recorded before "
                "the next gate (per-gate validator execution required, "
                "not a final-delivery run)")

def _approver_named(event, field):
    name = str(event.get(field, "")).strip()
    return bool(name) and name.lower() not in SELF_ACCEPTORS


def _required_scope_tokens(capabilities, handoff):
    tokens = set()
    if handoff is not None and not handoff.get("approved"):
        tokens.add("provisional_handoff")
    for capability in KIT_BLOCKING_MISSING + ["network", "tools"]:
        if capabilities and not capabilities.get(capability):
            tokens.add(f"degraded:{capability}")
    return tokens


def _check_provisional_acceptance(events, problems, capabilities, handoff):
    required = _required_scope_tokens(capabilities, handoff)
    if not required:
        return
    accept_at = _index(events,
                       lambda e: e.get("kind") == "provisional_acceptance")
    if accept_at is None:
        problems.append(
            "provisional/degraded work without explicit Approver "
            "acceptance (provisional is a state, not permission; "
            f"stop and ask; required scope_tokens {sorted(required)})")
        return
    _check_acceptance_event(events, accept_at, required, problems)


def acceptance_pending(events):
    """Approver must still accept provisional work before any gate.

    The hook uses this so the acceptance picker is not blocked by
    the very acceptance it asks for.
    """
    preflight = _first(events, "preflight")
    if preflight is None:
        return False
    started = _index(events, lambda e: e.get("kind") in
                     ("gate", "generation", "candidate"))
    return started is None \
        and _first(events, "provisional_acceptance") is None \
        and bool(_required_scope_tokens(
            preflight.get("capabilities", {}),
            _first(events, "handoff")))


def _check_acceptance_event(events, accept_at, required, problems):
    event = events[accept_at]
    if not _approver_named(event, "accepted_by"):
        problems.append(
            "provisional acceptance not by a named Approver "
            "(consumer cannot self-grant provisional)")
    tokens = event.get("scope_tokens")
    if not isinstance(tokens, list) or not tokens:
        problems.append(
            "provisional acceptance missing exact scope_tokens "
            "(free-text scope such as 'accepted the brief' does not "
            "cover subagents-off, provisional work, or kit packaging; "
            "approval scope is exact)")
        tokens = []
    allowed = required | {"concept_exploration"}
    for token in tokens:
        if token not in allowed:
            problems.append(
                f"provisional acceptance scope_token {token!r} is not "
                "an exact degraded/provisional scope (scope stretched; "
                "brief, kit, and 'all' are never granted here)")
    missing = required - set(tokens)
    if missing:
        problems.append(
            f"provisional acceptance scope_tokens missing "
            f"{sorted(missing)} (acceptance covers only what it names)")
    first_work = _index(events, lambda e: e.get("kind") in
                        ("gate", "generation", "candidate"))
    if first_work is not None and accept_at > first_work:
        problems.append(
            "provisional acceptance recorded after work started "
            "(acceptance must precede proceeding)")


def _check_brief_signoff(events, problems, through_idx):
    if through_idx is not None and through_idx < 3:
        return
    sign_at = _index(events, lambda e: e.get("kind") == "brief_signoff")
    if sign_at is None:
        problems.append(
            "brief sign-off missing (stop: no divergence/generation "
            "before Approver signs the brief)")
        return
    _brief_signoff_fields(events[sign_at], problems)
    g3_at = _gate_index(events, "G3")
    if g3_at is not None and sign_at > g3_at:
        problems.append("brief sign-off after G3 (sign-off is a stop, "
                        "not a backfill)")
    gen_at = _index(events, lambda e: e.get("kind") in
                    ("generation", "candidate"))
    if gen_at is not None and sign_at > gen_at:
        problems.append("generation before brief sign-off")


def _brief_signoff_fields(event, problems):
    if not _approver_named(event, "signed_by"):
        problems.append("brief sign-off not by a named Approver")
    if not _artifact_ok(event):
        problems.append("brief sign-off without artifact path+sha256")
    tokens = event.get("scope_tokens")
    if tokens is not None and tokens != ["brief"]:
        problems.append(
            "brief sign-off scope_tokens must be exactly ['brief'] "
            "(accepting the brief accepts only the brief)")


def _check_artifact_gates(events, problems, through_idx):
    for kind, gate in ARTIFACT_GATES:
        gate_idx = REQUIRED_GATES.index(gate)
        if through_idx is not None and through_idx < gate_idx:
            continue
        at = _index(events, lambda e, k=kind: e.get("kind") == k
                    and _artifact_ok(e)
                    and (k != "construction_record"
                         or bool(e.get("candidate"))))
        if at is None:
            problems.append(
                f"{kind} artifact missing before {gate} "
                "(mid-run gate, not a delivery note)")
            continue
        gate_at = _gate_index(events, gate)
        if gate_at is not None and at > gate_at:
            problems.append(f"{kind} artifact after {gate} "
                            "(artifact gate is a stop, not a backfill)")


def _norm_hex(value):
    text = str(value).strip().lower()
    if re.fullmatch(r"#[0-9a-f]{3}", text):
        text = "#" + "".join(ch * 2 for ch in text[1:])
    return text if re.fullmatch(r"#[0-9a-f]{6}", text) else None


def _parse_hex(hex_value):
    text = _norm_hex(hex_value).lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def _linear(channel):
    s = channel / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def _encode(value):
    """Linear 0..1 back to an sRGB 0..255 channel, clipped."""
    value = max(0.0, min(1.0, value))
    encoded = value * 12.92 if value <= 0.0031308 \
        else 1.055 * value ** (1 / 2.4) - 0.055
    return round(encoded * 255)


def _luminance(rgb):
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_hex, bg_hex):
    """WCAG contrast ratio recomputed by the validator, no rounding."""
    lum_fg = _luminance(_parse_hex(fg_hex))
    lum_bg = _luminance(_parse_hex(bg_hex))
    hi, lo = max(lum_fg, lum_bg), min(lum_fg, lum_bg)
    return (hi + 0.05) / (lo + 0.05)


def _simulate_cvd(hex_value, kind):
    rgb = [_linear(channel) for channel in _parse_hex(hex_value)]
    out = [_encode(sum(row[i] * rgb[i] for i in range(3)))
           for row in _CVD_MATRICES[kind]]
    return "#{:02x}{:02x}{:02x}".format(*out)


def cvd_ratio(fg_hex, bg_hex):
    """Worst simulated contrast across protan/deutan/tritan screening."""
    return min(contrast_ratio(_simulate_cvd(fg_hex, kind),
                              _simulate_cvd(bg_hex, kind))
               for kind in _CVD_MATRICES)


def _palette_entries(parsed):
    if isinstance(parsed, list):
        return parsed
    if not isinstance(parsed, dict):
        return []
    for key in ("colours", "colors", "palette"):
        if isinstance(parsed.get(key), list):
            return parsed[key]
    return [{"name": k, "hex": v} for k, v in parsed.items()
            if _norm_hex(v)]


def _entry_colour(entry):
    if isinstance(entry, dict):
        hex_value = _norm_hex(entry.get("hex") or entry.get("value")
                              or "")
        if hex_value:
            return str(entry.get("name") or hex_value), hex_value
    elif _norm_hex(entry):
        return _norm_hex(entry), _norm_hex(entry)
    return None


def _palette_from_bytes(data):
    """name -> hex map from a palette artifact (JSON or text)."""
    text = data.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    colours = {}
    for entry in _palette_entries(parsed):
        found = _entry_colour(entry)
        if found:
            colours[found[0]] = found[1]
    if not colours:
        for match in HEX_RE.findall(text):
            colours[_norm_hex(match)] = _norm_hex(match)
    return colours


def _svg_colour_sources(events):
    sources = [(f"{event.get('kind')} SVG", event.get("artifact") or {})
               for event in events]
    _comparison, entries = _comparison_candidates(events)
    sources += [(f"comparison candidate {entry.get('candidate')} SVG",
                 entry.get("artifact") or {}) for entry in entries]
    seen, unique = set(), []
    for label, artifact in sources:
        key = (str(artifact.get("path", "")),
               str(artifact.get("sha256", "")))
        if key not in seen:
            seen.add(key)
            unique.append((label, artifact))
    return unique


def _svg_colours(events, base_dir, problems, colours):
    known = set(colours.values())
    for label, artifact in _svg_colour_sources(events):
        path = str(artifact.get("path", ""))
        if not path.lower().endswith(".svg") or not _artifact_ok(
                {"artifact": artifact}):
            continue
        data = _open_artifact_dict(artifact, base_dir, problems, label)
        if data is None:
            continue
        for match in HEX_RE.findall(data.decode("utf-8", "replace")):
            hex_value = _norm_hex(match)
            if hex_value not in known:
                colours[hex_value] = hex_value
                known.add(hex_value)
    return colours


def _artifact_colours(events, base_dir, problems):
    """Palette colours plus every hex inside opened SVG artifacts."""
    palette = _first(events, "palette")
    colours = {}
    if palette is not None and _artifact_ok(palette):
        data = _open_artifact(palette, base_dir, problems, "palette")
        if data is not None:
            colours = _palette_from_bytes(data)
            if len(set(colours.values())) < 2:
                problems.append(
                    "palette artifact holds fewer than two colours "
                    "(contents checked, colour names alone block)")
    return _svg_colours(events, base_dir, problems, colours)


def _check_separate_pair_lists(events, problems):
    for event in events:
        is_checker = event.get("kind") == "checker" \
            and event.get("name") in CHECKER_THRESHOLDS
        for key in event:
            if "pairs" not in key:
                continue
            if is_checker and key == "pairs":
                continue
            problems.append(
                f"separate pair list {key!r} on {event.get('kind')} "
                "event (pairs parked outside the checker event evade "
                "the floor and block; list every pair in the checker)")


def _resolve_pair(pair, name, colours, problems):
    if not isinstance(pair, dict):
        problems.append(f"checker {name} pair is not an object")
        return None
    fg = colours.get(str(pair.get("fg"))) or _norm_hex(pair.get("fg"))
    bg = colours.get(str(pair.get("bg"))) or _norm_hex(pair.get("bg"))
    if fg is None or bg is None or fg == bg:
        problems.append(
            f"checker {name} pair {pair.get('fg')} on "
            f"{pair.get('bg')} is not two palette colours "
            "(pair names must resolve in the palette artifact)")
        return None
    return frozenset((fg, bg))


def _listed_pairs(event, name, colours, problems):
    listed = {}
    pairs = event.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        problems.append(
            f"checker {name} missing all-pairs list "
            "(pass claim over untested pairs blocks)")
        return listed
    for pair in pairs:
        key = _resolve_pair(pair, name, colours, problems)
        if key is None:
            continue
        if key in listed:
            fg, bg = sorted(key)
            problems.append(f"checker {name} pair {fg} on {bg} listed "
                            "twice")
        listed[key] = pair
    return listed


def _label(colours, hex_value):
    names = [n for n, h in colours.items()
             if h == hex_value and n != hex_value]
    return f"{names[0]} ({hex_value})" if names else hex_value


PAIR_ROLES = {"touching", "meaning", "decorative"}


def _pair_role(pair, name, colours, key, problems):
    """Declared pair role; undeclared pairs stay floored."""
    role = pair.get("role")
    if role is None:
        return "touching"
    if role not in PAIR_ROLES:
        fg, bg = sorted(key)
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} role {role!r} is not touching, "
            "meaning, or decorative (pair role is declared "
            "exactly, or the pair stays floored)")
        return "touching"
    if role == "decorative" and not str(
            pair.get("reason") or "").strip():
        fg, bg = sorted(key)
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} declared decorative without a "
            "reason (a decorative pair names why the colours "
            "never touch and carry no meaning distinction)")
    return role


def _recompute_checker(event, name, colours, problems):
    ratio = contrast_ratio if name == "contrast" else cvd_ratio
    listed = _listed_pairs(event, name, colours, problems)
    required = {frozenset(pair) for pair in
                itertools.combinations(sorted(set(colours.values())), 2)}
    for key in sorted(required - set(listed), key=sorted):
        fg, bg = sorted(key)
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} omitted "
            f"(recomputed {ratio(fg, bg):.2f}; every palette/SVG pair "
            "must be listed, dark-line separation does not exempt)")
    for key in sorted(set(listed) - required, key=sorted):
        fg, bg = sorted(key)
        problems.append(
            f"checker {name} pair {fg} on {bg} not in palette/SVG "
            "artifacts (hand-filled pair list)")
    worst = None
    roles = {}
    floored_colours = set()
    for key, pair in listed.items():
        role = _pair_role(pair, name, colours, key, problems)
        roles[key] = role
        recomputed = _pair_problems(pair, key, name, colours, ratio,
                                    problems, floored=role != "decorative")
        if role != "decorative":
            floored_colours |= set(key)
            worst = recomputed if worst is None else min(
                worst, recomputed)
    _pair_coverage_problems(name, colours, listed, worst,
                            floored_colours, problems)
    _declared_worst(event, name, worst, problems)
    return roles


def _pair_coverage_problems(name, colours, listed, worst,
                            floored_colours, problems):
    if not listed:
        return
    if worst is None:
        problems.append(
            f"checker {name} every pair declared decorative "
            "(at least one touching or meaning pair is floored; "
            "wholesale decorative exemption blocks)")
    for hex_value in sorted(set(colours.values()) - floored_colours):
        problems.append(
            f"checker {name} colour {_label(colours, hex_value)} "
            "declared decorative against every partner "
            "(every colour touches something or the ground; "
            "a colour floored nowhere blocks)")


def _pair_problems(pair, key, name, colours, ratio, problems,
                   floored=True):
    fg, bg = sorted(key)
    recomputed = ratio(fg, bg)
    declared = pair.get("value")
    if not isinstance(declared, (int, float)):
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} missing value "
            "(exemption notes do not replace a value)")
    elif abs(declared - recomputed) > PAIR_TOLERANCE:
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} declared {declared} "
            f"but recomputed {recomputed:.2f} from artifacts "
            "(hand-filled checker values block)")
    if floored and recomputed < CHECKER_THRESHOLDS[name]:
        problems.append(
            f"checker {name} pair {_label(colours, fg)} on "
            f"{_label(colours, bg)} recomputed "
            f"{recomputed:.2f} below {CHECKER_THRESHOLDS[name]} "
            "(any pair below the floor blocks packaging)")
    return recomputed


def _declared_worst(event, name, worst, problems):
    declared = event.get("value")
    if not isinstance(declared, (int, float)):
        problems.append(f"checker {name} missing value")
    elif worst is not None and abs(declared - worst) > PAIR_TOLERANCE:
        problems.append(
            f"checker {name} claimed {declared} but worst recomputed "
            f"floored pair is {worst:.2f} (false pass claim; "
            "checker value is the worst touching/meaning pair)")


def _valid_checker_skips(events, problems):
    """Explicit provisional skips: tool + reason + Approver acceptance."""
    skips = {}
    for event in events:
        if event.get("kind") != "checker_skip":
            continue
        tool = str(event.get("tool", "")).strip().lower()
        if tool not in CHECKER_RUN_TOOLS:
            problems.append(
                f"checker_skip tool {tool!r} is not one of "
                f"{CHECKER_RUN_TOOLS} (a skipped checker is named "
                "exactly)")
            continue
        valid = True
        if not str(event.get("reason", "")).strip():
            problems.append(
                f"checker_skip {tool} without a reason (a provisional "
                "skip names the tool and why it was skipped)")
            valid = False
        if event.get("provisional") is not True:
            problems.append(
                f"checker_skip {tool} not marked provisional (skipping "
                "a checker is provisional work, never a silent pass)")
            valid = False
        if not _approver_named(event, "accepted_by"):
            problems.append(
                f"checker_skip {tool} without Approver acceptance "
                "(provisional is a state, not permission; the "
                "consumer cannot self-grant a checker skip)")
            valid = False
        if valid:
            skips[tool] = event
    return skips


def _check_checker_run_evidence(event, name, base_dir, problems):
    """A checker pass is a recorded run, not hand-computed values."""
    tool = str(event.get("tool", "")).strip()
    if os.path.basename(tool.replace("\\", "/")) != "checkers.py":
        problems.append(
            f"checker {name} tool {tool!r} is not bundled "
            "checkers.py (an own-script checker run does not "
            "satisfy a finalist; run logo-maker/checkers/checkers.py "
            "or record a provisional checker_skip)")
    if not tool or event.get("result") != "pass" \
            or not _artifact_ok(event):
        problems.append(
            f"checker {name} hand-computed values alone block: "
            "checker-run evidence requires the tool that ran, an "
            "artifact path+sha256, and result pass (or an explicit "
            "provisional checker_skip naming tool, reason, and "
            "Approver acceptance)")
        return
    data = _open_artifact(event, base_dir, problems, f"checker {name}")
    if data is None:
        return
    try:
        content = json.loads(data.decode("utf-8"))
    except ValueError:
        return
    if isinstance(content, dict):
        if content.get("result") not in (None, "pass"):
            problems.append(
                f"checker {name} artifact result is not pass "
                "(the recorded run did not pass)")
        if content.get("tool") != tool:
            problems.append(
                f"checker {name} artifact tool does not match the "
                "ledger tool (checker-run evidence names one run; "
                "the artifact records tool checkers.py)")


def _checker_before_selection(events, name, problems):
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    checker_at = _index(events, lambda e: e.get("kind") == "checker"
                        and e.get("name") == name)
    if select_at is not None and checker_at is not None \
            and checker_at > select_at:
        problems.append(
            f"checker {name} recorded after selection (checker-run "
            "evidence precedes preference and selection)")


def _check_construction_checker(events, base_dir, problems, skips,
                                comparison):
    matches = [e for e in events if e.get("kind") == "checker"
               and e.get("name") == "construction"]
    if not matches:
        if "construction" not in skips:
            problems.append(
                "checker construction missing (construction checker "
                "run recorded as tool + artifact path+sha256 + result "
                "before selection, or an explicit provisional "
                "checker_skip naming tool, reason, and Approver "
                "acceptance; hand-computed values alone block)")
        return
    if len(matches) > 1:
        problems.append(
            "checker construction split across events (one recorded "
            "construction checker run covers every candidate)")
        return
    event = matches[0]
    _check_checker_run_evidence(event, "construction", base_dir,
                                problems)
    _checker_before_selection(events, "construction", problems)
    covered = {str(c) for c in event.get("candidates") or []}
    candidate_ids = {str(c.get("candidate")) for c in
                     (comparison or {}).get("candidates", [])}
    if candidate_ids and not candidate_ids <= covered:
        problems.append(
            "checker construction does not cover every comparison "
            f"candidate (missing {sorted(candidate_ids - covered)}; "
            "construction evidence is per candidate, before "
            "selection)")


def _checker_candidate_coverage(event, name, comparison, problems):
    candidate_ids = {str(c.get("candidate")) for c in
                     (comparison or {}).get("candidates", [])
                     if isinstance(c, dict) and c.get("candidate")}
    covered = {str(c) for c in event.get("candidates") or []}
    if candidate_ids and not candidate_ids <= covered:
        problems.append(
            f"checker {name} does not cover every finalist "
            f"(missing {sorted(candidate_ids - covered)}; every "
            "finalist is contrast- and CVD-checked before the "
            "picker, not only the recommended option)")


def _role_divergence_problem(role_maps, problems):
    if len(role_maps) == 2 and role_maps["contrast"] != \
            role_maps["cvd"]:
        problems.append(
            "checker pair role declarations diverge between "
            "contrast and cvd (identical role map in both checker "
            "events; exempting a pair only where it fails blocks)")


def _check_checkers(events, base_dir, problems, comparison=None):
    _check_separate_pair_lists(events, problems)
    skips = _valid_checker_skips(events, problems)
    colours = _artifact_colours(events, base_dir, problems)
    role_maps = {}
    for name in CHECKER_THRESHOLDS:
        matches = [e for e in events if e.get("kind") == "checker"
                   and e.get("name") == name]
        if not matches:
            if comparison and comparison.get("candidates"):
                problems.append(
                    f"checker {name} does not cover every finalist "
                    "(missing checker run; a checker_skip is "
                    "provisional exploration only and never "
                    "satisfies a finalist picker)")
            elif name not in skips:
                problems.append(
                    f"checker {name} missing (checker-run evidence: "
                    "tool + artifact path+sha256 + result before "
                    "selection, or an explicit provisional "
                    "checker_skip naming tool, reason, and Approver "
                    "acceptance)")
            continue
        if len(matches) > 1:
            problems.append(
                f"checker {name} split across {len(matches)} events "
                "(one checker event lists every pair; split lists "
                "evade the floor)")
            continue
        _check_checker_run_evidence(matches[0], name, base_dir, problems)
        _checker_candidate_coverage(matches[0], name, comparison,
                                    problems)
        _checker_before_selection(events, name, problems)
        if len(set(colours.values())) >= 2:
            role_maps[name] = _recompute_checker(
                matches[0], name, colours, problems)
    _role_divergence_problem(role_maps, problems)
    _check_construction_checker(events, base_dir, problems, skips,
                                comparison)
    return skips


def _search_claimed(events, capabilities):
    if capabilities and capabilities.get("search"):
        return True
    for event in events:
        if event.get("searchunsearchable_loaded") \
                or event.get("searchunsearchable_used"):
            return True
        if event.get("kind") == "search" \
                and event.get("method") == "searchunsearchable":
            return True
    return False


def _check_search(events, problems, capabilities, base_dir, through_idx):
    claimed = _search_claimed(events, capabilities)
    substituted = [e for e in events if e.get("kind") == "search"
                   and e.get("method") in ("web_search", "web")]
    if claimed and substituted:
        problems.append(
            "web search substituted for SearchUnsearchable "
            "(web search is not a substitute; label provisional or "
            "run SearchUnsearchable and record its diagnostic)")
    if not claimed:
        return
    if through_idx is not None and through_idx < 4:
        return
    diag_at = _index(events, lambda e: e.get("kind") == "search_diagnostic")
    if diag_at is None:
        problems.append(
            "SearchUnsearchable claimed but no search_diagnostic "
            "artifact recorded (downloaded/part-read is not loaded; "
            "without the diagnostic the run is provisional)")
        return
    _check_diagnostic(events, diag_at, base_dir, problems)


def _check_diagnostic(events, diag_at, base_dir, problems):
    event = events[diag_at]
    g4_at = _gate_index(events, "G4")
    if g4_at is not None and diag_at > g4_at:
        problems.append("search_diagnostic after G4 (search evidence "
                        "must precede divergence exit)")
    claim_at = _index(events, lambda e:
                      e.get("searchunsearchable_loaded")
                      or e.get("searchunsearchable_used"))
    if claim_at is not None and claim_at < diag_at:
        problems.append(
            "SearchUnsearchable claimed loaded before its diagnostic "
            "artifact (claiming loaded without diagnostic blocks)")
    if not _artifact_ok(event):
        problems.append("search_diagnostic without artifact path+sha256")
        return
    data = _open_artifact(event, base_dir, problems, "search_diagnostic")
    if data is None:
        return
    try:
        counts = json.loads(data.decode("utf-8"))
    except ValueError:
        problems.append("search_diagnostic artifact is not JSON counts")
        return
    _diagnostic_counts(event, counts, problems)
    _check_round_log(event, counts, base_dir, problems)


# Canonical SearchUnsearchable round_log schema: type is query, page,
# or event; kind is a subfield (query: text/image/chart; event kinds
# include provisional). Aliases mirror round_log.py normalize_event.
ROUND_LOG_TYPE_ALIASES = {"text": "query", "search": "query",
                          "open": "page"}
ROUND_LOG_KIND_ALIASES = {"text": "query", "search": "query",
                          "image": "query", "chart": "query",
                          "page": "page", "open": "page"}
ROUND_LOG_EVENT_KINDS = {"phase", "gap", "provisional", "blocked",
                         "saturation", "depth_override", "note",
                         "category", "relation", "script",
                         "decision", "presentation", "attestation",
                         "sections_read", "depth_offer", "mode",
                         "out_of_scope", "covered_elsewhere",
                         "human_summary", "human_summary_opt_out",
                         "vocabulary_orbit"}
STUFFED_REJECTED_KINDS = {"stuffed_query_rejected",
                          "stuffed_rejected", "intake_rejected"}


def _round_log_type(entry):
    raw_type = str(entry.get("type", "")).strip().lower()
    raw_kind = str(entry.get("kind", "")).strip().lower()
    if raw_type in ("query", "page", "event"):
        return raw_type, raw_kind
    if raw_type in ROUND_LOG_TYPE_ALIASES:
        return ROUND_LOG_TYPE_ALIASES[raw_type], raw_kind
    if raw_type in ROUND_LOG_EVENT_KINDS:
        return "event", raw_type
    if raw_kind in ROUND_LOG_KIND_ALIASES:
        return ROUND_LOG_KIND_ALIASES[raw_kind], raw_kind
    if raw_kind in ROUND_LOG_EVENT_KINDS:
        return "event", raw_kind
    return raw_type, raw_kind


def _round_log_entries(data, problems):
    text = data.decode("utf-8", errors="replace").strip()
    if not text:
        problems.append("round_log artifact is empty (no search "
                        "evidence; counts cannot be computed)")
        return []
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    if isinstance(parsed, list):
        return [e for e in parsed if isinstance(e, dict)]
    entries = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            problems.append("round_log artifact has a non-JSON line "
                            "(round_log is JSONL; counts cannot be "
                            "computed from prose)")
            return []
        if isinstance(entry, dict):
            entries.append(entry)
    return entries


def _duplicate_query_ids(entries):
    """Ids of typed queries beside signed recorder queries.

    Upstream 2.5.4: in hook enforcement the recorder already wrote
    every host search it saw, so an unsigned typed query is a
    duplicate copy, excluded from counts and named, never counted
    toward searches, categories, or depth.
    """
    typed = _rl_typed(entries)
    enforcement = ""
    for entry, entry_type, kind in typed:
        if entry_type == "event" and kind == "attestation":
            enforcement = str(entry.get("enforcement")
                              or "").strip().lower()
    queries = [e for e, t, _k in typed if t == "query"]
    signed = [q for q in queries if _signed(q)]
    if enforcement != "hook" or not signed:
        return set()
    return {id(q) for q in queries if not _signed(q)}


def _computed_counts(entries):
    computed = {field: 0 for field in DIAGNOSTIC_COUNTS}
    duplicates = _duplicate_query_ids(entries)
    for entry in entries:
        entry_type, kind = _round_log_type(entry)
        if entry_type == "query" and id(entry) not in duplicates:
            computed["searches"] += 1
        elif entry_type == "page":
            if str(entry.get("status") or "opened").strip().lower() \
                    == "opened":
                computed["pages_opened"] += 1
        elif entry_type == "event" and kind == "provisional":
            computed["provisional_claims"] += 1
        if kind in STUFFED_REJECTED_KINDS:
            computed["stuffed_queries_rejected"] += 1
    return computed



def _rl_stamp(entry):
    stamp = _parse_ts(entry.get("at") or entry.get("ts") or "")
    if stamp is None:
        return None
    if stamp.tzinfo is not None:
        stamp = stamp.astimezone(UTC).replace(tzinfo=None)
    return stamp


def _rl_typed(entries):
    return [(entry,) + _round_log_type(entry) for entry in entries]


def _rl_integrity(typed, problems):
    previous_seq, previous_at = 0, None
    for index, (entry, _type, _kind) in enumerate(typed, start=1):
        seq = entry.get("seq")
        if not isinstance(seq, int) or isinstance(seq, bool):
            problems.append(
                f"round_log event {index} missing integer seq "
                "(SearchUnsearchable 2.3.6 round-log schema: every "
                "event carries seq, type, at, depth)")
        elif seq <= previous_seq:
            problems.append(
                f"round_log event {index} seq {seq} not after "
                f"{previous_seq} (round log integrity)")
        else:
            previous_seq = seq
        depth = entry.get("depth")
        if not isinstance(depth, int) or isinstance(depth, bool) \
                or depth < 1:
            problems.append(
                f"round_log event {index} missing integer depth "
                "from 1 (SearchUnsearchable 2.3.6 round-log schema)")
        stamp = _rl_stamp(entry)
        if stamp is None:
            problems.append(
                f"round_log event {index} missing valid at timestamp "
                "(timestamps come from execution)")
            continue
        if previous_at is not None and stamp < previous_at:
            problems.append(
                f"round_log event {index} timestamp out of order "
                "(batch/backfilled round log blocks)")
        previous_at = stamp


def _rl_execution(typed, problems):
    queries = [e for e, t, _k in typed if t == "query"]
    executed = 0
    for index, query in enumerate(queries, start=1):
        missing = []
        results = query.get("results")
        if not isinstance(results, int) or isinstance(results, bool) \
                or results < 0:
            missing.append("results count")
        if _parse_ts(query.get("executed_at") or "") is None:
            missing.append("executed_at")
        if missing:
            problems.append(
                f"round_log query {index} missing execution evidence: "
                + ", ".join(missing)
                + " (execution_evidence floor: a logged query is "
                "intention until results and executed_at prove "
                "execution)")
        else:
            executed += 1
    return len(queries), executed


def _rl_stamps(typed, entry_type):
    return [stamp for entry, kind, _k in typed if kind == entry_type
            and (stamp := _rl_stamp(entry)) is not None]


def _uniform_spacing(stamps):
    """Sleep-paced typing dodge (2.3.6): five or more consecutive
    near-identical short query gaps is a script sleeping between
    typed lines, not sequential host search."""
    gaps = [(b - a).total_seconds()
            for a, b in zip(stamps, stamps[1:])]
    for start in range(len(gaps) - 4):
        window = gaps[start:start + 5]
        mean = sum(window) / len(window)
        if not 0.3 < mean <= 5.0:
            continue
        if max(window) - min(window) > 0.25:
            continue
        variance = sum((g - mean) ** 2 for g in window) / len(window)
        if variance ** 0.5 / mean > 0.06:
            continue
        return True
    return False


def _rl_batch(typed, problems):
    """Round-log batching per 2.3.6 schema (v0.22).

    The round invocation_id is one generated id for the whole
    log, so sharing it is honest, not batched. Batch-written
    means timestamps no sequential execution produces: more
    than five queries within one second, page events within
    0.2 seconds, or uniform-spacing sleep-paced query gaps.
    """
    batch = False
    queries = _rl_stamps(typed, "query")
    for index in range(len(queries) - 5):
        span = (queries[index + 5] - queries[index]).total_seconds()
        if span <= 1.0:
            batch = True
            problems.append(
                f"round_log batch_written: 6 queries within "
                f"{span:.3f}s (limit 5 per 1s; log as events "
                "happen, sequentially)")
            break
    pages = _rl_stamps(typed, "page")
    for first, second in zip(pages, pages[1:]):
        span = (second - first).total_seconds()
        if 0 <= span <= 0.2:
            batch = True
            problems.append(
                f"round_log batch_written: page events within "
                f"{span:.3f}s (sequential opens need more than "
                "0.2s)")
            break
    if _uniform_spacing(queries):
        batch = True
        problems.append(
            "round_log uniform_spacing_dodge: queries spaced "
            "uniformly at a short interval (sleep-paced log "
            "writing, not sequential host search; batch_written)")
    return batch


def _rl_invocation(typed, problems):
    """One generated invocation_id on every round-log event."""
    ids = sorted({inv for entry, _t, _k in typed
                  if (inv := _invocation_id(entry))})
    missing = sum(1 for entry, _t, _k in typed
                  if not _invocation_id(entry))
    issues = []
    if missing:
        issues.append(f"{missing} events missing invocation_id")
    if len(ids) > 1:
        issues.append(
            f"multiple invocation_id values in one log: {ids}")
    if issues:
        problems.append(
            "round_log invocation_id_evidence floor: "
            + "; ".join(issues)
            + " (one generated invocation_id per round log, "
            "inherited by every event, never typed; missing or "
            "mixed ids block)")
    return (ids[0] if len(ids) == 1 else ""), ids, issues


PAGE_METHODS = ("extract_page", "host_fetch", "browser_load")
HOST_PAGE_METHODS = ("host_fetch", "browser_load")


def _page_opened(entry):
    return str(entry.get("status") or "opened").lower() == "opened"


def _page_method(entry):
    return str(entry.get("method") or "")


def _rl_page_methods(typed, problems):
    """Page method labelled; host_fetch caps at supported."""
    pages = [e for e, t, _k in typed if t == "page"]
    issues = [
        f"page {i} method {e.get('method')!r} is not "
        "extract_page, host_fetch, or browser_load"
        for i, e in enumerate(pages, start=1)
        if e.get("method")
        and str(e["method"]) not in PAGE_METHODS]
    if issues:
        problems.append(
            "round_log page_method_labelled floor: "
            + "; ".join(issues)
            + " (page method is extract_page, host_fetch, or browser_load)")
    opened = [e for e in pages if _page_opened(e)]
    host_fetch = sum(1 for e in opened
                     if _page_method(e) == "host_fetch")
    host_pages = sum(1 for e in opened
                     if _page_method(e) in HOST_PAGE_METHODS)
    ceiling = ("supported" if opened
               and host_pages == len(opened) else "verified")
    return host_fetch, ceiling, issues


def _query_executed(entry):
    results = entry.get("results")
    return (isinstance(results, int)
            and not isinstance(results, bool) and results >= 0
            and _parse_ts(entry.get("executed_at") or "") is not None)


def _parent_log_refs(typed):
    return sorted({str(e["parent_log"]) for e, _t, _k in typed
                   if str(e.get("parent_log") or "").strip()})


def _resolve_parent_log(ref, log_dir, base_dir):
    # Upstream: parent_log names the parent file; a relative ref is
    # resolved beside the branch log first, then the ledger dir.
    if os.path.isabs(ref):
        return ref if os.path.isfile(ref) else None
    for root in (log_dir, base_dir, "."):
        candidate = os.path.join(root or ".", ref)
        if os.path.isfile(candidate):
            return candidate
    return None


def _parent_entries(typed, log_dir=".", base_dir="."):
    """Opened parent log entries, or named problems.

    A parent_log reference alone inherits nothing: the file must be
    opened. Missing/unreadable parents give branch evidence only
    plus a parent_log_problems issue.
    """
    entries, issues = [], []
    for ref in _parent_log_refs(typed):
        path = _resolve_parent_log(ref, log_dir, base_dir)
        if path is None:
            issues.append(
                f"parent log {ref} not found; branch log cannot "
                "inherit parent layers")
            continue
        try:
            with open(path, "rb") as handle:
                data = handle.read()
        except OSError:
            issues.append(f"parent log {ref} cannot be opened")
            continue
        sink = []
        found = _round_log_entries(data, sink)
        if sink or not found:
            issues.append(f"parent log {ref} has no readable entries")
            continue
        entries.extend(found)
    return entries, issues


# Category tree depth (SearchUnsearchable 2.5.4, category_tree):
# parents set the layer, never a typed number.
CLOSING_KINDS = ("saturation", "out_of_scope", "covered_elsewhere")


def _cat_key(value):
    return " ".join(str(value or "").split()).casefold()


def _cat_name(entry):
    return str(entry.get("category")
               or entry.get("message") or "").strip()


def _tree_declare(nodes, entry):
    """Add one category event to the tree; return a problem or ''."""
    name = _cat_name(entry)
    parent = _cat_key(entry.get("parent"))
    known = nodes.get(_cat_key(name))
    if known:
        if parent and parent != known["parent"]:
            return (f"category {name!r} already sits under "
                    f"{known['parent'] or 'the main topic'!r}; "
                    "use a distinct name")
        return ""
    if parent:
        if parent not in nodes:
            nodes[_cat_key(name)] = _tree_node(name, "", 1)
            return (f"category {name!r} names unknown parent "
                    f"{entry.get('parent')!r}")
        nodes[_cat_key(name)] = _tree_node(
            name, parent, nodes[parent]["layer"] + 1)
        return ""
    nodes[_cat_key(name)] = _tree_node(name, "", 1)
    label = entry.get("depth", 1)
    if isinstance(label, int) and label > 1:
        return (f"category {name!r} is labelled layer {label} "
                "but names no parent, so it is a main category")
    return ""


def _tree_node(name, parent, layer):
    return {"name": name, "parent": parent, "layer": layer,
            "searched": False, "opened": False, "saturated": False,
            "out_of_scope": False, "covered_elsewhere": False}


def _node_evidenced(node):
    return node["searched"] and node["opened"]


def _node_status(node):
    if node["out_of_scope"]:
        return "out_of_scope"
    if not _node_evidenced(node) and node["covered_elsewhere"]:
        return "covered_elsewhere"
    if not _node_evidenced(node):
        return ("not_searched" if not node["searched"]
                else "no_page_opened")
    return "saturated" if node["saturated"] else "searched"


def _tree_declarations(every, executed):
    nodes, problems = {}, []
    for entry, _t, kind in every:
        if kind == "category" and _cat_name(entry):
            problem = _tree_declare(nodes, entry)
            if problem:
                problems.append(problem)
    for query in executed:
        if _cat_key(query.get("category")):
            problem = _tree_declare(nodes, {
                "category": query["category"],
                "depth": query.get("depth", 1)})
            if problem:
                problems.append(problem)
    return nodes, problems


def _tree_evidence(nodes, every, executed):
    for query in executed:
        if _cat_key(query.get("category")):
            nodes[_cat_key(query["category"])]["searched"] = True
    used = set()  # one opened page is evidence for one category
    for entry, entry_type, _k in every:
        if entry_type != "page" or not _page_opened(entry):
            continue
        node = nodes.get(_cat_key(entry.get("category")))
        url = str(entry.get("url"))
        if node and url not in used:
            used.add(url)
            node["opened"] = True


def _tree_closings(nodes, every):
    problems = []
    for entry, _t, kind in every:
        if kind not in CLOSING_KINDS or not entry.get("category"):
            continue
        node = nodes.get(_cat_key(entry["category"]))
        if node is None:
            problems.append(
                f"{kind} names unknown category "
                f"{entry['category']!r}")
        elif kind == "saturation":
            node["saturated"] = True
        else:
            node[kind] = True
    return problems


def _branch_only(nodes, typed):
    own = {_cat_key(e.get("category") or e.get("message"))
           for e, t, k in typed
           if t == "query" or k == "category"}
    keep = set()
    for name in own:
        while name and name in nodes and name not in keep:
            keep.add(name)
            name = nodes[name]["parent"]
    return {name: node for name, node in nodes.items()
            if name in keep}


def _build_tree(typed, parent_typed):
    """The category tree with its evidence, and what is wrong.

    Mirrors upstream category_tree.build over parent + branch
    events; a branch log answers for its own categories and their
    ancestors only.
    """
    every = list(parent_typed) + list(typed)
    executed = [e for e, t, _k in every
                if t == "query" and _query_executed(e)]
    nodes, problems = _tree_declarations(every, executed)
    _tree_evidence(nodes, every, executed)
    problems.extend(_tree_closings(nodes, every))
    if parent_typed:
        nodes = _branch_only(nodes, typed)
    return nodes, problems


def _open_branches(nodes, goal):
    """Categories still owed work before the goal layer."""
    parents = {node["parent"] for node in nodes.values()}
    owed = []
    for name, node in sorted(nodes.items(),
                             key=lambda item: item[1]["layer"]):
        if node["out_of_scope"] or node["layer"] > goal:
            continue
        if not _node_evidenced(node):
            owed.append(
                f"{node['name']}: "
                f"{_node_status(node).replace('_', ' ')}")
        elif node["layer"] < goal and not node["saturated"] \
                and name not in parents:
            owed.append(
                f"{node['name']}: not split into subcategories")
    return owed


def _reached_depth(nodes):
    depth = 0
    while (any(n["layer"] == depth + 1 and _node_evidenced(n)
               and not n["out_of_scope"] for n in nodes.values())
           and not _open_branches(nodes, depth + 1)):
        depth += 1
    return depth


def _deepest_chain(nodes):
    best = 0
    for node in nodes.values():
        step = node
        while step and _node_evidenced(step):
            step = nodes.get(step["parent"])
        if step is None:
            best = max(best, node["layer"])
    return best


def _target_value(entry):
    value = entry.get("target_depth")
    if isinstance(value, int) and not isinstance(value, bool) \
            and value > 0:
        return value
    return 0


def _target_depth(typed):
    """Latest target_depth declared; lowering needs a reason."""
    target, problems = 0, []
    for entry, entry_type, kind in typed:
        value = _target_value(entry) if entry_type == "event" else 0
        if not value:
            continue
        lowered = kind == "mode" and target and value < target
        if lowered and not str(entry.get("reason") or "").strip():
            problems.append(
                f"target depth lowered from {target} to {value} "
                "without a reason (lowering the declared depth "
                "needs what the user said)")
        target = value
    return target, problems


def _asserted_depth(typed, counts, nodes):
    # Depth on a mode/override/offer event is permission, not a
    # claim; only queries, pages, and category events assert.
    depths = [e["depth"] for e, t, k in typed
              if (t != "event" or k == "category")
              and isinstance(e.get("depth"), int)
              and not isinstance(e.get("depth"), bool)]
    asserted = max(depths) if depths else 0
    claimed = counts.get("asserted_depth")
    if isinstance(claimed, int) and claimed > asserted:
        asserted = claimed
    if nodes:
        asserted = max(asserted, 1)
    return asserted


def _depth_goal_problems(typed, asserted, computed, target, owed):
    problems = []
    if asserted > computed:
        problems.append(
            f"round_log asserted search depth {asserted} above "
            f"computed depth {computed} (category tree: every "
            "category in a layer needs its own executed search "
            "and opened page, every category above split, "
            "saturated, or out_of_scope; depth_open_branches: "
            + (", ".join(owed) or "none")
            + "; asserted above computed is provisional and "
            "blocks)")
    if target > computed and owed:
        problems.append(
            f"round_log target depth {target} not reached: "
            f"computed depth {computed}, depth_open_branches: "
            + ", ".join(owed)
            + " (open branches stay owed; covered_elsewhere is "
            "named and still owed, never a close)")
    goal = max(asserted, target)
    override = any(k == "depth_override"
                   for _e, t, k in typed if t == "event")
    if goal > 4 and not override:
        problems.append(
            f"round_log depth {goal} above soft cap 4 without "
            "a recorded depth_override event (target depth is "
            "declared on the mode event; above 4 needs the "
            "warning, explicit go-ahead, and a recorded "
            "override, or provisional)")
    return problems


def _depth_result(computed, target, owed):
    if not target:
        return "no target depth declared"
    if computed >= target:
        return "reached"
    return ("incomplete" if owed
            else "stopped early: nothing left to split")


def _empty_tree_depth(typed, counted, nodes, tree_problems):
    """No categories: full rounds owe a tree, light rounds depth 1."""
    if nodes:
        return None
    searched = any(t == "query" and _query_executed(e)
                   for e, t, _k in counted)
    opened = any(t == "page" and _page_opened(e)
                 for e, t, _k in counted)
    if not (searched or opened):
        return None
    full = any(k == "mode" and _mode_value(e) == "full"
               for e, t, k in typed if t == "event")
    if full:
        tree_problems.append("full round logged no categories")
        return None
    return 1


def _rl_depth(typed, counted, counts, problems, parent_typed=()):
    """Category-tree depth recomputed (2.5.4). Returns info dict."""
    nodes, tree_problems = _build_tree(counted, parent_typed)
    computed = _reached_depth(nodes)
    empty = _empty_tree_depth(typed, counted, nodes, tree_problems)
    if empty is not None:
        computed = empty
    asserted = _asserted_depth(typed, counts, nodes)
    target, target_problems = _target_depth(typed)
    tree_problems.extend(target_problems)
    owed = _open_branches(nodes, target or asserted)
    if tree_problems:
        problems.append(
            "round_log depth_problems floor: "
            + "; ".join(tree_problems)
            + " (Search depth is a tree: category parents set "
            "the layer, open branches stay owed, and typed "
            "duplicates never count beside signed recorder "
            "queries)")
    problems.extend(_depth_goal_problems(
        typed, asserted, computed, target, owed))
    return {"asserted": asserted, "computed": computed,
            "target": target, "owed": owed,
            "depth_problems": tree_problems,
            "result": _depth_result(computed, target, owed),
            "deepest": _deepest_chain(nodes),
            "tree": [{"category": n["name"], "layer": n["layer"],
                      "status": _node_status(n),
                      "parent": nodes[n["parent"]]["name"]
                      if n["parent"] in nodes else ""}
                     for n in nodes.values()]}


def _orbit_scripts_required(blob):
    # Phonetic orbit is name work only; vocabulary orbit (changed
    # words, same topic) must not demand the phonetic script.
    name_blob = blob.replace("vocabulary orbit", "").replace(
        "vocabulary_orbit", "")
    required = []
    if any(term in name_blob for term in
           ("phonetic", "name orbit", "brand orbit", "handle orbit")):
        required.append("phonetic_orbit")
    if any(term in blob for term in
           ("axis pack", "axis_pack", "mode full")):
        required.append("axis_pack_check")
    return required


def _required_scripts(typed):
    queries = [e for e, t, _k in typed if t == "query"]
    pages = [e for e, t, _k in typed if t == "page"]
    required = ["query_intake", "round_log"] if queries else []
    if any(_page_opened(p) and (_page_method(p) or "extract_page")
           not in HOST_PAGE_METHODS for p in pages):
        required.append("extract_page")
    blob = " ".join(str(e.get(f, "")) for e, _t, _k in typed
                    for f in ("message", "category", "query")).lower()
    required.extend(_orbit_scripts_required(blob))
    if any(k == "provisional" for _e, t, k in typed if t == "event"):
        required.append("provisional_ledger")
    return required


def _evidenced_scripts(typed):
    evidenced = ["round_log"] if typed else []
    for entry, _t, kind in typed:
        if kind != "script":
            continue
        name = str(entry.get("script")
                   or entry.get("message") or "").lower()
        name = name.replace(".py", "").strip().split()[0] \
            if name.strip() else ""
        if name and name not in evidenced:
            evidenced.append(name)
    return evidenced


def _rl_scripts(typed, problems):
    evidenced = _evidenced_scripts(typed)
    missing = [name for name in _required_scripts(typed)
               if name not in evidenced]
    if missing:
        problems.append(
            "round_log missing_scripts: " + ", ".join(missing)
            + " (required-scripts evidence: evidenced by script "
            "events or named missing; missing makes the diagnostic "
            "provisional and blocks)")
    return missing


def _presentation_mode_issues(presentations):
    issues = []
    for index, note in enumerate(presentations, start=1):
        mode = str(note.get("presentation_mode")
                   or note.get("mode") or "")
        if mode not in ("native_picker", "plain_fallback"):
            issues.append(
                f"round_log presentation {index} mode {mode!r} is "
                "not native_picker or plain_fallback "
                "(presentation contract)")
        elif mode == "plain_fallback" and not str(
                note.get("fallback_reason", "")).strip():
            issues.append(
                f"round_log presentation {index} plain_fallback "
                "without explicit fallback_reason (host lacks "
                "native picker; plain text only as named fallback)")
    return issues


def _rl_presentation(typed, problems, audience=""):
    """Picker is human-only (2.3.5): ai_consumer gets structured
    fields and no picker; human decisions need presentation."""
    presentations = [e for e, t, k in typed
                     if t == "event" and k == "presentation"]
    decisions = [e for e, t, k in typed
                 if t == "event" and k == "decision"]
    issues = _presentation_mode_issues(presentations)
    if audience == "ai_consumer" and presentations:
        issues.append(
            "round_log interactive picker presented to "
            "ai_consumer audience (presentation_contract floor: "
            "AI consumers receive structured fields, no picker; "
            "the calling skill owns presentation)")
    if audience != "ai_consumer" \
            and len(decisions) > len(presentations):
        issues.append(
            f"round_log {len(decisions)} decision events but only "
            f"{len(presentations)} presentation events "
            "(presentation contract: decisions use the native "
            "picker or a named plain fallback)")
    problems.extend(issues)
    return issues


CORE_SECTIONS = ("trigger_modes", "presentation_contract", "phase_0",
                 "phase_1", "phase_2", "phase_3", "phase_4",
                 "phase_5", "provisional_ledger",
                 "merged_intake_extraction")
EXPECTED_SEARCH_VERSION = "2.5.4"
AUDIENCES = ("human", "ai_consumer")
CONCLUSION_STATUSES = ("verified", "supported", "provisional")


def _version_tuple(value):
    core = str(value or "").strip().lstrip("v").split("-", 1)[0]
    core = core.split("+", 1)[0]
    parts = core.split(".")
    if not core or not all(part.isdigit() for part in parts):
        return None
    return tuple(int(part) for part in parts)


def _is_older(version, floor):
    width = max(len(version), len(floor))
    return ((version + (0,) * width)[:width]
            < (floor + (0,) * width)[:width])


def _expected_search_version(note):
    """The log is model-written: it may raise the floor, not lower it."""
    declared = str(note.get("expected_version")
                   or EXPECTED_SEARCH_VERSION)
    parsed = _version_tuple(declared)
    if parsed is not None and \
            parsed < _version_tuple(EXPECTED_SEARCH_VERSION):
        return EXPECTED_SEARCH_VERSION
    return declared


def _rl_attestation(typed, problems):
    events = [e for e, t, k in typed
              if t == "event" and k == "attestation"]
    if not events:
        problems.append(
            "round_log missing attestation event (skill_version_"
            "attestation floor: loaded SearchUnsearchable version "
            "versus expected, or the run is provisional)")
        return "", EXPECTED_SEARCH_VERSION, False, True, ""
    note = events[-1]
    loaded = str(note.get("skill_version")
                 or note.get("version") or "")
    expected = _expected_search_version(note)
    loaded_t, expected_t = _version_tuple(loaded), _version_tuple(expected)
    if loaded_t is None or expected_t is None:
        problems.append(
            f"round_log attestation version loaded={loaded!r} "
            f"expected={expected!r} unparseable "
            "(skill_version_attestation floor)")
        return loaded, expected, False, True, str(
            note.get("enforcement") or "").strip().lower()
    stale = _is_older(loaded_t, expected_t)
    if stale:
        problems.append(
            f"round_log skill version {loaded} stale below "
            f"expected {expected} (skill_version_attestation "
            "floor; stale copy is provisional and blocks)")
    return _rl_enforcement(note, loaded, expected, stale, problems)


def _rl_enforcement(note, loaded, expected, stale, problems):
    enforcement = str(note.get("enforcement") or "").strip().lower()
    if enforcement not in ("none", "hook"):
        problems.append(
            f"round_log enforcement {enforcement!r} not declared "
            "as none or hook on attestation event "
            "(enforcement_declared floor: hook means a host hook "
            "records or blocks tool calls, none means evidence "
            "is model-typed and provisional)")
        return loaded, expected, stale, True, enforcement
    return loaded, expected, stale, stale, enforcement


def _rl_intake(typed, problems):
    queries = [e for e, t, _k in typed if t == "query"]
    issues = []
    for index, query in enumerate(queries, start=1):
        gate = query.get("intake_gate")
        recorded = gate is True or str(gate or "").strip().lower() \
            in ("passed", "pass", "ok", "exit_0", "0") \
            or query.get("intake_gate_exit") == 0
        if not recorded:
            issues.append(f"query {index} missing intake_gate evidence")
    if issues:
        problems.append(
            "round_log intake_gate_evidence floor: "
            + "; ".join(issues)
            + " (intake gate passed per query, or provisional)")
    return len(queries) - len(issues), issues


def _section_slug(value):
    return "_".join(str(value).strip().lower()
                    .replace("-", " ").split())


def _sections_from(entry):
    raw = entry.get("sections") or entry.get("message") or ""
    items = raw if isinstance(raw, list) else \
        str(raw).replace(";", ",").split(",")
    return [slug for slug in (_section_slug(i) for i in items) if slug]


def _rl_sections(typed, problems):
    read = []
    for entry, entry_type, kind in typed:
        if entry_type == "event" and kind == "sections_read":
            read.extend(s for s in _sections_from(entry)
                        if s not in read)
    unread = [s for s in CORE_SECTIONS if s not in read]
    if unread:
        problems.append(
            "round_log core_sections_read floor: core sections "
            "unread: " + ", ".join(unread)
            + " (core sections read, or the run is provisional)")
    return read, unread


def _declared_audience(typed):
    audience = ""
    for entry, _t, _k in typed:
        raw = str(entry.get("audience") or "").strip().lower()
        if raw in ("ai", "consumer", "ai-consumer"):
            raw = "ai_consumer"
        if raw:
            audience = raw
    return audience


def _human_summary_issues(note, status, evidence_provisional,
                          page_ceiling="verified"):
    issues = []
    if status not in CONCLUSION_STATUSES:
        issues.append(
            f"round_log conclusions_status {status!r} is "
            "not verified, supported, or provisional "
            "(human_conclusion floor)")
    if not str(note.get("next_step") or "").strip():
        issues.append(
            "round_log human_summary without next_step "
            "and owner (human_conclusion floor)")
    if evidence_provisional and status != "provisional":
        issues.append(
            "round_log provisional evidence but "
            f"conclusions_status is {status!r}, not "
            "provisional (human_conclusion floor: a "
            "summary stronger than its evidence blocks)")
    if page_ceiling == "supported" and status == "verified":
        issues.append(
            "round_log page evidence is host_fetch only "
            "(supported at best) but conclusions_status is "
            "verified (host_fetch pages cap conclusions at "
            "supported)")
    first = str(note.get("message") or "").splitlines()[0:1]
    if status == "provisional" and not (
            first and "provisional" in first[0].lower()):
        issues.append(
            "round_log provisional conclusions must say "
            "provisional in the first line of the human "
            "summary (human_conclusion floor)")
    return issues


def _rl_audience(typed, evidence_provisional, problems,
                 page_ceiling="verified"):
    """Phase 5 audience + human conclusion floors (2.3.6).

    Mirrors round_log.py audience_problems: audience injected on
    attestation/audience event (aliases ai/consumer/ai-consumer
    normalize to ai_consumer); undeclared fails human_conclusion.
    Human rounds need human_summary with weakest
    conclusions_status, provisional first line when provisional,
    and next_step with owner. AI consumer rounds need no summary.
    """
    audience = _declared_audience(typed)
    summaries = [e for e, t, k in typed
                 if t == "event" and k == "human_summary"]
    present = bool(summaries)
    opt_out = any(k == "human_summary_opt_out"
                  for _e, t, k in typed if t == "event")
    status = str(summaries[-1].get("conclusions_status") or "") \
        if present else ""
    issues = []
    if audience not in AUDIENCES:
        issues.append(
            f"round_log audience {audience!r} not declared as "
            "human or ai_consumer (human_conclusion floor: "
            "audience is an injected attribute on the "
            "attestation or an audience event, never guessed)")
    elif audience == "human" and not present and not opt_out:
        issues.append(
            "round_log human audience without human_summary "
            "event (human_conclusion floor: Phase 5 "
            "conclusions first, evidence layer attached)")
    elif audience == "human":
        issues.extend(_human_summary_issues(
            summaries[-1], status, evidence_provisional,
            page_ceiling))
    problems.extend(issues)
    return audience, present, status, opt_out, issues


def _rl_claimed(counts, recomputed, problems):
    for field, value in recomputed.items():
        if field in counts and counts[field] != value:
            problems.append(
                f"search_diagnostic claimed {field}={counts[field]!r} "
                f"does not match round_log recomputed {value!r} "
                "(claimed summaries are recomputed, never hand-typed)")


def _evidence_provisional(typed, batch, missing, executed, logged,
                          asserted, computed, attest_bad,
                          intake_issues, sections_unread,
                          invocation_issues=(), page_issues=(),
                          enforcement="", depth_issues=(),
                          duplicate_issues=()):
    flags = (batch, missing, executed < logged,
             asserted > computed, attest_bad, intake_issues,
             sections_unread, invocation_issues, page_issues,
             depth_issues, duplicate_issues,
             enforcement == "none",
             any(k == "provisional" for _e, t, k in typed
                 if t == "event"))
    return bool(any(flags))


def _needs_signature(entry, entry_type):
    # Blocked pages are named gaps (robots fail-closed), hand-logged
    # honestly; only opened host pages and queries need a signature.
    return entry_type == "query" or (
        entry_type == "page" and _page_opened(entry)
        and str(entry.get("method") or "") in HOST_PAGE_METHODS)


def _signed(entry):
    return str(entry.get("source") or "") == "hook_recorder" \
        and bool(str(entry.get("sig") or "").strip())


SEARCH_MODES = ("skip", "light", "full")


def _mode_value(entry):
    return str(entry.get("mode") or entry.get("message")
               or "").strip().lower()


def _mode_step(entry, index, first_query, history):
    """One mode event: (mode or None, issues)."""
    mode = _mode_value(entry)
    if mode not in SEARCH_MODES:
        return None, [f"mode {mode!r} is not skip, light, or full"]
    issues = []
    if history and SEARCH_MODES.index(mode) < \
            SEARCH_MODES.index(history[-1]) and not str(
                entry.get("reason") or "").strip():
        issues.append(f"mode lowered from {history[-1]} to "
                      f"{mode} without a reason")
    if first_query is not None and index > first_query \
            and not history:
        issues.append(
            "mode declared after the first query (mode arms "
            "the round: declare mode full before searching)")
    return mode, issues


def _rl_mode(typed, problems):
    """2.4.0 trigger mode: declared first, arms the hooks.

    Mirrors upstream mode_evidence (latest wins, bad value and
    lowered-without-reason are problems), plus the logo floor:
    a design round is full mode declared before searching, so
    undeclared/skip/light or a query before the mode event is
    provisional here even though upstream only shows undeclared.
    """
    history, issues = [], []
    first_query = next((i for i, (_e, t, _k) in enumerate(typed)
                        if t == "query"), None)
    for index, (entry, entry_type, kind) in enumerate(typed):
        if entry_type != "event" or kind != "mode":
            continue
        mode, step = _mode_step(entry, index, first_query, history)
        issues.extend(step)
        if mode:
            history.append(mode)
    mode = history[-1] if history else "undeclared"
    if mode != "full":
        issues.append(
            f"mode {mode} is not full (a logo design round "
            "declares mode full before searching; skip/light/"
            "undeclared stays provisional)")
    if issues:
        problems.append(
            "round_log mode_problems floor: " + "; ".join(issues)
            + " (Search mode arms the round: mode full is "
            "declared before searching, a lowered mode needs a "
            "reason, and enforcement hook is declared only "
            "after a signed event is seen)")
    return mode, history, issues

def _rl_hook_evidence(typed, enforcement, problems):
    """2.3.9 hook_evidence_source: hook mode signs evidence."""
    if enforcement != "hook":
        return []
    if not any(_signed(entry) for entry, _t, _k in typed):
        issues = ["enforcement hook declared but no signed "
                  "event seen (declare hook only after a "
                  "recorder-signed event)"]
        problems.append(
            "round_log hook_evidence_source floor: " + issues[0])
        return issues
    issues = [
        f"event {index} {entry_type} unsigned in hook mode"
        for index, (entry, entry_type, _k) in enumerate(typed, 1)
        if _needs_signature(entry, entry_type)
        and not _signed(entry)]
    if issues:
        problems.append(
            "round_log hook_evidence_source floor: "
            + "; ".join(issues[:6])
            + " (hook mode requires recorder-signed events, "
            "source hook_recorder plus sig; typed duplicates and "
            "pre-2.3.9 unsigned hook rounds are provisional, "
            "never back-signed)")
    return issues


def _rl_parent_log(typed, problems, file_issues=()):
    """2.3.8 branch logs inherit parent events by reference."""
    refs = _parent_log_refs(typed)
    if not refs:
        return []
    issues = list(file_issues)
    kinds = {k for _e, t, k in typed if t == "event"}
    missing = [k for k in ("attestation", "sections_read")
               if k not in kinds]
    if not _declared_audience(typed):
        missing.append("audience")
    if missing:
        issues.append(
            "branch log references parent_log but inherited "
            + ", ".join(missing) + " not present in this log")
    for issue in issues:
        problems.append(
            "round_log parent_log_problems: " + issue
            + " (check with the parent log or the branch round "
            "is provisional)")
    return issues


def _rl_duplicates(typed, enforcement, problems):
    """Typed duplicates beside signed queries (2.5.4 floor)."""
    queries = [e for e, t, _k in typed if t == "query"]
    signed = [q for q in queries if _signed(q)]
    if enforcement != "hook" or not signed:
        return list(typed), [], len(signed), 0
    duplicates = [q for q in queries if not _signed(q)]
    issues = [
        f"duplicate typed query {i}: signed recorder evidence "
        "is present, typed copy excluded from counts"
        for i, q in enumerate(queries, start=1)
        if not _signed(q)]
    if issues:
        problems.append(
            "round_log no_typed_duplicate_queries floor: "
            + "; ".join(issues)
            + " (duplicate_query_problems: typed duplicates "
            "never count beside signed recorder queries)")
    drop = {id(q) for q in duplicates}
    counted = [item for item in typed if id(item[0]) not in drop]
    return counted, issues, len(signed), len(duplicates)


def _depth_claimed(depth, duplicate_issues, duplicate_count,
                   signed_queries):
    return {
        "target_depth": depth["target"],
        "depth_result": depth["result"],
        "depth_open_branches": depth["owed"],
        "depth_problems": depth["depth_problems"],
        "deepest_branch": depth["deepest"],
        "category_tree": depth["tree"],
        "duplicate_query_problems": duplicate_issues,
        "duplicate_typed_queries": duplicate_count,
        "signed_queries": signed_queries,
    }


def _check_round_log_236(entries, counts, pages_opened, problems,
                         log_dir=".", base_dir="."):
    """SearchUnsearchable 2.5.4 floors recomputed from round_log."""
    typed = _rl_typed(entries)
    parent_entries, parent_file_issues = _parent_entries(
        typed, log_dir, base_dir)
    parent_typed = _rl_typed(parent_entries)  # branch tree join
    _rl_integrity(typed, problems)
    loaded, expected, stale, attest_bad, enforcement = \
        _rl_attestation(typed, problems)
    counted, duplicate_issues, signed_queries, duplicate_count = \
        _rl_duplicates(typed, enforcement, problems)
    logged = sum(1 for _e, t, _k in typed if t == "query")
    _counted_logged, executed = _rl_execution(counted, problems)
    batch = _rl_batch(counted, problems)
    invocation_id, invocation_ids, invocation_issues = \
        _rl_invocation(typed, problems)
    host_fetch_pages, page_ceiling, page_issues = _rl_page_methods(
        typed, problems)
    depth = _rl_depth(typed, counted, counts, problems, parent_typed)
    asserted, computed = depth["asserted"], depth["computed"]
    missing = _rl_scripts(counted, problems)
    mode, mode_history, mode_issues = _rl_mode(typed, problems)
    hook_issues = _rl_hook_evidence(typed, enforcement, problems)
    parent_issues = _rl_parent_log(typed, problems, parent_file_issues)
    with_intake, intake_issues = _rl_intake(counted, problems)
    sections_read, sections_unread = _rl_sections(typed, problems)
    depth_issues = depth["depth_problems"] + (
        depth["owed"] if depth["target"] > computed else [])
    evidence_provisional = _evidence_provisional(
        typed, batch, missing, executed, _counted_logged,
        asserted, computed, attest_bad, intake_issues,
        sections_unread, invocation_issues, page_issues,
        enforcement, depth_issues, duplicate_issues)
    audience, summary_present, conclusions, opt_out, \
        audience_issues = _rl_audience(
            typed, evidence_provisional, problems, page_ceiling)
    presentation_issues = _rl_presentation(typed, problems, audience)
    provisional = bool(evidence_provisional or audience_issues
                       or presentation_issues or hook_issues
                       or parent_issues or mode_issues
                       or duplicate_issues)
    _rl_claimed(counts, {
        "logged_queries": logged, "executed_queries": executed,
        "asserted_depth": asserted, "computed_depth": computed,
        "batch_written": batch,
        "missing_scripts": missing,
        "diagnostic_status": "provisional" if provisional
        else "evidenced",
        "attested_skill_version": loaded,
        "expected_skill_version": expected,
        "skill_version_stale": stale,
        "queries_with_intake_gate": with_intake,
        "intake_problems": intake_issues,
        "sections_read": sections_read, "sections_unread": sections_unread,
        "audience": audience,
        "human_summary_present": summary_present,
        "conclusions_status": conclusions,
        "audience_problems": audience_issues,
        "human_summary_opt_out": opt_out,
        "invocation_id": invocation_id, "invocation_ids": invocation_ids,
        "invocation_problems": invocation_issues,
        "enforcement": enforcement,
        "host_fetch_pages": host_fetch_pages,
        "page_evidence_ceiling": page_ceiling,
        "page_method_problems": page_issues,
        "uniform_spacing_dodge": any(
            "uniform_spacing_dodge" in p for p in problems),
        "hook_evidence_problems": hook_issues,
        "mode": mode, "mode_history": mode_history,
        "mode_problems": mode_issues,
        "parent_log_problems": parent_issues,
        **_depth_claimed(depth, duplicate_issues,
                         duplicate_count, signed_queries),
    }, problems)


def _round_log_dir(round_log, base_dir):
    log_path = str((round_log or {}).get("path", ""))
    return os.path.dirname(
        log_path if os.path.isabs(log_path)
        else os.path.join(base_dir, log_path))


def _check_round_log_counts(event, counts, computed, problems):
    for field in DIAGNOSTIC_COUNTS:
        if counts.get(field) != computed[field]:
            problems.append(
                f"search_diagnostic {field}={counts.get(field)!r} does "
                f"not match round_log computed count {computed[field]} "
                "(search counts are computed from the round_log "
                "artifact, never hand-filled)")
        if field in event and event[field] != computed[field]:
            problems.append(
                f"search_diagnostic ledger {field} does not match "
                "round_log computed count")
    if computed["searches"] < 1 or computed["pages_opened"] < 1:
        problems.append(
            "round_log shows zero searches/pages opened "
            "(downloaded or part-read, never run: not loaded)")


def _check_round_log(event, counts, base_dir, problems):
    round_log = event.get("round_log")
    if not isinstance(round_log, dict) or not _artifact_ok(
            {"artifact": round_log}):
        problems.append(
            "search_diagnostic without round_log artifact path+sha256 "
            "(search counts are computed from the round_log artifact; "
            "hand-filled diagnostic counts do not pass)")
        return
    data = _open_artifact({"artifact": round_log}, base_dir, problems,
                          "round_log")
    if data is None:
        return
    entries = _round_log_entries(data, problems)
    if not entries:
        if not any("round_log" in problem for problem in problems):
            problems.append("round_log artifact has no entries "
                            "(downloaded or part-read, never run)")
        return
    computed = _computed_counts(entries)
    _check_round_log_counts(event, counts, computed, problems)
    log_dir = _round_log_dir(round_log, base_dir)
    _check_round_log_236(
        entries, counts, computed["pages_opened"], problems,
        log_dir, base_dir)


def _diagnostic_counts(event, counts, problems):
    for field in DIAGNOSTIC_COUNTS:
        value = counts.get(field)
        if not isinstance(value, int) or value < 0:
            problems.append(
                f"search_diagnostic artifact missing count {field}")
        elif field in event and event[field] != value:
            problems.append(
                f"search_diagnostic {field} in ledger does not match "
                "artifact counts")
    if counts.get("searches", 0) < 1 or counts.get("pages_opened", 0) < 1:
        problems.append(
            "search_diagnostic shows zero searches/pages opened "
            "(downloaded or part-read, never run: not loaded)")


def _check_comparison(events, problems):
    comparison = _first(events, "comparison")
    if comparison is None:
        problems.append(
            "comparison event missing (equal-fidelity comparison "
            "required before selection/packaging)")
        return None
    if str(comparison.get("judged_by", "")).strip().lower() \
            in SELF_ACCEPTORS:
        problems.append(
            "comparison judged by the orchestrator/generator "
            "(orchestrator never judges its own shortlist)")
    candidates = comparison.get("candidates")
    if not isinstance(candidates, list) or len(candidates) < 2:
        problems.append("comparison needs at least two candidates")
        return comparison
    treatments = [_candidate_treatment(entry, problems)
                  for entry in candidates]
    if any(t != treatments[0] for t in treatments[1:]):
        problems.append(
            "comparison invalid: unequal fidelity treatment across "
            f"candidates {treatments} (same redraw/wordmark/tier for "
            "every candidate or the comparison is blocked)")
    return comparison


def _candidate_treatment(entry, problems):
    treatment = entry.get("treatment") or {}
    for field in ("redraw", "wordmark", "tier"):
        if field not in treatment:
            problems.append(
                f"comparison candidate {entry.get('candidate')} "
                f"treatment missing {field}")
    if not _artifact_ok(entry):
        problems.append(
            f"comparison candidate {entry.get('candidate')} "
            "without artifact path+sha256")
    return treatment


def _candidate_proof(events, entry, field_names, event_kinds,
                     deadline_at):
    """Proof artifact from the candidate record or a prior proof event."""
    for field in field_names:
        artifact = entry.get(field)
        if isinstance(artifact, dict) and artifact.get("path"):
            return artifact, entry.get(field + "_px", artifact.get("px"))
    for i, event in enumerate(events):
        if deadline_at is not None and i >= deadline_at:
            break
        if event.get("kind") in event_kinds and \
                str(event.get("candidate")) == str(entry.get("candidate")):
            return event.get("artifact") or {}, event.get("px")
    return None, None


def _check_candidate_evidence(events, comparison, base_dir, problems):
    """AI lettering rebuild + micro/one-colour proofs, per candidate."""
    if not comparison:
        return
    comparison_at = events.index(comparison)
    verdict_at = _index(events, lambda e: e.get("kind") == "judge_verdict")
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    deadlines = [i for i in (verdict_at, select_at) if i is not None]
    deadline_at = min(deadlines) if deadlines else None
    if deadline_at is not None and comparison_at > deadline_at:
        problems.append(
            "comparison recorded after judge verdict/selection "
            "(equal-fidelity comparison and its proofs precede "
            "preference and selection)")
    for entry in comparison.get("candidates") or []:
        _check_lettering(events, entry, comparison_at, base_dir, problems)
        _check_candidate_proofs(events, entry, deadline_at, base_dir,
                                problems)


def _rebuild_for(events, entry, comparison_at):
    rebuild = entry.get("deterministic_rebuild")
    method = entry.get("rebuild_method")
    if isinstance(rebuild, dict):
        return rebuild, method
    for event in events[:comparison_at]:
        if event.get("kind") == "deterministic_rebuild" and \
                str(event.get("candidate")) == str(entry.get("candidate")):
            return event.get("artifact") or {}, event.get("method")
    return None, method


def _check_lettering(events, entry, comparison_at, base_dir, problems):
    candidate = entry.get("candidate")
    source = str(entry.get("lettering_source", "")).strip().lower()
    if source not in LETTERING_SOURCES:
        problems.append(
            f"comparison candidate {candidate} without a declared "
            "lettering_source (none/typeset/vector_redraw/"
            "ai_generated; undeclared lettering cannot enter "
            "comparison)")
        return
    ai_lettering = source == "ai_generated" or any(
        entry.get(flag) for flag in AI_LETTERING_FLAGS)
    if not ai_lettering:
        return
    rebuild, method = _rebuild_for(events, entry, comparison_at)
    if not isinstance(rebuild, dict) or not _artifact_ok(
            {"artifact": rebuild}):
        problems.append(
            f"comparison candidate {candidate} carries AI-generated "
            "lettering/wordmark/Arabic with no deterministic rebuild "
            "artifact (AI lettering is exploration only; a typeset "
            "licensed-font or vector-redraw rebuild with path+sha256 "
            "is required before comparison/selection)")
        return
    _check_rebuild_artifact(entry, rebuild, method, base_dir, problems)


def _check_rebuild_artifact(entry, rebuild, method, base_dir, problems):
    candidate = entry.get("candidate")
    if str(method or rebuild.get("method", "")).strip().lower() \
            not in REBUILD_METHODS:
        problems.append(
            f"comparison candidate {candidate} deterministic rebuild "
            "method must be typeset_licensed_font or vector_redraw "
            "(re-rendering AI lettering is not a rebuild)")
    if rebuild.get("path") == (entry.get("artifact") or {}).get("path"):
        problems.append(
            f"comparison candidate {candidate} deterministic rebuild "
            "is the AI hero artifact itself (the rebuild is a new "
            "deterministic artifact, not the AI lettering)")
    _open_artifact_dict(rebuild, base_dir, problems,
                        f"candidate {candidate} deterministic rebuild")


def _check_candidate_proofs(events, entry, deadline_at, base_dir,
                            problems):
    candidate = entry.get("candidate")
    micro, micro_px = _candidate_proof(
        events, entry, ("micro_artifact",), ("micro_proof",),
        deadline_at)
    if not micro or not _artifact_ok({"artifact": micro}):
        problems.append(
            f"comparison candidate {candidate} without a micro "
            "(16px) proof artifact before judge verdict/selection "
            "(equal fidelity: every candidate is proven at micro "
            "size before preference, not only the winner after)")
    else:
        if micro_px != 16:
            problems.append(
                f"comparison candidate {candidate} micro proof is "
                f"not declared 16px (px={micro_px!r}; the micro "
                "proof is the 16px derivation)")
        _open_artifact_dict(micro, base_dir, problems,
                            f"candidate {candidate} micro proof")
    one_colour, _ = _candidate_proof(
        events, entry,
        ("one_colour_artifact", "one_color_artifact"),
        ("one_colour_proof", "one_color_proof"), deadline_at)
    if not one_colour or not _artifact_ok({"artifact": one_colour}):
        problems.append(
            f"comparison candidate {candidate} without a one-colour "
            "proof artifact before judge verdict/selection (equal "
            "fidelity: every candidate is proven in one colour "
            "before preference, not only the winner after)")
    else:
        _open_artifact_dict(one_colour, base_dir, problems,
                            f"candidate {candidate} one-colour proof")


FORBIDDEN_PACKET_KEYS = {
    "rationale", "preference", "preferences", "prior_score",
    "prior_scores", "score", "scores", "incumbent", "verdict",
    "recommendation", "recommended", "selected", "selection",
    "generator", "author", "orchestrator_verdict", "exposure",
}
DESIGN_TYPES = {"letterform", "monogram", "wordmark-led", "wordmark",
                "abstract", "pictorial", "emblem", "seal",
                "negative-space", "combination", "hybrid"}


def _packet_forbidden_keys(node, found):
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).strip().lower() in FORBIDDEN_PACKET_KEYS:
                found.add(str(key).strip().lower())
            _packet_forbidden_keys(value, found)
    elif isinstance(node, list):
        for item in node:
            _packet_forbidden_keys(item, found)
    return found


def _check_sealing(events, problems):
    """Sealing level per room/judge; blind only when truly fresh."""
    for event in events:
        _check_event_sealing(event, events, problems)


def _blind_claim_unearned(event, events, level):
    return event.get("blind") is True \
        and level != "fresh_context" \
        and _computed_blind(event, events) is not True


def _check_event_sealing(event, events, problems):
    kind = event.get("kind")
    level = event.get("sealing_level")
    if level is not None and level not in SEALING_LEVELS:
        problems.append(
            f"{kind} sealing_level {level!r} is not "
            "fresh_context/inherited_context/same_context "
            "(sealing level is recorded honestly per room/judge)")
        return
    if kind in SEALED_KINDS and level is None:
        problems.append(
            f"{kind} without sealing_level (record "
            "fresh_context, inherited_context, or same_context; "
            "a room/judge that inherits parent context is not "
            "blind and must not be sealed by claim)")
        return
    if _blind_claim_unearned(event, events, level):
        problems.append(
            f"{kind} claims blind with sealing_level "
            f"{level!r} (blind only if fresh_context plus a "
            "blind packet; inherited_context and same_context "
            "must disclose not blind)")
    if level in ("inherited_context", "same_context") and \
            kind in SEALED_KINDS and \
            event.get("not_blind_disclosed") is not True:
        problems.append(
            f"{kind} sealing_level {level} without "
            "not_blind_disclosed (inherited/same context is not "
            "blind; disclose it on the event itself)")


VERDICT_FILE_KEYS = ("verdict", "ranking", "result", "outcome",
                     "reader", "judge", "context", "sealing_level",
                     "reader_context", "unprimed", "primed",
                     "candidate_sha256", "candidate_hashes")


def _deep_values(node, key, found):
    if isinstance(node, dict):
        for name, value in node.items():
            if str(name).strip().lower() == key:
                found.append(value)
            _deep_values(value, key, found)
    elif isinstance(node, list):
        for item in node:
            _deep_values(item, key, found)
    return found


def _verdict_file_fields(data):
    """Fields inside a verdict artifact file (JSON or text)."""
    text = data.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(text)
    except ValueError:
        parsed = None
    fields = {}
    if isinstance(parsed, (dict, list)):
        for key in VERDICT_FILE_KEYS:
            values = _deep_values(parsed, key, [])
            if values:
                fields[key] = values
        return fields
    for key in ("verdict", "ranking", "result", "outcome",
                "reader", "judge", "context", "sealing_level"):
        match = re.search(
            rf"(?im)^\s*{key}\s*[:=]\s*(.+?)\s*$", text)
        if match:
            fields[key] = [match.group(1).strip()]
    lowered = text.lower()
    if re.search(r"\bunprimed\b|\bnot primed\b|"
                 r"\bno prior (?:context|scores|preference)\b",
                 lowered):
        fields["unprimed"] = [True]
    elif re.search(r"(?im)^\s*primed\s*[:=]\s*true\b", text):
        fields["primed"] = [True]
    return fields


def _norm_ranking(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value
                if str(item).strip()]
    if isinstance(value, str):
        return [part.strip() for part in
                re.split(r"[,>]", value) if part.strip()]
    return []


def _verdict_artifact(event):
    artifact = event.get("verdict_artifact") or event.get("artifact")
    return artifact if isinstance(artifact, dict) else {}


def _open_verdict_file(event, label, base_dir, problems):
    artifact = _verdict_artifact(event)
    if not _artifact_ok({"artifact": artifact}):
        problems.append(
            f"{label} is inline-only: no verdict artifact file "
            "path+sha256 (verdicts are file-bound; the outcome "
            "must exist inside a verdict file the validator "
            "opens and hash-verifies, never only as a ledger "
            "claim)")
        return None
    data = _open_artifact_dict(artifact, base_dir, problems,
                               f"{label} verdict")
    if data is None:
        return None
    return _verdict_file_fields(data)


def _judge_file_outcomes(fields):
    verdicts = [str(v).strip() for v in fields.get("verdict", [])
                if str(v).strip()]
    rankings = [_norm_ranking(v) for v in fields.get("ranking", [])]
    return verdicts, [r for r in rankings if r]


def _check_judge_verdict_file(event, base_dir, problems):
    fields = _open_verdict_file(event, "judge_verdict", base_dir,
                                problems)
    if fields is None:
        return
    file_verdicts, file_rankings = _judge_file_outcomes(fields)
    if not file_verdicts and not file_rankings:
        problems.append(
            "judge_verdict verdict/ranking absent from its "
            "verdict file (the outcome must exist inside the "
            "file, not only inline in the ledger)")
        return
    _check_inline_verdict(event, file_verdicts, problems)
    _check_inline_ranking(event, file_rankings, problems)
    _check_file_judge(event, fields, problems)


def _check_inline_verdict(event, file_verdicts, problems):
    inline = str(event.get("verdict") or "").strip()
    if inline and inline.lower() not in [
            v.lower() for v in file_verdicts]:
        problems.append(
            f"judge_verdict inline verdict {inline!r} does not "
            "match the verdict inside its verdict file "
            f"{file_verdicts} (file-bound verdict; the ledger "
            "claim never overrides the file)")


def _check_inline_ranking(event, file_rankings, problems):
    inline = _norm_ranking(event.get("ranking"))
    if inline and inline not in file_rankings:
        problems.append(
            f"judge_verdict inline ranking {inline} does not "
            "match the ranking inside its verdict file "
            f"{file_rankings} (file-bound verdict)")


def _check_file_judge(event, fields, problems):
    file_judges = [str(v).strip() for v in fields.get("judge", [])
                   if str(v).strip()]
    judge = str(event.get("judge") or "").strip()
    if file_judges and judge and judge not in file_judges:
        problems.append(
            f"judge_verdict judge {judge!r} does not match the "
            f"judge named inside its verdict file {file_judges}")


def _cold_read_outcomes(fields):
    return [str(v).strip().lower() for key in
            ("result", "outcome", "verdict")
            for v in fields.get(key, []) if str(v).strip()]


def _check_cold_read_outcome(fields, problems):
    outcomes = _cold_read_outcomes(fields)
    if not outcomes:
        problems.append(
            "type_fit_cold_read outcome absent from its verdict "
            "file (a cold-read pass the reader never gave is "
            "invented; the reader outcome must exist inside "
            "the file)")
    elif "pass" not in outcomes:
        problems.append(
            f"type_fit_cold_read verdict file outcome "
            f"{outcomes} is not pass (the file outcome governs, "
            "not the inline ledger claim)")


def _check_cold_read_reader(event, fields, problems):
    reader = str(event.get("reader") or "").strip()
    file_readers = [str(v).strip() for v in
                    fields.get("reader", []) if str(v).strip()]
    if not file_readers:
        problems.append(
            "type_fit_cold_read verdict file shows no reader "
            "identity (the file names who cold-read the mark)")
    elif reader and reader not in file_readers:
        problems.append(
            f"type_fit_cold_read reader {reader!r} does not "
            f"match the reader inside its verdict file "
            f"{file_readers}")
    contexts = [str(v).strip() for key in
                ("context", "sealing_level", "reader_context")
                for v in fields.get(key, []) if str(v).strip()]
    if not contexts:
        problems.append(
            "type_fit_cold_read verdict file shows no reader "
            "context (the file records the context the reader "
            "read in: fresh, inherited, or same)")


def _declared_true(values):
    return any(v is True or str(v).lower() in
               ("true", "yes", "unprimed") for v in values)


def _check_cold_read_unprimed(fields, problems):
    if _declared_true(fields.get("primed", [])):
        problems.append(
            "type_fit_cold_read reader was primed (a primed "
            "reader is not a cold read; the verdict file must "
            "declare the reader unprimed)")
    elif not _declared_true(fields.get("unprimed", [])):
        problems.append(
            "type_fit_cold_read verdict file has no unprimed "
            "declaration (the reader declares they were not "
            "primed with rationale, preference, or scores)")


def _check_cold_read_file(event, base_dir, problems):
    fields = _open_verdict_file(event, "type_fit_cold_read",
                                base_dir, problems)
    if fields is None:
        return
    _check_cold_read_outcome(fields, problems)
    _check_cold_read_reader(event, fields, problems)
    _check_cold_read_unprimed(fields, problems)


def _check_verdict_files(events, base_dir, problems):
    """Every verdict/cold-read event is bound to its file."""
    for event in events:
        if event.get("kind") == "judge_verdict":
            _check_judge_verdict_file(event, base_dir, problems)
        elif event.get("kind") == "type_fit_cold_read":
            _check_cold_read_file(event, base_dir, problems)


def _computed_diagnostic(events, base_dir):
    """(diagnostic_status, batch_written) recomputed, or Nones."""
    diagnostic = _first(events, "search_diagnostic")
    round_log = (diagnostic or {}).get("round_log")
    if not isinstance(round_log, dict):
        return None, None
    data = _silent_artifact_bytes(round_log, base_dir)
    if data is None:
        return None, None
    entries = _round_log_entries(data, [])
    if not entries:
        return None, None
    typed = _rl_typed(entries)
    sink = []
    _loaded, _expected, _stale, attest_bad, enforcement = \
        _rl_attestation(typed, sink)
    counted, duplicate_issues, _signed_n, _dup_n = \
        _rl_duplicates(typed, enforcement, sink)
    logged, executed = _rl_execution(counted, sink)
    batch = _rl_batch(counted, sink)
    _inv, _ids, invocation_issues = _rl_invocation(typed, sink)
    _hf, page_ceiling, page_issues = _rl_page_methods(typed, sink)
    log_dir = _round_log_dir(round_log, base_dir)
    parent_entries, parent_file_issues = _parent_entries(
        typed, log_dir, base_dir)
    depth = _rl_depth(typed, counted, {}, sink,
                      _rl_typed(parent_entries))
    asserted, computed = depth["asserted"], depth["computed"]
    missing = _rl_scripts(counted, sink)
    _with, intake_issues = _rl_intake(counted, sink)
    _read, sections_unread = _rl_sections(typed, sink)
    depth_issues = depth["depth_problems"] + (
        depth["owed"] if depth["target"] > computed else [])
    evidence_provisional = _evidence_provisional(
        typed, batch, missing, executed, logged, asserted,
        computed, attest_bad, intake_issues, sections_unread,
        invocation_issues, page_issues, enforcement,
        depth_issues, duplicate_issues)
    _aud, _present, _status, _opt, audience_issues = \
        _rl_audience(typed, evidence_provisional, sink,
                     page_ceiling)
    extra = _diagnostic_extra_issues(
        typed, sink, _aud, enforcement, parent_file_issues)
    provisional = bool(evidence_provisional or audience_issues
                       or extra)
    return ("provisional" if provisional else "evidenced"), batch


def _diagnostic_extra_issues(typed, sink, audience, enforcement,
                             parent_file_issues):
    lists = [
        _rl_presentation(typed, sink, audience),
        _rl_hook_evidence(typed, enforcement, sink),
        _rl_mode(typed, sink)[2],
        _rl_parent_log(typed, sink, parent_file_issues),
    ]
    return [issue for items in lists for issue in items]


def _computed_blind(event, events):
    kind = event.get("kind")
    if kind == "judge_packet":
        return event.get("sealing_level") == "fresh_context" \
            and _artifact_ok(event)
    if kind == "judge_verdict":
        return any(
            packet.get("kind") == "judge_packet"
            and packet.get("sealing_level") == "fresh_context"
            and _artifact_ok(packet)
            and (packet.get("artifact") or {}).get("sha256")
            == event.get("packet_sha256")
            for packet in events)
    if kind == "type_fit_cold_read":
        return event.get("sealing_level") == "fresh_context" \
            and _artifact_ok(
                {"artifact": _verdict_artifact(event)})
    return None


def _flag_problem(event, flag, claimed, computed, problems):
    if bool(claimed) != bool(computed):
        problems.append(
            f"{event.get('kind')} claimed {flag}={claimed!r} "
            f"disagrees with validator-computed {flag}="
            f"{bool(computed)} (flags are computed from "
            "artifacts/events, never hand-typed)")


def _check_picker_flags(event, pickers, native_any, provisional,
                        problems):
    kind = event.get("kind")
    if "picker_used" in event:
        _flag_problem(event, "picker_used", event["picker_used"],
                      kind == "decision_picker" or bool(pickers),
                      problems)
    if "native_picker" in event:
        computed = (event.get("presentation") == "host_picker"
                    if kind == "decision_picker" else native_any)
        _flag_problem(event, "native_picker",
                      event["native_picker"], computed, problems)
    if kind == "decision_picker" and "provisional_visible" in event:
        _flag_problem(event, "provisional_visible",
                      event["provisional_visible"], provisional,
                      problems)


def _check_state_flags(event, events, provisional, problems):
    kind = event.get("kind")
    if kind == "handoff" and "provisional" in event:
        _flag_problem(event, "provisional", event["provisional"],
                      not event.get("approved"), problems)
    if kind in ("disclosure", "package", "report") \
            and "provisional" in event:
        _flag_problem(event, "provisional", event["provisional"],
                      provisional, problems)
    if "blind" in event:
        computed = _computed_blind(event, events)
        if computed is not None:
            _flag_problem(event, "blind", event["blind"],
                          computed, problems)


def _check_diagnostic_flags(event, diag_status, batch, problems):
    kind = event.get("kind")
    if "diagnostic_status" in event:
        claimed = event["diagnostic_status"]
        if diag_status is None:
            problems.append(
                f"{kind} claimed diagnostic_status={claimed!r} "
                "cannot be computed from a round_log artifact "
                "(hand-typed flags block)")
        elif claimed != diag_status:
            problems.append(
                f"{kind} claimed diagnostic_status={claimed!r} "
                f"disagrees with validator-computed "
                f"{diag_status!r} (flags are computed from the "
                "round_log, never hand-typed)")
    if "batch_written" in event:
        if batch is None:
            problems.append(
                f"{kind} claimed batch_written="
                f"{event['batch_written']!r} cannot be computed "
                "from a round_log artifact (hand-typed flags "
                "block)")
        else:
            _flag_problem(event, "batch_written",
                          event["batch_written"], batch, problems)


def _check_computed_flags(events, provisional, base_dir, problems):
    """Claimed flags must equal validator-computed flags."""
    pickers = [e for e in events
               if e.get("kind") == "decision_picker"]
    native_any = any(e.get("presentation") == "host_picker"
                     for e in pickers)
    diag_status, batch = _computed_diagnostic(events, base_dir)
    for event in events:
        _check_picker_flags(event, pickers, native_any,
                            provisional, problems)
        _check_state_flags(event, events, provisional, problems)
        _check_diagnostic_flags(event, diag_status, batch,
                                problems)


def _check_blind_judges(events, problems, base_dir, comparison):
    packets = [(i, e) for i, e in enumerate(events)
               if e.get("kind") == "judge_packet"]
    if not packets:
        problems.append(
            "judge_packet missing (judges verdict only from blind "
            "packets; an unpacketed verdict is not blind judging)")
        return
    candidate_ids = {c.get("candidate") for c in
                     (comparison or {}).get("candidates", [])}
    for packet_at, packet in packets:
        _check_one_packet(events, problems, base_dir, packet_at,
                          packet, candidate_ids)


def _check_one_packet(events, problems, base_dir, packet_at, packet,
                      candidate_ids):
    judge = str(packet.get("judge", "")).strip()
    if not judge or judge.lower() in SELF_ACCEPTORS:
        problems.append(
            "judge_packet judge missing or is the orchestrator/"
            "generator (blind judge must be a separate seat)")
    if packet.get("sealing_level") == "fresh_context" \
            and packet.get("blind") is not True:
        problems.append(
            "judge_packet not marked blind (blind judge packet "
            "enforcement: fresh_context sealing with blind=true and "
            "stripped fields)")
    content = _packet_content(packet, base_dir, problems)
    if content is None:
        return
    _check_packet_contents(content, candidate_ids, problems)
    _check_judge_verdict(events, problems, packet_at, packet, judge)


def _packet_content(packet, base_dir, problems):
    if not _artifact_ok(packet):
        problems.append("judge_packet without artifact path+sha256")
        return None
    data = _open_artifact(packet, base_dir, problems, "judge_packet")
    if data is None:
        return None
    try:
        return json.loads(data.decode("utf-8"))
    except ValueError:
        problems.append("judge_packet artifact is not JSON")
        return None


def _check_packet_contents(content, candidate_ids, problems):
    leaked = _packet_forbidden_keys(content, set())
    if leaked:
        problems.append(
            f"judge_packet leaks stripped fields {sorted(leaked)} "
            "(blind packet carries candidates and criteria only; "
            "rationale/preference/prior scores/incumbent/verdict "
            "never cross to the judge)")
    if not candidate_ids:
        return
    packet_candidates = content.get("candidates") \
        if isinstance(content, dict) else None
    ids = {c.get("candidate") if isinstance(c, dict) else c
           for c in packet_candidates or []}
    if ids != candidate_ids:
        problems.append(
            "judge_packet candidates do not match the comparison "
            "candidates (judge verdicts the same shortlist that "
            "is compared and selected from)")


def _check_judge_verdict(events, problems, packet_at, packet, judge):
    verdict_at = _index(
        events, lambda e: e.get("kind") == "judge_verdict"
        and str(e.get("judge", "")).strip() == judge)
    if verdict_at is None or verdict_at < packet_at:
        problems.append(
            "judge_verdict missing or recorded before its blind "
            "judge_packet (verdict follows the packet, never precedes)")
        return
    verdict = events[verdict_at]
    packet_sha = (packet.get("artifact") or {}).get("sha256")
    if verdict.get("packet_sha256") != packet_sha:
        problems.append(
            "judge_verdict packet_sha256 does not bind to the blind "
            "judge_packet artifact (verdict must name the packet it "
            "judged)")
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    if select_at is not None and verdict_at > select_at:
        problems.append(
            "judge_verdict recorded after selection (blind judging "
            "precedes Approver selection)")


def _check_design_type(events, problems, base_dir, through_idx,
                       comparison):
    required = through_idx is None or through_idx >= 4
    if not required:
        return
    room_at = _index(events, lambda e: e.get("kind")
                     == "design_type_room")
    if room_at is None:
        problems.append(
            "design_type_room missing (design-type fidelity gate: "
            "search the design type before generating; >=3 types or "
            "a recorded Approver constraint, chosen type, homework "
            "artifact, before G4)")
        return
    room = events[room_at]
    g4_at = _gate_index(events, "G4")
    if g4_at is not None and room_at > g4_at:
        problems.append(
            "design_type_room after G4 (design-type homework feeds "
            "convergence; it does not follow it)")
    _check_design_room_fields(room, problems, base_dir)
    if through_idx is None:
        _check_candidate_design_types(room, comparison, problems)
        _check_type_fit_cold_read(events, problems)


def _check_design_room_fields(room, problems, base_dir):
    types = room.get("types_considered")
    distinct = {str(t).strip().lower() for t in types or []
                if str(t).strip()}
    unknown = distinct - DESIGN_TYPES
    if unknown:
        problems.append(
            f"design_type_room types outside the taxonomy "
            f"{sorted(unknown)} (letterform/monogram, wordmark-led, "
            "abstract, pictorial, emblem/seal, negative-space, "
            "combination, hybrid)")
    if len(distinct) < 3 and not (
            room.get("constraint")
            and _approver_named(room, "constraint_by")):
        problems.append(
            "design_type_room considered fewer than 3 types without "
            "a recorded Approver constraint (design-type fidelity: "
            ">=3 types or Approver constraint)")
    chosen = str(room.get("chosen_type", "")).strip().lower()
    if chosen not in DESIGN_TYPES:
        problems.append(
            "design_type_room chosen_type missing or outside the "
            "taxonomy")
    if chosen == "hybrid" and not room.get("hybrid_method"):
        problems.append(
            "design_type_room hybrid without hybrid_method "
            "(hybrid candidates declare how types combine)")
    if distinct and chosen in DESIGN_TYPES and chosen not in distinct \
            and chosen != "hybrid":
        problems.append(
            "design_type_room chosen_type was not among the types "
            "considered (choice comes from the homework, not after)")
    if not _artifact_ok(room):
        problems.append(
            "design_type_room without homework artifact path+sha256")
    else:
        _open_artifact(room, base_dir, problems, "design_type_room")


def _check_candidate_design_types(room, comparison, problems):
    # Hassan decision: cross-type finalists are allowed at equal
    # fidelity. A candidate type must come from the room homework
    # (types considered, chosen type, or hybrid components); a type
    # the room never considered blocks until the room re-runs.
    chosen = str(room.get("chosen_type", "")).strip().lower()
    considered = {str(t).strip().lower()
                  for t in room.get("types_considered") or []}
    components = {str(t).strip().lower()
                  for t in room.get("hybrid_components") or []}
    allowed = considered | components | {chosen}
    for entry in (comparison or {}).get("candidates", []):
        design_type = str(entry.get("design_type", "")).strip().lower()
        if not design_type:
            problems.append(
                f"comparison candidate {entry.get('candidate')} "
                "without design_type (design-type fidelity gate: "
                "every candidate declares its type)")
        elif design_type not in DESIGN_TYPES:
            problems.append(
                f"comparison candidate {entry.get('candidate')} "
                f"design_type {design_type!r} outside the taxonomy")
        elif design_type not in allowed:
            problems.append(
                f"comparison candidate {entry.get('candidate')} "
                f"design_type {design_type!r} was not among the "
                "types the design-type room considered (cross-type "
                "finalists are allowed at equal fidelity, but only "
                "from the room homework, or the room re-runs)")


def _check_type_fit_cold_read(events, problems):
    read_at = _index(events, lambda e: e.get("kind")
                     == "type_fit_cold_read")
    if read_at is None:
        problems.append(
            "type_fit_cold_read missing (design-type fidelity gate: "
            "cold reader confirms the mark reads as its chosen type "
            "before selection)")
        return
    read = events[read_at]
    if read.get("result") != "pass":
        problems.append("type_fit_cold_read did not pass")
    reader = str(read.get("reader", "")).strip()
    if not reader or reader.lower() in SELF_ACCEPTORS:
        problems.append(
            "type_fit_cold_read reader missing or is the "
            "orchestrator/generator (cold read is a separate seat)")
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    if select_at is not None and read_at > select_at:
        problems.append(
            "type_fit_cold_read recorded after selection")


def _validate_picker(picker, capabilities, provisional, problems):
    """One presentation event: native rich picker or named fallback."""
    decision = str(picker.get("decision", "")).strip()
    label = f"decision_picker {decision or '(unnamed)'}"
    _validate_picker_presentation(picker, capabilities, label, problems)
    _validate_picker_fields(picker, provisional, label, decision,
                            problems)
    _picker_options(picker, problems)


def _validate_picker_presentation(picker, capabilities, label, problems):
    presentation = picker.get("presentation")
    if presentation not in ("host_picker", "numbered_list",
                            "plain_text"):
        problems.append(
            f"{label} presentation must be host_picker, or "
            "numbered_list/plain_text only as a named fallback with "
            "the reason recorded (rich-picker contract)")
    native_supported = bool(capabilities.get("native_picker")
                            or capabilities.get("rich_picker"))
    if native_supported and presentation != "host_picker":
        problems.append(
            f"{label} presented as {presentation!r} although the "
            "host supports a native picker (consumer rich picker is "
            "mandatory when supported; plain text is only a named "
            "fallback when the host cannot present one)")
    if presentation in ("numbered_list", "plain_text") and \
            not str(picker.get("fallback_reason", "")).strip():
        problems.append(
            f"{label} fallback presentation without fallback_reason "
            "(plain text only as a named fallback with the reason "
            "recorded in the ledger)")
    if presentation == "host_picker" and not (
            picker.get("tap_reply") is True
            or picker.get("reply_mode") == "tap"):
        problems.append(
            f"{label} host picker without tap reply (tap_reply "
            "true: the Approver taps one option, one decision per "
            "card)")


def _validate_picker_fields(picker, provisional, label, decision,
                            problems):
    if not str(picker.get("title", "")).strip():
        problems.append(f"{label} without a title (rich picker: "
                        "title, status line, one recommended option)")
    if not str(picker.get("status_line")
               or picker.get("status") or "").strip():
        problems.append(
            f"{label} without a status_line (the picker itself "
            "shows run status, including provisional state)")
    if not decision:
        problems.append("decision_picker missing its one decision")
    decisions = picker.get("decisions")
    if isinstance(decisions, list) and len(decisions) != 1:
        problems.append(
            f"{label} carries {len(decisions)} decisions (one "
            "decision per picker/card)")
    if provisional and picker.get("provisional_visible") is not True:
        problems.append(
            f"{label} does not show provisional state on the "
            "picker itself (provisional must be visible, not only in "
            "surrounding prose)")


def _check_all_pickers(events, capabilities, provisional, problems):
    for event in events:
        if event.get("kind") == "decision_picker":
            _validate_picker(event, capabilities, provisional, problems)


DECISION_PICKERS = (
    ("brief_signoff", {"brief-signoff", "brief"},
     "brief sign-off"),
    ("provisional_acceptance",
     {"provisional-acceptance", "provisional"},
     "provisional acceptance"),
    ("depth_permission", {"beyond-depth-8", "depth-permission"},
     "beyond-depth-8 permission"),
)


def _check_decision_pickers(events, problems):
    """Gate/provisional decisions are presented, not just recorded."""
    for kind, decisions, label in DECISION_PICKERS:
        at = _index(events, lambda e, k=kind: e.get("kind") == k)
        if at is None:
            continue
        presented = any(
            e.get("kind") == "decision_picker"
            and str(e.get("decision", "")).strip().lower() in decisions
            for e in events[:at])
        if not presented:
            problems.append(
                f"{label} recorded without a preceding "
                f"decision_picker presentation event (decision "
                f"{sorted(decisions)[0]}; direction/finalist/"
                "provisional/gate decisions use the host native "
                "rich picker when supported, plain text only as a "
                "named recorded fallback)")


def _check_direction_picker(events, problems, through_idx):
    if through_idx is not None and through_idx < 4:
        return
    g4_at = _gate_index(events, "G4")
    limit = g4_at if g4_at is not None else len(events)
    presented = any(
        e.get("kind") == "decision_picker"
        and str(e.get("decision", "")).strip().lower()
        in ("direction", "direction-pick", "choose-direction")
        for e in events[:limit])
    if not presented:
        problems.append(
            "direction decision_picker presentation event missing "
            "before G4 (the direction choice is presented in the "
            "host native rich picker when supported - title, status "
            "line, exactly one recommended, trade-off subtitle, tap "
            "reply - or plain text only as a named recorded "
            "fallback)")


def _is_visual_picker(event):
    return event.get("kind") == "decision_picker" and (
        str(event.get("decision", "")).strip().lower()
        in VISUAL_DECISIONS or event.get("visual") is True)


def _option_reference(option):
    ref = str(option.get("candidate") or option.get("ref")
              or "").strip()
    if ref:
        return ref
    match = re.match(r"^\s*([A-Za-z0-9]+)\b",
                     str(option.get("label", "")))
    return match.group(1) if match else ""


def _picker_references(picker, problems):
    references = []
    for option in picker.get("options") or []:
        if not isinstance(option, dict):
            continue
        ref = _option_reference(option)
        label = str(option.get("label", "")).strip()
        references.append(ref)
        if not ref or not (label == ref or (
                label.startswith(ref)
                and label[len(ref):len(ref) + 1] in " -:.)")):
            problems.append(
                f"decision_picker {picker.get('decision')} option "
                f"label {label!r} does not reference a seen mark "
                "(option labels reference the A/B/C marks shown "
                "on the visual_pick_sheet, e.g. 'A - ribbon')")
    return references


def _sheet_entry_label(entry):
    if isinstance(entry, dict):
        return str(entry.get("label") or entry.get("candidate")
                   or entry.get("ref") or "").strip()
    return str(entry).strip()


def _sheet_sizes(entry):
    raw = entry.get("sizes_px") or entry.get("sizes") or [] \
        if isinstance(entry, dict) else []
    sizes = set()
    for value in raw if isinstance(raw, list) else []:
        match = re.search(r"\d+", str(value))
        if match:
            sizes.add(int(match.group()))
    return sizes


def _check_sheet_candidate(entry, base_dir, problems):
    label = _sheet_entry_label(entry)
    missing = [px for px in REQUIRED_SIZE_PROOFS
               if px not in _sheet_sizes(entry)]
    if missing:
        problems.append(
            f"visual_pick_sheet candidate {label} does not declare "
            f"sizes {missing} (the sheet shows each mark at sizes "
            "including 16px and 32px)")
    one_colour = isinstance(entry, dict) and (
        entry.get("one_colour") is True
        or entry.get("one_color") is True
        or isinstance(entry.get("one_colour_artifact"), dict)
        or isinstance(entry.get("one_color_artifact"), dict))
    if not one_colour:
        problems.append(
            f"visual_pick_sheet candidate {label} without a "
            "one-colour showing (each mark is shown in one colour "
            "on the sheet, before the pick)")
        return
    artifact = entry.get("one_colour_artifact") \
        or entry.get("one_color_artifact")
    if isinstance(artifact, dict):
        _open_artifact_dict(artifact, base_dir, problems,
                            f"visual_pick_sheet {label} one-colour")


def _check_visual_sheet(sheet, picker, references, base_dir,
                        problems):
    decision = picker.get("decision")
    if not _artifact_ok(sheet):
        problems.append(
            f"visual_pick_sheet for {decision} without artifact "
            "path+sha256 (the sheet is a recorded artifact, "
            "opened and hash-verified)")
    else:
        _open_artifact(sheet, base_dir, problems,
                       f"visual_pick_sheet {decision}")
    entries = sheet.get("candidates")
    if not isinstance(entries, list) or not entries:
        problems.append(
            f"visual_pick_sheet for {decision} lists no candidates "
            "(candidate labels exactly match the picker options)")
        return
    labels = [_sheet_entry_label(entry) for entry in entries]
    if sorted(labels) != sorted(references) \
            or len(set(labels)) != len(labels):
        problems.append(
            f"visual_pick_sheet candidate labels {labels} do not "
            f"exactly match picker option references {references} "
            "(the Approver picks among the marks they were shown, "
            "by the same A/B/C references)")
    for entry in entries:
        _check_sheet_candidate(entry, base_dir, problems)


def _check_visual_image_options(picker, capabilities, problems):
    decision = picker.get("decision")
    host_images = capabilities.get("image_options")
    if host_images is None:
        host_images = capabilities.get("host_image_options")
    if picker.get("image_options") is True:
        if host_images is False:
            problems.append(
                f"decision_picker {decision} claims image_options "
                "but preflight says the host does not support "
                "image options (record the named fallback instead)")
        return
    if host_images:
        problems.append(
            f"decision_picker {decision} without image_options=true "
            "although the host supports image options (visual "
            "picks show the marks in the picker when the host can)")
    elif not str(picker.get("image_fallback_reason", "")).strip():
        problems.append(
            f"decision_picker {decision} is a text-only picker for "
            "a visual choice (text-only blocks: image_options=true "
            "when the host supports it, else a named "
            "image_fallback_reason with the visual_pick_sheet "
            "delivered first)")


def _visual_sheets(events, decision):
    return [(i, e) for i, e in enumerate(events)
            if e.get("kind") == "visual_pick_sheet"
            and str(e.get("decision", "")).strip().lower()
            == decision]


def _sheet_strictly_before(sheet, picker):
    sheet_seq, picker_seq = sheet.get("seq"), picker.get("seq")
    sheet_ts = _parse_ts(sheet.get("ts"))
    picker_ts = _parse_ts(picker.get("ts"))
    seq_ok = isinstance(sheet_seq, int) \
        and isinstance(picker_seq, int) and sheet_seq < picker_seq
    ts_ok = sheet_ts is not None and picker_ts is not None \
        and sheet_ts < picker_ts
    return seq_ok and ts_ok


def _check_one_visual_picker(events, picker_at, capabilities,
                             base_dir, problems):
    picker = events[picker_at]
    decision = str(picker.get("decision", "")).strip().lower()
    references = _picker_references(picker, problems)
    _check_visual_image_options(picker, capabilities, problems)
    sheets = _visual_sheets(events, decision)
    prior = [sheet for at, sheet in sheets if at < picker_at]
    if not prior:
        where = "presented after the picker" if sheets \
            else "missing"
        problems.append(
            f"visual_pick_sheet for {decision} {where} (visual "
            "picks show the marks first: sheet/images before the "
            "picker, options reference the seen A/B/C marks, and "
            "a text wizard alone never decides a visual choice)")
        return
    sheet = prior[-1]
    if not _sheet_strictly_before(sheet, picker):
        problems.append(
            f"visual_pick_sheet for {decision} not presented "
            "strictly before the picker (seq and timestamp of "
            "the sheet precede the picker)")
    _check_visual_sheet(sheet, picker, references, base_dir,
                        problems)


def _check_visual_picks(events, capabilities, base_dir, problems):
    for picker_at, event in enumerate(events):
        if _is_visual_picker(event):
            _check_one_visual_picker(events, picker_at, capabilities,
                                     base_dir, problems)


def _silent_artifact_bytes(artifact, base_dir):
    path = str((artifact or {}).get("path", ""))
    if not path:
        return None
    full = path if os.path.isabs(path) else os.path.join(base_dir,
                                                          path)
    try:
        with open(full, "rb") as handle:
            data = handle.read()
    except OSError:
        return None
    if hashlib.sha256(data).hexdigest() != artifact.get("sha256"):
        return None
    return data


def _computed_report_counts(events, base_dir):
    """Counts the validator computes from artifacts, never claims."""
    computed = {"gates_passed": len({
        e.get("gate") for e in events
        if e.get("kind") == "gate" and e.get("status") == "pass"})}
    comparison = _first(events, "comparison")
    if comparison is not None and isinstance(
            comparison.get("candidates"), list):
        computed["candidates"] = len(comparison["candidates"])
    diagnostic = _first(events, "search_diagnostic")
    round_log = (diagnostic or {}).get("round_log")
    if isinstance(round_log, dict):
        data = _silent_artifact_bytes(round_log, base_dir)
        if data is not None:
            entries = _round_log_entries(data, [])
            computed.update(_computed_counts(entries))
            logged, executed = _rl_execution(_rl_typed(entries), [])
            computed["logged_queries"] = logged
            computed["executed_queries"] = executed
    return computed


def _count_claim_problem(event, key, value, computed, problems):
    canonical = COUNT_CLAIM_KEYS.get(key)
    if canonical is None:
        problems.append(
            f"{event.get('kind')} reported_counts {key!r} is not a "
            "validator-computed count (reports cite computed "
            f"counts only: {sorted(COUNT_CLAIM_KEYS)})")
        return
    if not isinstance(value, int) or isinstance(value, bool):
        problems.append(
            f"{event.get('kind')} count claim {key}={value!r} is "
            "not an integer count")
        return
    if canonical not in computed:
        problems.append(
            f"{event.get('kind')} count claim {key}={value} cannot "
            "be computed from the artifacts (hand-typed counts "
            "block; reports cite computed counts only)")
    elif value != computed[canonical]:
        problems.append(
            f"{event.get('kind')} reported {key}={value} does not "
            f"equal validator-computed {computed[canonical]} "
            "(computed-only counts: hand-typed count claims "
            "block; reports cite computed counts only)")


def _check_reported_counts(events, base_dir, problems):
    computed = _computed_report_counts(events, base_dir)
    for event in events:
        reported = event.get("reported_counts")
        if reported is not None:
            if not isinstance(reported, dict):
                problems.append(
                    f"{event.get('kind')} reported_counts is not "
                    "an object of computed counts")
            else:
                for key, value in reported.items():
                    _count_claim_problem(event, key, value, computed,
                                         problems)
        if event.get("kind") == "search_diagnostic":
            continue
        for key in COUNT_CLAIM_KEYS:
            if key in event and isinstance(event[key], int) \
                    and not isinstance(event[key], bool):
                _count_claim_problem(event, key, event[key],
                                     computed, problems)


def _check_picker_selection(events, problems, comparison, provisional):
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    limit = select_at if select_at is not None else len(events)
    picker_at = None
    for i in range(limit - 1, -1, -1):
        event = events[i]
        if event.get("kind") == "decision_picker" and str(
                event.get("decision", "")).strip().lower() in (
                "select-finalist", "finalist", "selection"):
            picker_at = i
            break
    if picker_at is None:
        problems.append(
            "decision_picker event missing for finalist selection "
            "(rich-picker contract: label + trade-off + "
            "recommendation per option, presentation recorded in "
            "the ledger)")
        return
    _check_selection(events, problems, comparison,
                     events[picker_at], picker_at)


def _picker_options(picker, problems):
    options = picker.get("options")
    if not isinstance(options, list) or len(options) < 2:
        problems.append("decision_picker needs at least two options")
        return
    recommended = 0
    for option in options:
        if not option.get("label") or not (
                option.get("tradeoff") or option.get("subtitle")):
            problems.append(
                "decision_picker option missing label or trade-off "
                "subtitle")
        if option.get("recommended"):
            recommended += 1
    if recommended != 1:
        problems.append(
            "decision_picker must mark exactly one recommended option")


def _check_selection(events, problems, comparison, picker, picker_at):
    select_at = _index(events, lambda e: e.get("kind") == "selection")
    if select_at is None:
        problems.append(
            "selection event missing (human Approver selects; no "
            "selection, no packaging claim)")
        return
    selection = events[select_at]
    if select_at < picker_at:
        problems.append("selection recorded before decision picker")
    if not _approver_named(selection, "selected_by"):
        problems.append(
            "selection not by a named Approver (orchestrator never "
            "judges its own shortlist)")
    candidate_ids = {c.get("candidate") for c in
                     (comparison or {}).get("candidates", [])}
    if candidate_ids and selection.get("candidate") not in candidate_ids:
        problems.append(
            "selection candidate was not in the equal-fidelity "
            "comparison")
    if picker.get("decision") and selection.get("decision") \
            and selection["decision"] != picker["decision"]:
        problems.append(
            "selection decision does not match the picker decision "
            "(one decision per picker; scope is exact)")


DEPTH_START = 4
DEPTH_ESCALATION = 8
IDEA_QUALITIES = {"good", "weak", "none_good"}


def _depth_records(events):
    return [(i, e) for i, e in enumerate(events)
            if e.get("kind") == "generation_depth"]


def _check_depth(events, problems, through_idx):
    records = _depth_records(events)
    required = through_idx is None or through_idx >= 4
    if not records:
        if required:
            problems.append(
                "generation_depth missing (depth rule: generation "
                "starts at depth 4; record depth + idea_quality)")
        return
    _check_depth_ladder(records, problems)
    _check_depth_escalation(events, records, problems, required)
    _check_depth_beyond(events, records, problems)


def _check_depth_ladder(records, problems):
    first_depth = records[0][1].get("depth")
    if first_depth != DEPTH_START:
        problems.append(
            f"generation starts at depth {first_depth!r}, not depth "
            "4 (depth rule: generation starts at depth 4)")
    previous = None
    for _, event in records:
        depth = event.get("depth")
        if not isinstance(depth, int) or isinstance(depth, bool):
            problems.append("generation_depth depth must be an integer")
            continue
        if depth < DEPTH_START or DEPTH_START < depth < DEPTH_ESCALATION:
            problems.append(
                f"generation depth {depth} is off the ladder "
                "(depths are 4, then 8, then beyond 8 only with "
                "recorded consumer/Approver permission)")
        if previous is not None and depth < previous:
            problems.append("generation depth goes backwards")
        previous = depth
        if event.get("idea_quality") not in IDEA_QUALITIES:
            problems.append(
                "generation_depth idea_quality must be good, weak, "
                "or none_good")


def _weak_at(records, depth):
    return any(e.get("depth") == depth
               and e.get("idea_quality") in ("weak", "none_good")
               for _, e in records)


def _check_depth_escalation(events, records, problems, required):
    if not required:
        return
    depths = [e.get("depth") for _, e in records
              if isinstance(e.get("depth"), int)]
    if _weak_at(records, DEPTH_START) and not any(
            d >= DEPTH_ESCALATION for d in depths):
        problems.append(
            "weak ideas at depth 4 without escalation to depth 8 "
            "(depth rule: weak ideas escalate to depth 8 before "
            "convergence)")
    if _weak_at(records, DEPTH_ESCALATION):
        _check_depth_disclosure(events, records, problems)


def _check_depth_disclosure(events, records, problems):
    weak8_at = next(i for i, e in records
                    if e.get("depth") == DEPTH_ESCALATION
                    and e.get("idea_quality") in ("weak", "none_good"))
    disclosed = _index(events, lambda e: e.get("kind")
                       == "depth_disclosure")
    if disclosed is None or disclosed < weak8_at:
        problems.append(
            "no good ideas after depth 8 without plain disclosure "
            "(record depth_disclosure to the consumer/Approver "
            "before selecting, packaging, or going deeper)")


def _check_depth_beyond(events, records, problems):
    beyond = [(i, e) for i, e in records
              if isinstance(e.get("depth"), int)
              and e["depth"] > DEPTH_ESCALATION]
    if not beyond:
        return
    first_beyond_at = beyond[0][0]
    if not _weak_at(records, DEPTH_ESCALATION):
        problems.append(
            "generation beyond depth 8 without a depth-8 verdict "
            "(escalate to depth 8 first; beyond 8 is only for no "
            "good ideas after depth 8)")
    disclosed = _index(events, lambda e: e.get("kind")
                       == "depth_disclosure")
    if disclosed is None or disclosed > first_beyond_at:
        problems.append(
            "generation beyond depth 8 without plain disclosure "
            "recorded before it (disclose no good ideas after "
            "depth 8, then ask permission)")
    _check_depth_permission(events, first_beyond_at, problems)


def _check_depth_permission(events, first_beyond_at, problems):
    permit_at = _index(events, lambda e: e.get("kind")
                       == "depth_permission")
    if permit_at is None or permit_at > first_beyond_at:
        problems.append(
            "generation beyond depth 8 without consumer/Approver "
            "permission recorded before it (ask permission before "
            "going beyond depth 8; silence is not permission)")
        return
    event = events[permit_at]
    if not _approver_named(event, "granted_by"):
        problems.append(
            "depth permission not granted by a named "
            "consumer/Approver (consumer cannot self-grant "
            "beyond-depth-8 permission)")
    if event.get("scope_tokens") != ["beyond_depth_8"]:
        problems.append(
            "depth permission scope_tokens must be exactly "
            "['beyond_depth_8'] (approval scope is exact)")


def _check_proofs(events, problems):
    proofs = {e.get("px") for e in events if e.get("kind") == "size_proof"
              and (e.get("artifact") or {}).get("path")}
    for px in REQUIRED_SIZE_PROOFS:
        if px not in proofs:
            problems.append(f"size proof {px}px missing")


def _check_fonts(events, problems):
    fonts = [e for e in events if e.get("kind") == "font"]
    if not fonts:
        problems.append("font event missing (family/licence/source unnamed)")
    for font in fonts:
        for field in ("family", "licence", "source"):
            if not font.get(field):
                problems.append(f"font event missing {field}")


APPROVAL_KINDS = ("provisional_acceptance", "brief_signoff",
                  "selection", "depth_permission")
WITNESS_SOURCES = ("user_prompt_submit", "picker_tap")


def _witness_index(user_prompts):
    """Witnesses keyed by hash + timestamp: a duplicated line
    is one witness, the same yes later is a new one."""
    witnesses = {}
    for entry in user_prompts or []:
        if isinstance(entry, dict) and entry.get("prompt_sha256"):
            key = (str(entry["prompt_sha256"]),
                   str(entry.get("ts") or ""))
            witnesses.setdefault(key, entry)
    return witnesses


def _typed_approval_problem(kind, approval, hooks_claimed,
                            user_prompts, problems):
    if hooks_claimed and user_prompts is not None:
        problems.append(
            f"{kind} approval is typed, not witnessed "
            "(enforcement hooks are claimed, so approval "
            "must match a hook-witnessed picker tap or user "
            "prompt; record it with run.py record "
            "--approval-text after the user answers)")
    elif hooks_claimed and isinstance(approval, dict):
        problems.append(
            f"{kind} approval is typed, not witnessed "
            "(enforcement hooks are claimed; a typed "
            "approval does not count)")


def _approval_binding_problems(event, approval, picker, problems):
    """A tap binds one option of the recorded picker: the option
    marked approve, or the selected candidate's own option."""
    kind = event.get("kind")
    if approval.get("source") != "picker_tap":
        if kind != "selection" and approval.get("clear_yes") is not True:
            problems.append(
                f"{kind} approval does not bind a clear yes "
                "(a rejection or unclear prompt never counts as "
                "approval; record it with run.py record so the "
                "clear-yes binding is code-derived)")
        return
    label = approval_rules.expected_label(
        kind, picker or {}, event.get("candidate"))
    if not label or approval_rules.plain_label(
            approval.get("option_label")) != label:
        problems.append(
            f"{kind} approval binds a rejection or another option "
            "(a tap counts only on the recorded picker's approve "
            "option, or on the selected candidate's option)")


def _witness_lookup(approval, witnesses, used):
    digest = str(approval.get("prompt_sha256") or "")
    prompt_ts = str(approval.get("prompt_ts") or "")
    if prompt_ts:
        key = (digest, prompt_ts)
        return key, witnesses.get(key)
    for (found_digest, found_ts), entry in witnesses.items():
        if found_digest == digest \
                and (found_digest, found_ts) not in used:
            return (found_digest, found_ts), entry
    return (digest, ""), None


def _tap_question_problem(kind, match, picker, problems):
    shown = approval_rules.event_picker_sha256(picker or {})
    if match.get("picker_sha256") != shown:
        problems.append(
            f"{kind} approval tap answered a different question "
            "(the question and labels the user saw must be the "
            "recorded picker's)")


def _witnessed_approval_problems(event, approval, witnesses,
                                 used, picker, problems):
    kind = event.get("kind")
    key, match = _witness_lookup(approval, witnesses, used)
    if match is None or key in used:
        problems.append(
            f"{kind} approval has no matching unconsumed "
            "witness (one witness hash+ts is consumed once; "
            "typed approval text does not prove the user "
            "said it)")
        return
    used.add(key)
    source = match.get("source")
    if source and source != approval.get("source"):
        problems.append(
            f"{kind} approval source does not match the "
            "witness source (approval binds one witnessed "
            "tap or prompt)")
    if source == "picker_tap":
        _tap_question_problem(kind, match, picker, problems)
    event_ts = _parse_ts(event.get("ts"))
    witnessed_ts = _parse_ts(match.get("ts"))
    if event_ts and witnessed_ts and witnessed_ts > event_ts:
        problems.append(
            f"{kind} approval witnessed after the acceptance "
            "was recorded (approval precedes acceptance)")


def _check_approvals(events, problems, capabilities, user_prompts):
    """Approvals are witnessed, not typed.

    An acceptance carrying approval source user_prompt_submit
    or picker_tap must match an unconsumed hook witness entry
    (hash + timestamp) and bind an approve option or clear
    yes. Typed/unwitnessed approval on a host claiming
    enforcement hooks blocks; on a host without hooks it stays
    provisional and kit packaging is blocked in _check_kit.
    user_prompts=None means no witness was supplied (library
    call): shape only.
    """
    hooks_claimed = bool((capabilities or {}).get(
        "enforcement_hooks"))
    witnesses = _witness_index(user_prompts)
    used = set()
    for index, event in enumerate(events):
        kind = event.get("kind")
        if kind not in APPROVAL_KINDS:
            continue
        picker = approval_rules.latest_picker(events[:index], kind)
        approval = event.get("approval")
        if not isinstance(approval, dict) or \
                approval.get("source") not in WITNESS_SOURCES:
            _typed_approval_problem(kind, approval, hooks_claimed,
                                    user_prompts, problems)
            continue
        _approval_binding_problems(event, approval, picker,
                                   problems)
        if user_prompts is None:
            if not SHA256_RE.match(
                    str(approval.get("prompt_sha256") or "")):
                problems.append(
                    f"{kind} approval prompt_sha256 is not a "
                    "sha256 (witnessed approval binds the prompt "
                    "hash)")
        else:
            _witnessed_approval_problems(
                event, approval, witnesses, used, picker, problems)


def _kit_approval_problem(events, user_prompts, problems):
    if user_prompts is None:
        return
    unwitnessed = any(
        e.get("kind") in APPROVAL_KINDS and (
            not isinstance(e.get("approval"), dict)
            or e["approval"].get("source") not in WITNESS_SOURCES)
        for e in events)
    if unwitnessed:
        problems.append(
            "kit packaging blocked: approval not witnessed "
            "(typed approval on a host without a tap/prompt "
            "witness is provisional; it never packages a kit)")


def _kit_capability_problems(capabilities, problems):
    for capability in KIT_BLOCKING_MISSING:
        if not capabilities.get(capability):
            problems.append(
                f"kit packaging blocked: capability {capability} missing")


def _check_kit(events, problems, capabilities, handoff, chain_ok,
               checker_skips=None, attestation_partial=False,
               user_prompts=None):
    if not any(e.get("kind") == "package" and e.get("kit")
               for e in events):
        return
    if not chain_ok:
        problems.append("kit packaging blocked: ledger hash chain "
                        "missing or unverified")
    _kit_capability_problems(capabilities, problems)
    if handoff is not None and not handoff.get("approved"):
        problems.append("kit packaging blocked: handoff not approved")
    if attestation_partial:
        problems.append(
            "kit packaging blocked: SPEC attestation is a "
            "partial read (part-read is provisional; finish "
            "reading before packaging a kit)")
    _kit_approval_problem(events, user_prompts, problems)
    for tool in sorted(checker_skips or {}):
        problems.append(
            f"kit packaging blocked: checker {tool} skipped "
            "provisionally (a named provisional skip lets concept "
            "work proceed; it never packages a kit)")



def _comparison_candidates(events):
    comparison = _first(events, "comparison")
    entries = (comparison or {}).get("candidates") or []
    return comparison, [e for e in entries if isinstance(e, dict)]


def _candidate_sha_map(events):
    _comparison, entries = _comparison_candidates(events)
    return {str(e.get("candidate")):
            str((e.get("artifact") or {}).get("sha256") or "")
            for e in entries if e.get("candidate")}


def _binding_map(value):
    """candidate -> sha256 from dict or list binding shapes."""
    bindings = {}
    if isinstance(value, dict):
        for label, sha in value.items():
            if isinstance(sha, dict):
                sha = sha.get("sha256")
            bindings[str(label)] = str(sha or "")
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, dict) and item.get("candidate"):
                bindings[str(item["candidate"])] = str(
                    item.get("sha256") or "")
    return bindings


def _verdict_bindings(event, fields):
    bindings = {}
    for key in ("candidate_sha256", "candidate_hashes"):
        bindings.update(_binding_map(event.get(key)))
        values = (fields or {}).get(key) or []
        for value in values:
            bindings.update(_binding_map(value))
    return bindings


def _check_stale_verdicts(events, base_dir, problems):
    """M11: a verdict binds the candidate files it judged.

    Redrawing a candidate changes its sha256 and cancels every
    verdict bound to the old file; the picker blocks until the
    new file is re-judged. A judge verdict with no candidate
    binding cannot prove which files it judged and blocks.
    """
    expected = _candidate_sha_map(events)
    if not expected:
        return
    for event in events:
        if event.get("kind") != "judge_verdict":
            continue
        fields = None
        if _artifact_ok({"artifact": _verdict_artifact(event)}):
            fields = _open_verdict_file(event, "judge_verdict",
                                        base_dir, problems)
        bindings = _verdict_bindings(event, fields)
        for label, sha in sorted(expected.items()):
            bound = bindings.get(label, "")
            if not bound:
                problems.append(
                    f"judge_verdict does not bind candidate {label} "
                    "file sha256 (verdicts bind the candidate files "
                    "judged; an unbound verdict cannot prove it "
                    "judged these files)")
            elif bound != sha:
                problems.append(
                    f"judge_verdict is stale for candidate {label}: "
                    "bound sha256 does not match the current "
                    "candidate file (a redraw cancels the verdict; "
                    "re-judge the new file before the picker)")


def _flag_names(value):
    names = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, dict):
            if str(item.get("status") or "open").lower() in \
                    ("closed", "resolved", "fixed"):
                continue
            name = item.get("name") or item.get("flag") or \
                item.get("code")
        else:
            name = item
        if str(name or "").strip():
            names.append(str(name).strip())
    return names


def _event_flags(event):
    flags = []
    for field in ("open_flags", "defect_flags", "flags"):
        flags.extend(_flag_names(event.get(field)))
    origin = str(event.get("origin") or
                 event.get("svg_origin") or "").lower()
    if origin == "traced-suspect":
        flags.append("traced-suspect")
    if event.get("kind") == "checker_skip" and event.get("tool"):
        flags.append(f"checker-skip:{event['tool']}")
    return flags


def _candidate_flags(entry):
    flags = _flag_names(entry.get("open_flags"))
    origin = str(entry.get("origin") or
                 entry.get("svg_origin") or "").lower()
    if origin == "traced-suspect":
        flags.append("traced-suspect")
    return flags


def open_flags(events):
    """Open defect flags computed from the ledger (M12)."""
    flags = []
    _comparison, entries = _comparison_candidates(events)
    sources = [_event_flags(e) for e in events]
    sources += [_candidate_flags(e) for e in entries]
    for names in sources:
        for name in names:
            if name not in flags:
                flags.append(name)
    return flags


def _disclosed_flag_names(events):
    names = set()
    for event in events:
        if event.get("kind") in ("disclosure",
                                 "printed_accepted_ideas",
                                 "visual_pick_sheet",
                                 "present_receipt"):
            for field in ("disclosed_flags", "open_flags",
                          "defect_flags"):
                names.update(_flag_names(event.get(field)))
    return names


def _check_flag_disclosure(events, problems):
    """M12: every open flag is disclosed where preference forms."""
    flags = open_flags(events)
    if not flags:
        return
    disclosed = _disclosed_flag_names(events)
    for flag in flags:
        if flag not in disclosed:
            problems.append(
                f"open defect flag {flag!r} is undisclosed (every "
                "open flag, including traced-suspect, appears on "
                "the sheet/receipt and in the disclosure or "
                "printed accepted ideas; undisclosed flags block)")


def _concept_only(events):
    for event in events:
        if event.get("kind") == "concept_only":
            return True
        if event.get("kind") == "preflight" and str(
                event.get("mode") or "").lower() == "concept_only":
            return True
        capabilities = event.get("capabilities") or {}
        if event.get("kind") == "preflight" and \
                capabilities.get("concept_only") is True:
            return True
    return False


def _concept_candidate_problems(events, problems):
    _comparison, entries = _comparison_candidates(events)
    for entry in entries:
        tier = str((entry.get("treatment") or {}).get("tier")
                   or "").lower()
        if tier != "concept" or entry.get("presented_as") == "hero":
            problems.append(
                f"concept-only candidate {entry.get('candidate')} "
                f"presented at tier {tier or 'undeclared'} "
                "(concept-only mode uses concept tier and is "
                "never presented as a hero)")


def _concept_picker_problems(events, problems):
    for event in events:
        if event.get("kind") == "decision_picker" and \
                "concept" not in str(
                    event.get("status_line") or "").lower():
            problems.append(
                "concept-only decision_picker status_line does not "
                "name concept-only mode (the Approver sees the "
                "mode before choosing)")


def _check_concept_only(events, problems):
    """M13: no image tool means named concept-only, never hero."""
    if not _concept_only(events):
        return
    _concept_candidate_problems(events, problems)
    _concept_picker_problems(events, problems)
    if any(e.get("kind") == "package" and e.get("kit")
           for e in events):
        problems.append(
            "kit packaging blocked: concept-only run (concept "
            "exploration only; a kit needs hero generation)")


def _round_log_enforcement_none(events, base_dir="."):
    diagnostic = _first(events, "search_diagnostic")
    round_log = (diagnostic or {}).get("round_log")
    if not isinstance(round_log, dict):
        return False
    data = _silent_artifact_bytes(round_log, base_dir)
    if data is None:
        return False
    for entry in _round_log_entries(data, []):
        _type, kind = _round_log_type(entry)
        if kind == "attestation" and str(
                entry.get("enforcement") or "").lower() == "none":
            return True
    return False


def _enforcement_none(events, base_dir="."):
    for event in events:
        if event.get("kind") != "preflight":
            continue
        capabilities = event.get("capabilities") or {}
        if capabilities.get("enforcement_hooks") is False:
            return True
        if str(event.get("enforcement") or
               capabilities.get("enforcement") or "").lower() \
                == "none":
            return True
    return _round_log_enforcement_none(events, base_dir)


def _receipt_events(events):
    return [(i, e) for i, e in enumerate(events)
            if e.get("kind") in ("present_receipt",
                                 "presentation_receipt")]


def _receipt_body(receipt, base_dir, problems):
    data = _open_artifact(receipt, base_dir, problems,
                          "present_receipt")
    if data is None:
        return None
    try:
        return json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        problems.append(
            "present_receipt artifact is not JSON "
            "(present.py writes the receipt; hand-written "
            "receipts block)")
        return None


def _receipt_sheet_problem(events, body, problems):
    sheet_sha = str((body.get("sheet") or {}).get("sha256") or "")
    sheets = [str((e.get("artifact") or {}).get("sha256") or "")
              for e in events
              if e.get("kind") == "visual_pick_sheet"]
    if not sheet_sha or sheet_sha not in sheets:
        problems.append(
            "present_receipt sheet sha256 does not match a "
            "visual_pick_sheet artifact (the receipt binds the "
            "sheet the Approver was shown)")


def _receipt_candidate_problems(events, body, problems):
    bound = _binding_map(body.get("candidates") or
                         body.get("candidate_sha256"))
    for label, sha in sorted(_candidate_sha_map(events).items()):
        if bound.get(label) != sha:
            problems.append(
                f"present_receipt candidate {label} sha256 does "
                "not match the current candidate file (stale "
                "receipt; re-present before the picker)")


def _receipt_flag_problems(events, body, problems):
    if sorted(_flag_names(body.get("open_flags"))) != \
            sorted(open_flags(events)):
        problems.append(
            "present_receipt open_flags do not match the "
            "computed open flags (defect flags print on the "
            "sheet and receipt)")
    evidence = str(body.get("evidence_log_sha256") or
                   (body.get("evidence_log") or {}).get("sha256")
                   or "")
    if not SHA256_RE.match(evidence):
        problems.append(
            "present_receipt without evidence_log sha256 "
            "(the receipt hashes the evidence log it validated)")


def _receipt_problems(events, receipt, base_dir):
    """Recompute a present.py receipt against the ledger (M4)."""
    problems = []
    body = _receipt_body(receipt, base_dir, problems)
    if body is None:
        return problems
    if body.get("validator_version") != VALIDATOR_VERSION:
        problems.append(
            "present_receipt validator_version "
            f"{body.get('validator_version')!r} does not match "
            f"validator {VALIDATOR_VERSION} (receipts recompute "
            "under the current validator)")
    _receipt_sheet_problem(events, body, problems)
    _receipt_candidate_problems(events, body, problems)
    _receipt_flag_problems(events, body, problems)
    return problems


def validate_present_receipts(events, base_dir="."):
    """Receipt problems only; the hook runs this at finalist."""
    problems = []
    receipts = _receipt_events(events)
    if not receipts:
        return ["present_receipt missing (presentation carries "
                "a receipt: run present.py, which validates, "
                "renders the sheet, and writes the receipt)"]
    for _at, receipt in receipts:
        problems.extend(_receipt_problems(events, receipt,
                                          base_dir))
    return problems


def _check_present_receipts(events, base_dir, problems):
    """Finalist pickers need a valid receipt recorded before."""
    pickers = [(i, e) for i, e in enumerate(events)
               if e.get("kind") == "decision_picker" and str(
                   e.get("decision") or "").strip().lower()
               in FINALIST_DECISIONS]
    if not pickers:
        return
    receipts = _receipt_events(events)
    for picker_at, picker in pickers:
        prior = [r for at, r in receipts if at < picker_at]
        if not prior:
            problems.append(
                f"decision_picker {picker.get('decision')} "
                "without a prior present_receipt (presentation "
                "carries a receipt: present.py validates and "
                "renders the sheet before the finalist picker)")
    for _at, receipt in receipts:
        problems.extend(_receipt_problems(events, receipt,
                                          base_dir))


SKETCH_LABEL_FIELDS = ("tier", "mode", "source_tier", "origin_tier",
                       "artefact_tier", "artifact_tier", "source",
                       "presented_as")


def _sketch_labelled(value):
    if not isinstance(value, dict):
        return False
    treatment = value.get("treatment") or {}
    labels = [value.get(field) for field in SKETCH_LABEL_FIELDS]
    labels.append(treatment.get("tier") if isinstance(
        treatment, dict) else None)
    return any(str(label or "").strip().lower().replace(
        "-", "_") in ("sketch", "sketch_mode", "sketch_tier")
        for label in labels)


def _sketch_path(path):
    parts = [part.lower() for part in str(path or "").replace(
        "\\", "/").split("/") if part]
    return "sketches" in parts or "sketch" in parts or (
        bool(parts) and parts[-1] == "sketches.html")


def _artifact_dicts(value):
    if isinstance(value, dict):
        if value.get("path") and value.get("sha256"):
            yield value
        for item in value.values():
            yield from _artifact_dicts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _artifact_dicts(item)


def _sketch_sha256s(events):
    """Hashes of artefacts labelled sketch or stored as sketches."""
    hashes = set()
    for event in events:
        kind = str(event.get("kind") or "").lower()
        labelled = "sketch" in kind or _sketch_labelled(event)
        for artifact in _artifact_dicts(event):
            if labelled or _sketch_path(artifact.get("path")):
                hashes.add(str(artifact.get("sha256")))
    return hashes


def _sketch_artifact_problem(label, artifact, sketch_hashes,
                             problems):
    artifact = artifact or {}
    if _sketch_path(artifact.get("path")) or str(
            artifact.get("sha256") or "") in sketch_hashes:
        problems.append(
            f"{label} is a sketch artefact (sketches never become "
            "candidates; a sketch enters a real run as inspiration "
            "only and must be redrawn through the full pipeline)")
        return True
    return False


def _check_sketch_candidates(events, sketch_hashes, problems):
    _comparison, entries = _comparison_candidates(events)
    for entry in entries:
        label = f"comparison candidate {entry.get('candidate')}"
        if _sketch_labelled(entry):
            problems.append(
                f"{label} is sketch tier (sketches never become "
                "candidates; redraw through the full pipeline)")
        _sketch_artifact_problem(label, entry.get("artifact"),
                                 sketch_hashes, problems)


def _check_sketch_verdicts(events, base_dir, sketch_hashes,
                           problems):
    for event in events:
        if event.get("kind") != "judge_verdict":
            continue
        fields = None
        if _artifact_ok({"artifact": _verdict_artifact(event)}):
            fields = _open_verdict_file(event, "judge_verdict",
                                        base_dir, problems)
        for label, sha in sorted(
                _verdict_bindings(event, fields).items()):
            if sha in sketch_hashes:
                problems.append(
                    f"judge_verdict target {label} is a sketch "
                    "artefact (sketches never become candidates or "
                    "verdict targets)")


def _check_sketch_sheet(events, sketch_hashes, problems):
    for event in events:
        if event.get("kind") != "visual_pick_sheet":
            continue
        for entry in event.get("candidates") or []:
            if not isinstance(entry, dict):
                continue
            label = entry.get("label") or entry.get("candidate")
            if _sketch_labelled(entry):
                problems.append(
                    f"visual_pick_sheet candidate {label} is "
                    "sketch tier (sketches never become candidates)")
            _sketch_artifact_problem(
                f"visual_pick_sheet candidate {label}",
                entry.get("artifact"), sketch_hashes, problems)


def _check_sketch_receipts(events, base_dir, sketch_hashes,
                           problems):
    for _at, receipt in _receipt_events(events):
        data = _silent_artifact_bytes(receipt.get("artifact") or {},
                                      base_dir)
        try:
            body = json.loads(data.decode("utf-8")) if data else {}
        except (ValueError, UnicodeDecodeError):
            body = {}
        bound = _binding_map(body.get("candidates") or
                             body.get("candidate_sha256"))
        for label, sha in sorted(bound.items()):
            if sha in sketch_hashes:
                problems.append(
                    f"present_receipt candidate {label} is a sketch "
                    "artefact (sketches never become candidates)")


def _check_sketch_boundary(events, base_dir, problems):
    sketch_hashes = _sketch_sha256s(events)
    _check_sketch_candidates(events, sketch_hashes, problems)
    _check_sketch_verdicts(events, base_dir, sketch_hashes, problems)
    _check_sketch_sheet(events, sketch_hashes, problems)
    _check_sketch_receipts(events, base_dir, sketch_hashes, problems)


def _check_enforcement(events, base_dir, problems):
    _check_sketch_boundary(events, base_dir, problems)
    _check_stale_verdicts(events, base_dir, problems)
    _check_flag_disclosure(events, problems)
    _check_concept_only(events, problems)
    _check_present_receipts(events, base_dir, problems)
    if _enforcement_none(events, base_dir) and any(
            e.get("kind") == "package" and e.get("kit")
            for e in events):
        problems.append(
            "kit packaging blocked: enforcement none (a host "
            "without hooks is provisional; it never packages "
            "a kit)")


def validate(events, through=None, base_dir=".",
             user_prompts=None, pending_gate=None):
    """Full validation, or mid-run stop check with through="Gx".

    Mid-run mode checks only what must already be true at that gate, so
    the consumer runs the validator at every gate, records the
    validator_run pass, and stops where it blocks. Artifact paths
    resolve relative to base_dir (the ledger directory from the CLI).
    """
    through_idx = None
    if through is not None:
        if through not in REQUIRED_GATES:
            return [f"unknown gate {through}"]
        through_idx = REQUIRED_GATES.index(through)
    problems = []
    chain_ok = _check_log_integrity(events, problems)
    _check_corrections(events, problems)
    _check_sealing(events, problems)
    capabilities, handoff = _check_preflight_handoff(events, problems)
    attestation_partial = _check_attestation(
        events, base_dir, problems)
    _check_invocation_batching(events, problems)
    _check_provisional_acceptance(events, problems, capabilities, handoff)
    _check_approvals(events, problems, capabilities, user_prompts)
    _check_gates(events, problems, through_idx, pending_gate)
    _check_gate_sequence(events, problems)
    _check_validator_runs(events, problems, through_idx)
    _check_brief_signoff(events, problems, through_idx)
    _check_artifact_gates(events, problems, through_idx)
    _check_depth(events, problems, through_idx)
    _check_search(events, problems, capabilities, base_dir, through_idx)
    provisional = bool(_required_scope_tokens(capabilities, handoff)) \
        or attestation_partial or _enforcement_none(events, base_dir) \
        or _concept_only(events)
    _check_all_pickers(events, capabilities, provisional, problems)
    _check_verdict_files(events, base_dir, problems)
    _check_computed_flags(events, provisional, base_dir, problems)
    _check_visual_picks(events, capabilities, base_dir, problems)
    _check_reported_counts(events, base_dir, problems)
    _check_decision_pickers(events, problems)
    _check_enforcement(events, base_dir, problems)
    _check_direction_picker(events, problems, through_idx)
    if through_idx is not None:
        _check_design_type(events, problems, base_dir, through_idx, None)
    if through_idx is None:
        _validate_packaging(events, base_dir, problems, capabilities,
                            handoff, chain_ok, provisional,
                            attestation_partial, user_prompts)
    else:
        _validate_mid_run(events, base_dir, problems, through_idx)
    return problems


def _validate_mid_run(events, base_dir, problems, through_idx):
    if through_idx >= 5:
        _artifact_colours(events, base_dir, problems)
    comparison = _first(events, "comparison")
    if through_idx >= 6 and comparison is not None:
        _check_checkers(events, base_dir, problems, comparison)
    elif through_idx >= 6:
        _check_construction_checker(
            events, base_dir, problems,
            _valid_checker_skips(events, problems), None)
    if comparison is not None:
        _check_candidate_evidence(events, comparison, base_dir,
                                  problems)


def _validate_packaging(events, base_dir, problems, capabilities,
                        handoff, chain_ok, provisional,
                        attestation_partial=False, user_prompts=None):
    comparison = _check_comparison(events, problems)
    checker_skips = _check_checkers(events, base_dir, problems,
                                    comparison)
    _check_candidate_evidence(events, comparison, base_dir, problems)
    _check_design_type(events, problems, base_dir, None, comparison)
    _check_blind_judges(events, problems, base_dir, comparison)
    _check_picker_selection(events, problems, comparison, provisional)
    _check_proofs(events, problems)
    _check_fonts(events, problems)
    if not any(e.get("kind") == "disclosure" for e in events):
        problems.append("skipped-gates disclosure missing")
    _check_kit(events, problems, capabilities, handoff, chain_ok,
               checker_skips, attestation_partial, user_prompts)


def _acceptance_command(paths):
    pending = len(paths) == 1 \
        and acceptance_pending(load_events(paths[0]))
    print("pending" if pending else "not pending")
    return 0 if pending else 1


def _print_result(problems, receipts_only, through):
    if problems:
        for problem in problems:
            print(f"BLOCKED: {problem}")
        return 1
    print("OK: receipt valid" if receipts_only
          else "OK: packaging allowed" if through is None
          else f"OK: may proceed past {through}")
    return 0


def _load_witness(path):
    """User-prompt witness entries; missing file = no witness."""
    entries = []
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    except (OSError, ValueError):
        return []
    return [e for e in entries if isinstance(e, dict)]


def _witness_for(base_dir, explicit):
    """Witness entries to check approvals against, or None.

    Explicit --user-prompts always counts (missing file = empty
    witness, approvals block). Otherwise a ledger in a run root
    (.branding-run/ beside it) uses its witness file; a
    standalone ledger gets shape-only approval checks.
    """
    if explicit:
        return _load_witness(explicit)
    run_dir = os.path.join(base_dir, ".branding-run")
    if os.path.isdir(run_dir):
        return _load_witness(
            os.path.join(run_dir, "user-prompts.jsonl"))
    return None


def _evidence_hash_command(events, through, base_dir, user_prompts):
    """Validate first; only a passing ledger earns a binding."""
    if through is not None:
        gate_at = _gate_index(events, through)
        if gate_at is None:
            print(f"BLOCKED: gate {through} pass not recorded; "
                  "--evidence-hash --through binds the prefix "
                  "through a recorded gate, never the whole "
                  "ledger by fallback")
            return 1
        problems = validate(events, through=through,
                            base_dir=base_dir,
                            user_prompts=user_prompts)
        prefix = events[:gate_at + 1]
    else:
        pending = next(
            (gate for gate in REQUIRED_GATES
             if _gate_index(events, gate) is None), None)
        if pending is None:
            problems = validate(events, base_dir=base_dir,
                                user_prompts=user_prompts)
        else:
            problems = validate(events, through=pending,
                                base_dir=base_dir,
                                user_prompts=user_prompts,
                                pending_gate=pending)
        prefix = events
    if problems:
        for problem in problems:
            print(f"BLOCKED: {problem}")
        return 1
    print(json.dumps({
        "validator_version": VALIDATOR_VERSION,
        "evidence_sha256": evidence_sha256(prefix)}, sort_keys=True))
    return 0


def _take_flag(args, flag):
    """(value, rest) for --flag value; value None when absent."""
    if flag not in args:
        return "", args
    pos = args.index(flag)
    if pos + 1 >= len(args):
        return None, args
    return args[pos + 1], args[:pos] + args[pos + 2:]


def _usage_error(argv, args, witness_path, through,
                 evidence_hash, receipts_only):
    return witness_path is None or (
        through is None and "--through" in argv) or \
        len(args) != 1 or (evidence_hash and receipts_only)


def main(argv):
    args = argv[1:]
    if args[:1] == ["--acceptance-pending"]:
        return _acceptance_command(args[1:])
    evidence_hash = "--evidence-hash" in args
    args = [a for a in args if a != "--evidence-hash"]
    receipts_only = "--receipts" in args
    args = [a for a in args if a != "--receipts"]
    witness_path, args = _take_flag(args, "--user-prompts")
    through, args = _take_flag(args, "--through")
    through = through or None
    if _usage_error(argv, args, witness_path, through,
                    evidence_hash, receipts_only):
        print("usage: gate_validator.py [--through Gx] "
              "[--evidence-hash | --receipts] "
              "[--user-prompts <witness.jsonl>] <ledger.jsonl>")
        return 2
    return _run_cli(args[0], through, evidence_hash, receipts_only,
                    witness_path)


def _run_cli(ledger, through, evidence_hash, receipts_only,
             witness_path):
    base_dir = os.path.dirname(os.path.abspath(ledger))
    user_prompts = _witness_for(base_dir, witness_path)
    if evidence_hash:
        return _evidence_hash_command(load_events(ledger), through,
                                      base_dir, user_prompts)
    if receipts_only:
        problems = validate_present_receipts(
            load_events(ledger), base_dir=base_dir)
    else:
        problems = validate(load_events(ledger), through=through,
                            base_dir=base_dir,
                            user_prompts=user_prompts)
    return _print_result(problems, receipts_only, through)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
