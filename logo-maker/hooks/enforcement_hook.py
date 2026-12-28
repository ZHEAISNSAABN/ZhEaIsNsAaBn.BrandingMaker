"""Enforcement hook: block picker/delivery until validator passes.

M1 v0.21, diagnosis fix v0.23. The run is owned by code:
run.py creates the state, hooks read the stage from the state
file, and concept mode never packages a kit.

Stage comes from .branding-run/state.json (found in the working
folder or any parent), never from a tool-call field the host
picker does not define -- the v0.21 untagged-picker deadlock.
Legacy .logo-run/active.json markers with stage tags
logo-direction/logo-finalist still work. Brief approval has its
own stage (brief, validator through G2) before G3, instead of
needing G4/G6 tags. SendUserFile and other file-delivery tools
are delivery (side door closed). Direct writes to
.branding-run/ or .logo-run/ are denied; run.py owns state.
Test mode always_deny proves the host hook really fires.
A host without hooks is enforcement none and provisional.

v0.24: the hook only ever objects. It prints a decision when it
denies and prints nothing otherwise, so the host's own permission
prompts still apply (an "allow" would skip them for every
Write/Edit in every project). A crash during an active run
denies; outside a run it stays silent. Shell commands that name
the run-state folders are denied. That check reads the command
text, so it stops accidents and shortcuts, not a determined
bypass.
"""
import json
import os
import re
import subprocess
import sys

VALIDATOR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "tools",
    "gate_validator.py")
PICKER_MARKERS = ("askuserquestion", "ask_user", "picker",
                  "question", "choose")
SHELL_TOOLS = ("bash", "powershell")
STATE_DIRS = (".branding-run", ".logo-run")
DELIVERY_MARKERS = ("senduserfile", "send_user_file",
                    "sendfile", "deliver", "package", "export",
                    "present", "publish", "download")
WRITE_MARKERS = ("write", "edit", "create_file", "save_file")
STAGE_GATES = {"logo-direction": "G4", "logo-finalist": "G6"}
# state stage -> (validator gate or None=full, picker, delivery,
#                 receipt required). rooms: the direction picker must
#                 come before G4 passes, so it is checked through G3.
STATE_STAGES = {
    "brief": ("G2", True, False, False),
    "research": ("G3", False, False, False),
    "rooms": ("G3", True, False, False),
    "judges": ("G5", False, False, False),
    "logo-brief": ("G3", True, False, False),
    "logo-drawing": ("G5", False, False, False),
    "logo-checks": ("G6", False, False, False),
    "logo-pick": ("G6", True, True, True),
    "deliver": (None, False, True, True),
    "done": (None, False, True, True),
}


def _run_validator(arguments):
    return subprocess.run(
        [sys.executable, VALIDATOR, *arguments],
        capture_output=True, text=True, check=False, shell=False)


def _validator_problems(ledger, gate, receipt):
    commands = [(["--through", gate] if gate else []) + [ledger]]
    if receipt:
        commands.append(["--receipts", ledger])
    problems = []
    for command in commands:
        result = _run_validator(command)
        problems += [line[len("BLOCKED: "):]
                     for line in result.stdout.splitlines()
                     if line.startswith("BLOCKED: ")]
    if receipt:
        problems = [p for p in problems
                    if p.count("present_receipt") == 0
                    or "without a prior" not in p]
    return problems


def _acceptance_pending(ledger):
    """True when the Approver must accept provisional work first."""
    return _run_validator(
        ["--acceptance-pending", ledger]).returncode == 0


def _tool_kind(tool_name):
    name = str(tool_name or "").lower()
    if name in SHELL_TOOLS:
        return "shell"
    if any(marker in name for marker in PICKER_MARKERS):
        return "picker"
    if any(marker in name for marker in DELIVERY_MARKERS):
        return "delivery"
    if any(marker in name for marker in WRITE_MARKERS):
        return "write"
    return None


def _deny(reason):
    return {"decision": "deny", "reason": reason}


def _allow(reason=""):
    return {"decision": "allow", "reason": reason}


def _stage_tag(payload):
    tool_input = payload.get("tool_input") or {}
    for source in (tool_input, tool_input.get("metadata") or {},
                   payload):
        if not isinstance(source, dict):
            continue
        stage = str(source.get("stage") or "").strip().lower()
        if stage in STAGE_GATES:
            return stage
        decision = str(source.get("decision") or "").strip().lower()
        if decision in ("direction", "logo-direction"):
            return "logo-direction"
        if decision in ("finalist", "select-finalist",
                        "selection", "logo-finalist"):
            return "logo-finalist"
    return ""


def _gate_problems(marker, gate, receipt, label, kind):
    ledger = str(marker.get("ledger") or "")
    if not ledger:
        return _deny("active-run marker carries no ledger path "
                     "(blocked)")
    if not os.path.isfile(ledger):
        return _deny("run ledger cannot be read: " + ledger
                     + " (blocked)")
    problems = _validator_problems(ledger, gate, receipt)
    if problems:
        return _deny(f"validator blocks {label} {kind}: "
                     + "; ".join(problems[:5]))
    return _allow(f"validator passes for {label}")


def _state_decide(payload, marker, kind):
    stage = str(marker.get("stage") or "")
    row = STATE_STAGES.get(stage)
    if row is None:
        return _deny(f"unknown run stage {stage!r} in state "
                     "file (blocked)")
    refusal = _stage_refusal(payload, marker, kind)
    if refusal:
        return _deny(refusal)
    gate, _picker, _delivery, receipt = row
    if marker.get("mode") == "concept" and gate is None:
        return _concept_report(marker, stage)
    if stage == "brief" and _acceptance_pending(
            str(marker.get("ledger") or "")):
        return _allow("provisional acceptance must be asked first")
    return _gate_problems(marker, gate, receipt, stage, kind)


