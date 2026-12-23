"""Gate validator: block kit packaging when a logo run ledger is incomplete.

Usage: python3 gate_validator.py <run-ledger.jsonl>
Exit 0 = packaging allowed. Exit 1 = blocked, reasons on stdout.
"""
import json
import sys

REQUIRED_GATES = ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]
CHECKER_THRESHOLDS = {"contrast": 3.0, "cvd": 3.0}
KIT_BLOCKING_MISSING = ["subagents", "ai_hero", "search", "human_approver"]


def load_events(path):
    events = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                events.append(json.loads(line))
    return events


def validate(events):
    problems = []
    preflight = next((e for e in events if e.get("kind") == "preflight"), None)
    if preflight is None:
        problems.append("preflight missing")
        capabilities = {}
    else:
        capabilities = preflight.get("capabilities", {})
    handoff = next((e for e in events if e.get("kind") == "handoff"), None)
    if handoff is None:
        problems.append("handoff missing")
    elif not handoff.get("approved") and not handoff.get("provisional"):
        problems.append("handoff unapproved and not labelled provisional")
    gates = {e.get("gate") for e in events if e.get("kind") == "gate"}
    for gate in REQUIRED_GATES:
        if gate not in gates:
            problems.append(f"gate {gate} missing")
    checkers = {e.get("name"): e.get("value") for e in events if e.get("kind") == "checker"}
    for name, threshold in CHECKER_THRESHOLDS.items():
        value = checkers.get(name)
        if value is None:
            problems.append(f"checker {name} missing")
        elif value < threshold:
            problems.append(f"checker {name} {value} below {threshold}")
    if not any(e.get("kind") == "disclosure" for e in events):
        problems.append("skipped-gates disclosure missing")
    packaging_kit = any(e.get("kind") == "package" and e.get("kit") for e in events)
    if packaging_kit:
        for capability in KIT_BLOCKING_MISSING:
            if not capabilities.get(capability):
                problems.append(f"kit packaging blocked: capability {capability} missing")
        if handoff is not None and not handoff.get("approved"):
            problems.append("kit packaging blocked: handoff not approved")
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
