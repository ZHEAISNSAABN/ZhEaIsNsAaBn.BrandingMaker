"""Gate validator: block kit packaging when a logo run ledger is incomplete.

v0.11: mid-run enforcement, not only final delivery. Provisional is a
state, not permission: provisional/degraded work requires an explicit
Approver provisional_acceptance event (accepted_by + scope) recorded
before the first gate/generation event; the consumer cannot self-grant
it and silence is not acceptance. Brief sign-off (brief_signoff by the
Approver, with artifact) must precede G3 and any generation. Moodboard
artifact before G4, palette artifact before G5, construction_record
(per candidate, with artifact) before G6. Contrast checker must list
every foreground/background pair tested; a pass claim over untested
pairs blocks. Run with --through Gx at each gate to stop mid-run.

v0.10: validates artifacts and timestamps, not stage names. Every event
needs an ISO-8601 `ts` and increasing `seq`; timestamps must be
non-decreasing and not all identical (backfilled log). Gate events count
only with status "pass" plus an artifact {path, sha256}; degraded or
skipped notes never satisfy a gate. A spec_attestation event (spec
version + sha256 of SPEC.md read) must precede G0. Font events must name
family, licence, and source. Size proofs at 16px and 32px are required.
Hash chain: each event may carry `hash` = sha256(prev_hash + canonical
JSON without hash); kit packaging requires a verified chain.

Usage: python3 gate_validator.py <run-ledger.jsonl>
Exit 0 = packaging allowed. Exit 1 = blocked, reasons on stdout.
"""
import hashlib
import json
import re
import sys
from datetime import datetime

REQUIRED_GATES = ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]
CHECKER_THRESHOLDS = {"contrast": 3.0, "cvd": 3.0}
KIT_BLOCKING_MISSING = ["subagents", "ai_hero", "search", "human_approver"]
REQUIRED_SIZE_PROOFS = [16, 32]
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PROVISIONAL_WORDING = (
    "Provisional is a state, not permission: provisional/degraded work "
    "requires explicit Approver acceptance recorded in the ledger before "
    "proceeding; silence is not acceptance. Provisional handoff: concept "
    "exploration allowed, kit packaging blocked."
)
SELF_ACCEPTORS = {"consumer", "model", "self", "agent", "ai", "claude"}
ARTIFACT_GATES = [("moodboard", "G4"), ("palette", "G5"),
                  ("construction_record", "G6")]


def event_hash(event, prev_hash):
    payload = {k: v for k, v in event.items() if k != "hash"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev_hash + canonical).encode()).hexdigest()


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
    if len(stamps) > 2 and len(set(stamps)) == 1:
        problems.append("all ledger timestamps identical (backfilled log)")
    if seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
        problems.append("ledger seq not strictly increasing")
    return _verify_chain(events, problems)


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


def _check_attestation(events, problems):
    attestation = _first(events, "spec_attestation")
    if attestation is None:
        problems.append("SPEC attestation missing (SPEC.md not proven read)")
        return
    if not attestation.get("spec_version"):
        problems.append("SPEC attestation missing spec_version")
    if not SHA256_RE.match(str(attestation.get("spec_sha256", ""))):
        problems.append("SPEC attestation missing valid spec_sha256")
    gate0 = next((e for e in events
                  if e.get("kind") == "gate" and e.get("gate") == "G0"),
                 None)
    if gate0 is not None and events.index(attestation) > events.index(gate0):
        problems.append("SPEC attestation after G0 (SPEC read too late)")


def _artifact_ok(event):
    artifact = event.get("artifact") or {}
    return bool(artifact.get("path")) and bool(
        SHA256_RE.match(str(artifact.get("sha256", ""))))


def _check_gates(events, problems, through_idx):
    passed = set()
    for event in events:
        if event.get("kind") != "gate" or event.get("status") != "pass":
            continue
        if not _artifact_ok(event):
            problems.append(
                f"gate {event.get('gate')} pass without artifact path+sha256")
            continue
        passed.add(event.get("gate"))
    required = REQUIRED_GATES if through_idx is None \
        else REQUIRED_GATES[:through_idx + 1]
    for gate in required:
        if gate not in passed:
            problems.append(f"gate {gate} missing pass with artifact")



def _index(events, predicate):
    return next((i for i, e in enumerate(events) if predicate(e)), None)


def _gate_index(events, gate):
    return _index(events, lambda e: e.get("kind") == "gate"
                  and e.get("gate") == gate and e.get("status") == "pass")


def _approver_named(event, field):
    name = str(event.get(field, "")).strip()
    return bool(name) and name.lower() not in SELF_ACCEPTORS


def _check_provisional_acceptance(events, problems, capabilities, handoff):
    degraded = [c for c in KIT_BLOCKING_MISSING + ["network", "tools"]
                if capabilities and not capabilities.get(c)]
    provisional = bool(handoff and not handoff.get("approved"))
    if not degraded and not provisional:
        return
    accept_at = _index(events,
                       lambda e: e.get("kind") == "provisional_acceptance")
    if accept_at is None:
        problems.append(
            "provisional/degraded work without explicit Approver "
            "acceptance (provisional is a state, not permission; "
            "stop and ask)")
        return
    _check_acceptance_event(events, accept_at, problems)