def _stage_refusal(payload, marker, kind):
    """Why this stage never allows the call, or ""."""
    stage = str(marker.get("stage"))
    _gate, picker, delivery, _receipt = STATE_STAGES[stage]
    if kind == "picker" and not picker:
        return (f"picker not allowed at stage {stage}: "
                "finish the stage, run.py submit first")
    if kind == "delivery" and not delivery:
        return (f"delivery not allowed at stage {stage}: "
                "no side door, finish the stage first")
    if _concept_kit_call(payload, marker, stage, kind):
        return "concept mode never packages a kit"
    return ""


def _concept_kit_call(payload, marker, stage, kind):
    """Concept delivery is the report; kit tools stay denied."""
    if kind != "delivery" or marker.get("mode") != "concept":
        return False
    if stage not in ("deliver", "done"):
        return False
    name = str(payload.get("tool_name") or "").lower()
    if any(word in name for word in ("package", "kit", "publish")):
        return True
    return any(_looks_like_kit(path)
               for path in _delivered_paths(payload))


def _delivered_paths(payload):
    tool_input = payload.get("tool_input") or {}
    files = tool_input.get("files") or []
    paths = [files] if isinstance(files, str) else list(files)
    paths += [tool_input.get("file_path"), tool_input.get("path")]
    return [str(path) for path in paths if path]


def _looks_like_kit(path):
    name = os.path.basename(path.replace("\\", "/")).lower()
    return name.endswith((".zip", ".tar", ".gz", ".7z")) \
        or "kit" in re.split(r"[^a-z0-9]+", name)


def _concept_report(marker, stage):
    """Concept delivery is the report: same rule as run.py submit."""
    ledger = str(marker.get("ledger") or "")
    if not os.path.isfile(ledger):
        return _deny("run ledger cannot be read: " + ledger
                     + " (blocked)")
    problems = [p for p in _validator_problems(ledger, None, False)
                if "kit" in p.lower()]
    if problems:
        return _deny(f"validator blocks {stage} delivery: "
                     + "; ".join(problems[:5]))
    return _allow("concept report delivery")


def _write_decide(payload):
    tool_input = payload.get("tool_input") or {}
    target = str(tool_input.get("file_path")
                 or tool_input.get("notebook_path")
                 or tool_input.get("path") or "")
    if any(name in target for name in STATE_DIRS):
        return _deny("run state is owned by run.py: direct "
                     "writes to .branding-run/.logo-run denied")
    return _allow("write outside run state")


def _shell_decide(payload):
    tool_input = payload.get("tool_input") or {}
    command = str(tool_input.get("command") or "")
    if any(name in command for name in STATE_DIRS):
        return _deny("run state is owned by run.py: use `run.py "
                     "status`, `card` or `submit` instead of a "
                     "shell command on .branding-run/.logo-run")
    return _allow("shell command outside run state")


def decide(payload, marker):
    """Pure decision: payload + marker/state -> allow/deny.

    "allow" means no objection; main() stays silent for it.
    """
    kind = _tool_kind(payload.get("tool_name"))
    if kind is None or not marker:
        return _allow("outside an active logo run")
    if kind == "write":
        return _write_decide(payload)
    if kind == "shell":
        return _shell_decide(payload)
    if marker.get("test_mode") == "always_deny":
        return _deny("enforcement hook test mode: always_deny "
                     "(proving the host blocks picker/delivery)")
    if marker.get("stage") in STATE_STAGES:
        return _state_decide(payload, marker, kind)
    stage = _stage_tag(payload)
    if not stage:
        return _deny(
            f"untagged {kind} call during an active logo run: "
            "carry stage logo-direction or logo-finalist so the "
            "validator gate for that stage can run first")
    return _gate_problems(marker, STAGE_GATES[stage],
                          stage == "logo-finalist", stage, kind)


def find_marker(cwd):
    """State/marker in cwd or any parent folder."""
    here = os.path.abspath(cwd)
    while True:
        for relative in ((".branding-run", "state.json"),
                         (".logo-run", "active.json")):
            candidate = os.path.join(here, *relative)
            if os.path.isfile(candidate):
                return candidate
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def _load_marker(payload):
    cwd = str(payload.get("cwd") or os.getcwd())
    marker_path = find_marker(cwd)
    if marker_path is None:
        return None
    try:
        with open(marker_path, encoding="utf-8") as handle:
            marker = json.load(handle)
    except (OSError, ValueError):
        return {"stage": "unreadable"}
    if not isinstance(marker, dict):
        return {"stage": "unreadable"}
    ledger = str(marker.get("ledger") or "")
    if ledger and not os.path.isabs(ledger):
        root = os.path.dirname(os.path.dirname(
            os.path.abspath(marker_path)))
        marker["ledger"] = os.path.join(root, ledger)
    return marker


def _read_payload():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _guarded_decide(payload):
    """A hook that crashes must not open the gate during a run."""
    marker = None
    try:
        marker = _load_marker(payload)
        return decide(payload, marker)
    except Exception as error:  # noqa: BLE001 - fail closed in a run
        reason = f"enforcement hook failed: {error!r}"
        return _deny(reason + " (blocked)") if marker \
            else _allow(reason)


def main():
    result = _guarded_decide(_read_payload())
    if result["decision"] == "deny":
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": result["reason"]}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
