"""Gate validator: block kit packaging when a logo run ledger is incomplete.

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
    "Provisional handoff: concept exploration allowed, "
    "kit packaging blocked."
)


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


def _check_gates(events, problems):
    passed = set()
    for event in events:
        if event.get("kind") != "gate" or event.get("status") != "pass":
            continue
        if not _artifact_ok(event):
            problems.append(
                f"gate {event.get('gate')} pass without artifact path+sha256")
            continue
        passed.add(event.get("gate"))
    for gate in REQUIRED_GATES:
        if gate not in passed:
            problems.append(f"gate {gate} missing pass with artifact")


def _check_checkers(events, problems):
    checkers = {e.get("name"): e.get("value")
                for e in events if e.get("kind") == "checker"}
    for name, threshold in CHECKER_THRESHOLDS.items():
        value = checkers.get(name)
        if value is None:
            problems.append(f"checker {name} missing")
        elif value < threshold:
            problems.append(f"checker {name} {value} below {threshold}")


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


def validate(events):
    problems = []
    chain_ok = _check_log_integrity(events, problems)
    capabilities, handoff = _check_preflight_handoff(events, problems)
    _check_attestation(events, problems)
    _check_gates(events, problems)
    _check_checkers(events, problems)
    _check_proofs(events, problems)
    _check_fonts(events, problems)
    if not any(e.get("kind") == "disclosure" for e in events):
        problems.append("skipped-gates disclosure missing")
    _check_kit(events, problems, capabilities, handoff, chain_ok)
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: gate_validator.py <run-ledger.jsonl>")
        return 2
    problems = validate(load_events(argv[1]))
    if problems:
        for problem in problems:
            print(f"BLOCKED: {problem}")
        return 1
    print("OK: packaging allowed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