def _check_acceptance_event(events, accept_at, problems):
    event = events[accept_at]
    if not _approver_named(event, "accepted_by"):
        problems.append(
            "provisional acceptance not by a named Approver "
            "(consumer cannot self-grant provisional)")
    if not str(event.get("scope", "")).strip():
        problems.append("provisional acceptance missing scope")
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
    event = events[sign_at]
    if not _approver_named(event, "signed_by"):
        problems.append("brief sign-off not by a named Approver")
    if not _artifact_ok(event):
        problems.append("brief sign-off without artifact path+sha256")
    g3_at = _gate_index(events, "G3")
    if g3_at is not None and sign_at > g3_at:
        problems.append("brief sign-off after G3 (sign-off is a stop, "
                        "not a backfill)")
    gen_at = _index(events, lambda e: e.get("kind") in
                    ("generation", "candidate"))
    if gen_at is not None and sign_at > gen_at:
        problems.append("generation before brief sign-off")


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

def _pair_values(pairs, name, threshold, problems):
    values = []
    for pair in pairs:
        if not pair.get("fg") or not pair.get("bg") \
                or not isinstance(pair.get("value"), (int, float)):
            problems.append(f"checker {name} pair missing fg/bg/value")
            continue
        values.append(pair["value"])
        if pair["value"] < threshold:
            problems.append(
                f"checker {name} pair {pair['fg']} on {pair['bg']} "
                f"{pair['value']} below {threshold}")
    return values


def _check_pairs(event, name, threshold, problems, required):
    pairs = event.get("pairs")
    if not pairs:
        if required:
            problems.append(
                f"checker {name} missing all-pairs list "
                "(pass claim over untested pairs blocks)")
        return
    values = _pair_values(pairs, name, threshold, problems)
    declared = event.get("value")
    if values and isinstance(declared, (int, float)) \
            and declared > min(values) + 0.001:
        problems.append(
            f"checker {name} claimed {declared} above worst tested "
            f"pair {min(values)} (false pass claim)")


def _check_checkers(events, problems):
    checkers = {e.get("name"): e
                for e in events if e.get("kind") == "checker"}
    for name, threshold in CHECKER_THRESHOLDS.items():
        event = checkers.get(name)
        if event is None:
            problems.append(f"checker {name} missing")
            continue
        value = event.get("value")
        if value is None:
            problems.append(f"checker {name} missing value")
        elif value < threshold:
            problems.append(f"checker {name} {value} below {threshold}")
        _check_pairs(event, name, threshold, problems,
                     required=(name == "contrast"))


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


def _check_kit(events, problems, capabilities, handoff, chain_ok):
    if not any(e.get("kind") == "package" and e.get("kit")
               for e in events):
        return
    if not chain_ok:
        problems.append("kit packaging blocked: ledger hash chain "
                        "missing or unverified")
    for capability in KIT_BLOCKING_MISSING:
        if not capabilities.get(capability):
            problems.append(
                f"kit packaging blocked: capability {capability} missing")
    if handoff is not None and not handoff.get("approved"):
        problems.append("kit packaging blocked: handoff not approved")


def validate(events, through=None):
    """Full validation, or mid-run stop check with through="Gx".

    Mid-run mode checks only what must already be true at that gate, so
    the consumer runs the validator at every gate and stops there
    instead of discovering blocks at final delivery.
    """
    through_idx = None
    if through is not None:
        if through not in REQUIRED_GATES:
            return [f"unknown gate {through}"]
        through_idx = REQUIRED_GATES.index(through)
    problems = []
    chain_ok = _check_log_integrity(events, problems)
    capabilities, handoff = _check_preflight_handoff(events, problems)
    _check_attestation(events, problems)
    _check_provisional_acceptance(events, problems, capabilities, handoff)
    _check_gates(events, problems, through_idx)
    _check_brief_signoff(events, problems, through_idx)
    _check_artifact_gates(events, problems, through_idx)
    if through_idx is None:
        _check_checkers(events, problems)
        _check_proofs(events, problems)
        _check_fonts(events, problems)
        if not any(e.get("kind") == "disclosure" for e in events):
            problems.append("skipped-gates disclosure missing")
        _check_kit(events, problems, capabilities, handoff, chain_ok)
    return problems


def main(argv):
    args = argv[1:]
    through = None
    if "--through" in args:
        pos = args.index("--through")
        if pos + 1 >= len(args):
            print("usage: gate_validator.py [--through Gx] <ledger.jsonl>")
            return 2
        through = args[pos + 1]
        args = args[:pos] + args[pos + 2:]
    if len(args) != 1:
        print("usage: gate_validator.py [--through Gx] <ledger.jsonl>")
        return 2
    problems = validate(load_events(args[0]), through=through)
    if problems:
        for problem in problems:
            print(f"BLOCKED: {problem}")
        return 1
    print("OK: packaging allowed" if through is None
          else f"OK: may proceed past {through}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
