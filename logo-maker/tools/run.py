"""Run state machine: code owns the run, model does the work.

v0.23 diagnosis fix. The run is owned by code: run.py creates
the state, hooks read the stage from the state file, and concept
mode never packages a kit.

Commands:
  start   test capabilities, pick concept/full mode, create
          .branding-run/state.json (+ .logo-run/active.json
          compatibility marker) -- the model never creates its
          own lock by hand, and never needs to remember to.
  card    print only the current stage card (goal, inputs,
          required files, pass test) instead of the whole SPEC.
  submit  open the stage's required files, compute what exists,
          run the gate validator through the stage gate when a
          ledger is recorded, advance or list what is missing.
          Typed claims are never evidence.
  report  final disclosure written from state + history.
  hook-test  arm always_deny and print how to prove the host
          hook really fires (trigger a picker; denial = hooks
          work, picker shown = enforcement none, provisional).

Modes: full only when search, browser, separate agents, image
tool and human testers all work; otherwise concept, with every
missing capability named. Concept mode promises concepts with
missing checks listed and never packages a kit.
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys
import uuid

VALIDATOR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "gate_validator.py")
NAMING_VALIDATOR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "brand-naming", "checkers", "run_validator.py")
CARDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "cards")
CAPABILITIES = ("search", "browser", "agents", "image", "human")

# stage -> (gate validator stop, picker, delivery, required globs)
STAGES = [
    ("brief", "G2", True, False, ["out/brief.md"]),
    ("research", "G3", False, False, ["out/research.md"]),
    ("rooms", "G4", True, False, ["out/rooms/*.md"]),
    ("judges", "G5", False, False, ["out/judges/*.md"]),
    ("logo-brief", "G3", True, False, ["out/logo-brief.md"]),
    ("logo-drawing", "G5", False, False, ["out/candidates/*"]),
    ("logo-checks", "G6", False, False, ["out/checks.md"]),
    ("logo-pick", "G6", True, True, ["out/sheet.md"]),
    ("deliver", None, False, True, ["out/report.md"]),
]
STAGE_NAMES = [stage[0] for stage in STAGES] + ["done"]
MIN_FILES = {"rooms": 3, "judges": 2, "logo-drawing": 3}


def stage_row(name):
    for row in STAGES:
        if row[0] == name:
            return row
    return None


def find_state(start):
    """State file in start folder or any parent (marker search)."""
    here = os.path.abspath(start)
    while True:
        candidate = os.path.join(here, ".branding-run",
                                 "state.json")
        if os.path.isfile(candidate):
            return candidate
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def load_state(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def save_state(path, state):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2, sort_keys=True)
        handle.write("\n")


def _now():
    return datetime.datetime.now(
        datetime.timezone.utc).isoformat()


def decide_mode(capabilities, requested="auto"):
    """Full only when every capability works; else concept."""
    missing = [name for name in CAPABILITIES
               if not capabilities.get(name)]
    if requested == "concept":
        return "concept", missing
    if requested == "full" and missing:
        return None, missing
    return ("concept" if missing else "full"), missing


def start(directory, capabilities, ledger="", mode="auto",
          test_hook=False, naming=""):
    """Create run state + markers. Returns (state, problems)."""
    chosen, missing = decide_mode(capabilities, mode)
    if chosen is None:
        return None, ["full mode refused, missing capabilities: "
                      + ", ".join(missing)
                      + " (concept mode names them instead)"]
    root = os.path.abspath(directory)
    state = {
        "version": "0.24.0",
        "run_id": uuid.uuid4().hex,
        "stage": "brief",
        "mode": chosen,
        "capabilities": {name: bool(capabilities.get(name))
                         for name in CAPABILITIES},
        "missing_capabilities": missing,
        "ledger": ledger,
        "naming": naming,
        "root": root,
        "created_at": _now(),
        "history": [{"stage": "brief", "event": "start",
                     "at": _now(),
                     "invocation_id": uuid.uuid4().hex}],
    }
    if test_hook:
        state["test_mode"] = "always_deny"
    state_path = os.path.join(root, ".branding-run", "state.json")
    save_state(state_path, state)
    marker = {"ledger": ledger, "state": state_path,
              "stage": "brief", "mode": chosen}
    if test_hook:
        marker["test_mode"] = "always_deny"
    marker_path = os.path.join(root, ".logo-run", "active.json")
    os.makedirs(os.path.dirname(marker_path), exist_ok=True)
    with open(marker_path, "w", encoding="utf-8") as handle:
        json.dump(marker, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return state, []


def card_text(state):
    """One short stage card; never the whole SPEC."""
    stage = state.get("stage", "brief")
    path = os.path.join(CARDS_DIR, stage + ".md")
    body = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as handle:
            body = handle.read().strip()
    row = stage_row(stage)
    lines = [f"Stage: {stage}  Mode: {state.get('mode')}"]
    if state.get("missing_capabilities"):
        lines.append("Missing capabilities (named, concept mode): "
                     + ", ".join(state["missing_capabilities"]))
    if body:
        lines.append(body)
    if row:
        gate, picker, delivery, required = row[1], row[2], \
            row[3], row[4]
        lines.append("Required files: " + ", ".join(required))
        lines.append(
            "Pass test: files exist"
            + (f" + gate_validator --through {gate} passes"
               if gate else " + full gate_validator passes")
            + "; submit computes, typed claims do not count.")
        lines.append(
            f"Picker allowed: {picker}; "
            f"delivery allowed: {delivery} "
            "(hook reads this stage from the state file).")
    lines.append("Next: do this stage, save files, "
                 "run `run.py submit`.")
    return "\n".join(lines)


def _required_problems(state):
    stage = state.get("stage")
    row = stage_row(stage)
    if row is None:
        return []
    problems = []
    minimum = MIN_FILES.get(stage, 1)
    for pattern in row[4]:
        found = [path for path in glob.glob(
            os.path.join(state["root"], pattern))
            if os.path.isfile(path) and os.path.getsize(path) > 0]
        if len(found) < minimum:
            problems.append(
                f"{stage}: need {minimum} non-empty file(s) "
                f"matching {pattern}, found {len(found)}")
    return problems


def _run_bundled(script, *arguments):
    """Run one of the two bundled validators."""
    return subprocess.run(
        [sys.executable, script, *arguments],
        capture_output=True, text=True, check=False, shell=False)


def _validator_problems(state):
    ledger = state.get("ledger") or ""
    if not ledger:
        return ["no ledger recorded in state: gate validator "
                "cannot run, stage cannot pass on claims"]
    if not os.path.isabs(ledger):
        ledger = os.path.join(state["root"], ledger)
    if not os.path.isfile(ledger):
        return ["ledger cannot be opened: " + ledger]
    gate = stage_row(state["stage"])[1]
    arguments = ["--through", gate] if gate else []
    result = _run_bundled(VALIDATOR, *arguments, ledger)
    return [line[len("BLOCKED: "):]
            for line in result.stdout.splitlines()
            if line.startswith("BLOCKED: ")]


def _naming_problems(state):
    """Naming ends at judges: its own validator must pass there."""
    record = state.get("naming") or ""
    if state.get("stage") != "judges" or not record:
        return []
    if not os.path.isabs(record):
        record = os.path.join(state["root"], record)
    if not os.path.isfile(record):
        return ["naming run record cannot be opened: " + record]
    result = _run_bundled(NAMING_VALIDATOR, record)
    if result.returncode == 0:
        return []
    found = ["naming: " + line[len("BLOCKED: "):]
             for line in result.stdout.splitlines()
             if line.startswith("BLOCKED: ")]
    return found or ["naming validator did not run: "
                     + result.stderr.strip()[-200:]]


def submit(state_path):
    """Compute stage evidence; advance or list what is missing."""
    state = load_state(state_path)
    stage = state.get("stage")
    if stage == "done":
        return state, ["run already done"]
    if stage == "deliver" and state.get("mode") == "concept":
        problems = _required_problems(state)
        # Concept delivery is the report only, never a kit.
        problems += [p for p in _validator_problems(state)
                     if "kit" in p.lower()]
    else:
        problems = _required_problems(state)
        problems += _validator_problems(state)
        problems += _naming_problems(state)
    state.setdefault("history", []).append({
        "stage": stage,
        "event": "submit-pass" if not problems else "submit-block",
        "at": _now(), "invocation_id": uuid.uuid4().hex,
        "problems": problems[:10]})
    if not problems:
        index = STAGE_NAMES.index(stage)
        state["stage"] = STAGE_NAMES[index + 1]
        marker_path = os.path.join(state["root"], ".logo-run",
                                   "active.json")
        if os.path.isfile(marker_path):
            with open(marker_path, encoding="utf-8") as handle:
                marker = json.load(handle)
            marker["stage"] = state["stage"]
            with open(marker_path, "w", encoding="utf-8") as handle:
                json.dump(marker, handle, indent=2,
                          sort_keys=True)
                handle.write("\n")
    save_state(state_path, state)
    return state, problems


def report_text(state):
    lines = [
        f"Run {state.get('run_id')} mode={state.get('mode')} "
        f"stage={state.get('stage')}",
        "Missing capabilities: "
        + (", ".join(state.get("missing_capabilities") or [])
           or "none"),
    ]
    if not state.get("naming"):
        lines.append("Naming validator: not run (no --naming record; "
                     "the name came from outside this run).")
    if state.get("mode") == "concept":
        lines.append("Concept mode: concepts only, missing "
                     "checks named above, no final kit.")
    for entry in state.get("history", []):
        lines.append(f"- {entry.get('at')} {entry.get('stage')} "
                     f"{entry.get('event')}"
                     + (": " + "; ".join(entry["problems"][:3])
                        if entry.get("problems") else ""))
    return "\n".join(lines)


def hook_test_text(state):
    return (
        "Hook-fire test armed: state carries "
        "test_mode=always_deny.\n"
        "Now trigger any picker (AskUserQuestion) or file "
        "delivery (SendUserFile) in this host.\n"
        "- Denied with 'always_deny' = hooks fire here; "
        "enforcement is real on this host.\n"
        "- Picker/file shown = hooks do not fire here; label "
        "the run enforcement: none, provisional, kit blocked.\n"
        "Then re-run `run.py start` without --test-hook for "
        "the real run.")


def main(argv):
    parser = argparse.ArgumentParser(prog="run.py")
    sub = parser.add_subparsers(dest="command", required=True)
    start_parser = sub.add_parser("start")
    start_parser.add_argument("--dir", default=".")
    start_parser.add_argument("--ledger", default="")
    start_parser.add_argument(
        "--naming", default="",
        help="naming run record (JSON); its validator must pass "
             "before the logo stages")
    start_parser.add_argument(
        "--mode", choices=["auto", "concept", "full"],
        default="auto")
    start_parser.add_argument("--test-hook", action="store_true")
    for name in CAPABILITIES:
        start_parser.add_argument("--" + name,
                                  action="store_true")
    for name in ("card", "submit", "report", "status"):
        item = sub.add_parser(name)
        item.add_argument("--dir", default=".")
    args = parser.parse_args(argv)
    if args.command == "start":
        capabilities = {name: getattr(args, name)
                        for name in CAPABILITIES}
        state, problems = start(args.dir, capabilities,
                                ledger=args.ledger,
                                mode=args.mode,
                                test_hook=args.test_hook,
                                naming=args.naming)
        if problems:
            print("\n".join("BLOCKED: " + p for p in problems))
            return 1
        print(card_text(state))
        if args.test_hook:
            print(hook_test_text(state))
        return 0
    state_path = find_state(args.dir)
    if state_path is None:
        print("BLOCKED: no .branding-run/state.json found in "
              "this folder or any parent; run `run.py start`")
        return 1
    if args.command == "submit":
        state, problems = submit(state_path)
        if problems:
            print("\n".join("BLOCKED: " + p for p in problems))
            return 1
        print(card_text(state))
        return 0
    state = load_state(state_path)
    print(report_text(state) if args.command in
          ("report", "status") else card_text(state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
