"""Enforcement hook: block picker/delivery until validator passes.

M1 (v0.21). Enforcement is code, not prose: picker and delivery
are blocked until the validator passes, presentation carries a
receipt, and a host without hooks is enforcement none and
provisional.

Host contract (Claude Code PreToolUse shape): the hook reads a
JSON payload on stdin ({tool_name, tool_input, cwd}) and prints
a permission decision. It only acts during an active logo run,
marked by .logo-run/active.json in the working directory
carrying {"ledger": "<run ledger path>"}.
Outside an active run it allows everything.

Stage tags: picker/delivery calls during a run must carry
stage "logo-direction" (validator through G4) or
"logo-finalist" (validator through G6 plus a valid present.py
receipt). An untagged picker during an active run is denied.
The hook runs the validator itself; a saved validator_run pass
is never trusted. Failure to read the marker or ledger denies
(onFailure: block). Test mode: marker {"test_mode":
"always_deny"} denies every picker/delivery call, proving the
host really blocks.

A host with no hook support cannot run this file: that run is
labelled enforcement: none and provisional in the ledger
(preflight enforcement_hooks=false), never silently enforced.
"""
import json
import os
import subprocess
import sys

VALIDATOR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "tools",
    "gate_validator.py")


def _validator_problems(ledger, stage):
    """Run the validator itself; never trust a saved pass."""
    commands = [[sys.executable, VALIDATOR, "--through",
                 STAGE_GATES[stage], ledger]]
    if stage == "logo-finalist":
        commands.append([sys.executable, VALIDATOR, "--receipts",
                         ledger])
    problems = []
    for command in commands:
        result = subprocess.run(command, capture_output=True,
                                text=True, check=False,
                                shell=False)
        problems += [line[len("BLOCKED: "):]
                     for line in result.stdout.splitlines()
                     if line.startswith("BLOCKED: ")]
    if stage == "logo-finalist":
        problems = [p for p in problems
                    if p.count("present_receipt") == 0
                    or "without a prior" not in p]
    return problems

PICKER_MARKERS = ("askuserquestion", "ask_user", "picker",
                  "question", "choose")
DELIVERY_MARKERS = ("deliver", "package", "export", "present",
                    "publish")
STAGE_GATES = {"logo-direction": "G4", "logo-finalist": "G6"}


def _tool_kind(tool_name):
    name = str(tool_name or "").lower()
    if any(marker in name for marker in PICKER_MARKERS):
        return "picker"
    if any(marker in name for marker in DELIVERY_MARKERS):
        return "delivery"
    return None


def _stage_tag(payload):
    tool_input = payload.get("tool_input") or {}
    for source in (tool_input, tool_input.get("metadata") or {},
                   payload):
        stage = str(source.get("stage") or "").strip().lower()
        if stage in STAGE_GATES:
            return stage
        decision = str(source.get("decision") or "").strip().lower()
        if decision in ("direction", "logo-direction"):
            return "logo-direction"
        if decision in ("finalist", "select-finalist", "selection",
                        "logo-finalist"):
            return "logo-finalist"
    return ""


def _deny(reason):
    return {"decision": "deny", "reason": reason}


def _allow(reason=""):
    return {"decision": "allow", "reason": reason}


def _stage_problems(marker, stage, kind):
    ledger = str(marker.get("ledger") or "")
    if not ledger:
        return _deny("active-run marker carries no ledger path "
                     "(onFailure: block)")
    if not os.path.isfile(ledger):
        return _deny("run ledger cannot be read: " + ledger +
                     " (onFailure: block)")
    problems = _validator_problems(ledger, stage)
    if problems:
        return _deny(f"validator blocks {stage} {kind}: "
                     + "; ".join(problems[:5]))
    return _allow(f"validator passes through {STAGE_GATES[stage]}")


def decide(payload, marker):
    """Pure decision: payload + active-run marker -> allow/deny."""
    kind = _tool_kind(payload.get("tool_name"))
    if kind is None or not marker:
        return _allow("outside an active logo run")
    if marker.get("test_mode") == "always_deny":
        return _deny("enforcement hook test mode: always_deny "
                     "(proving the host blocks picker/delivery)")
    stage = _stage_tag(payload)
    if not stage:
        return _deny(
            f"untagged {kind} call during an active logo run: "
            "carry stage logo-direction or logo-finalist so the "
            "validator gate for that stage can run first")
    return _stage_problems(marker, stage, kind)


def _load_marker(payload):
    cwd = str(payload.get("cwd") or os.getcwd())
    marker_path = os.path.join(cwd, ".logo-run", "active.json")
    try:
        with open(marker_path, encoding="utf-8") as handle:
            marker = json.load(handle)
    except (OSError, ValueError):
        return None
    if isinstance(marker, dict) and marker.get("ledger"):
        ledger = str(marker["ledger"])
        if not os.path.isabs(ledger):
            marker["ledger"] = os.path.join(
                os.path.dirname(os.path.dirname(
                    os.path.abspath(marker_path))), ledger)
    return marker if isinstance(marker, dict) else None


def main(argv):
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    result = decide(payload, _load_marker(payload))
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": result["decision"],
        "permissionDecisionReason": result["reason"]}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
