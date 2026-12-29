"""Run state machine: code owns the run, model does the work.

v0.23 diagnosis fix. The run is owned by code: run.py creates
the state, hooks read the stage from the state file, and concept
mode never packages a kit.

v0.29 concept-start ledger fix. Start creates the ledger:
run.py start records a ledger it created or verified, and a
run without a ledger never reaches submit. Omitting --ledger
creates run.jsonl in the run folder; an explicit --ledger must
already exist and be writable, or start refuses with the
instruction instead of creating a run submit cannot pass.

v0.31: export is code-owned. Export is code-owned: run.py
export copies artefacts from disk with a hash manifest, never
overwrites an earlier export, and refuses blocked, sketch,
changed, or missing evidence.

v0.30: record + witnessed approval. Approvals are witnessed,
not typed: record writes picker and acceptance events, a typed
approval matches a hook-witnessed user prompt or the run stays
provisional, and kit files live only in out/kit at full deliver.
run.py record picker|brief-signoff|provisional-acceptance
derives seq/ts/hash/scope/artifact hash itself; hand-written
G0 JSON is no longer needed.

v0.32: picker taps witness approval (PostToolUse), record
selection|generation-depth|depth-disclosure|depth-permission,
approval binds the approve option or a clear yes (a rejection
never counts, one witness hash+ts consumed once), export
--judge at any stage/mode. Approvals are witnessed, not
typed: a picker tap or a clear-yes prompt witnesses approval
once, a rejection never counts, and export --judge is
read-only evidence, never delivery.

v0.33: a tap must answer the recorded question on its approve
option; a typed approval is a plain yes in full. Rules shared in
approval.py. export --judge writes one Markdown file.

v0.34: sketch approval is witnessed, start archives the run
before it, and nothing drawn before the brief is accepted.

Commands:
  start   test capabilities, pick concept/full mode, create
          .branding-run/state.json (+ .logo-run/active.json
          compatibility marker) and the run ledger -- the model
          never creates its own lock by hand, and never needs
          to remember to.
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

  stop    end the run on the user's word (the hook asks them).

Sketch mode (--mode sketch) is the short route for first ideas:
brief approved in the user's words, three sketches, one labelled
sheet. No ledger, no gates, never a candidate and never a kit.

Modes: full only when search, browser, separate agents, image
tool and human testers all work; otherwise concept, with every
missing capability named. Concept mode promises concepts with
missing checks listed and never packages a kit.
"""
import argparse
import datetime
import hashlib
import hmac
import glob
import importlib.util
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
import unicodedata
import uuid


def _load_tool(name):
    """A bundled module, by path: never another package that
    happens to have the same name, and it works under python -I."""
    spec = importlib.util.spec_from_file_location(
        "branding_maker_" + name, os.path.join(os.path.dirname(
            os.path.abspath(__file__)), name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


approval_rules = _load_tool("approval")
judge_export = _load_tool("judge_export")

VALIDATOR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "gate_validator.py")
NAMING_VALIDATOR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "brand-naming", "checkers", "run_validator.py")
CARDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "cards")
CAPABILITIES = ("search", "browser", "agents", "image", "human")
# Default ledger lives in the run folder, not .branding-run/:
# the hook denies direct writes to the state folders, and the
# model must be able to append ledger events.
DEFAULT_LEDGER = "run.jsonl"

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
SKETCH_STAGES = [
    ("brief", None, True, False, ["out/brief.md"]),
    ("sketch", None, True, False, ["out/sketches/*"]),
]
FINISHED = ("done", "stopped")
IMAGE_SUFFIXES = (".svg", ".png", ".jpg", ".jpeg", ".webp",
                  ".ico", ".eps", ".ai")
# one run's own records, moved aside when the next run starts
RUN_RECORDS = ("state.json", "user-prompts.jsonl", "prompt-secret",
               "hook-seen", "room-owners.jsonl")
MIN_FILES = {"rooms": 3, "judges": 2, "logo-drawing": 3,
             "sketch": 3}
PRESENT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "present.py")


def stages_for(state):
    return SKETCH_STAGES if state.get("mode") == "sketch" \
        else STAGES


def stage_row(state):
    for row in stages_for(state):
        if row[0] == state.get("stage"):
            return row
    return None


def next_stage(state):
    names = [row[0] for row in stages_for(state)] + ["done"]
    return names[names.index(state["stage"]) + 1]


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
    if requested in ("concept", "sketch"):
        return requested, missing
    if requested == "full" and missing:
        return None, missing
    return ("concept" if missing else "full"), missing


def _unfinished(root):
    """An active run must be stopped before a new one starts, so a
    restart cannot silently drop its gates."""
    path = os.path.join(root, ".branding-run", "state.json")
    if not os.path.isfile(path):
        return []
    state = load_state(path)
    if state.get("stage") in FINISHED or state.get("test_mode"):
        return []
    return [f"a {state.get('mode')} run is already at stage "
            f"{state.get('stage')}: continue it with `run.py card`, "
            "or end it with `run.py stop`"]


def _keep_records(root, run_id):
    """Move one run's records aside and copy its out/ folder."""
    run_dir = os.path.join(root, ".branding-run")
    target = os.path.join(run_dir, "history", run_id)
    os.makedirs(target, exist_ok=True)
    for name in RUN_RECORDS:
        source = os.path.join(run_dir, name)
        if os.path.isfile(source):
            os.replace(source, os.path.join(target, name))
    out = os.path.join(root, "out")
    if os.path.isdir(out):
        shutil.copytree(out, os.path.join(target, "out"),
                        dirs_exist_ok=True)


def _archive_previous(root):
    """Keep the finished run's records; returns every earlier run.

    They go to .branding-run/history/, so a restart never erases
    what happened.
    """
    path = os.path.join(root, ".branding-run", "state.json")
    if not os.path.isfile(path):
        return []
    old = load_state(path)
    earlier = old.get("previous_runs") or []
    if not old.get("run_id") or old.get("test_mode"):
        return earlier
    _keep_records(root, old["run_id"])
    last = (old.get("history") or [{}])[-1]
    return earlier + [{
        "run_id": old["run_id"], "mode": old.get("mode"),
        "ended": old.get("stage"), "last_stage": last.get("stage"),
        "reason": "; ".join(last.get("problems") or []),
        "ledger": old.get("ledger") or "", "at": last.get("at")}]


def earlier_run_lines(state):
    return [f"Earlier run in this folder: {run.get('mode')} mode, "
            + ("finished" if run.get("ended") == "done" else
               f"stopped at stage {run.get('last_stage')}; it did "
               "not pass")
            + (f" (reason: {run['reason']})"
               if run.get("reason") else "")
            for run in state.get("previous_runs") or []]


def _resolve_ledger(root, ledger, chosen):
    """Ledger start records: created or verified, never assumed.

    Returns (recorded_path, problems). Sketch mode has no ledger.
    No --ledger: create DEFAULT_LEDGER in the run folder (an
    existing non-empty one is an earlier run's evidence and is
    never truncated or silently adopted). Explicit --ledger:
    the file must already exist and be writable.
    """
    if chosen == "sketch":
        return ledger, []
    if not ledger:
        path = os.path.join(root, DEFAULT_LEDGER)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return None, [
                f"default ledger {DEFAULT_LEDGER} already has "
                "events from an earlier run: pass --ledger "
                "<new empty file> for this run, or move the old "
                "ledger aside; start never truncates evidence"]
        try:
            os.makedirs(root, exist_ok=True)
            with open(path, "a", encoding="utf-8"):
                pass
        except OSError as error:
            return None, [
                f"cannot create default ledger {path}: {error}; "
                "fix the folder permissions, or pass --ledger "
                "<existing writable file>"]
        return DEFAULT_LEDGER, []
    path = ledger if os.path.isabs(ledger) \
        else os.path.join(root, ledger)
    if not os.path.isfile(path):
        return None, [
            f"ledger {ledger} does not exist: create it empty "
            "first, or omit --ledger and start creates "
            f"{DEFAULT_LEDGER} itself"]
    if not os.access(path, os.W_OK):
        return None, [
            f"ledger {ledger} is not writable: fix its "
            "permissions, or omit --ledger and start creates "
            f"{DEFAULT_LEDGER} itself"]
    return ledger, []


def start(directory, capabilities, ledger="", mode="auto",
          test_hook=False, naming=""):
    """Create run state + markers. Returns (state, problems)."""
    chosen, missing = decide_mode(capabilities, mode)
    if chosen is None:
        return None, ["full mode refused, missing capabilities: "
                      + ", ".join(missing)
                      + " (concept mode names them instead)"]
    root = os.path.abspath(directory)
    active = _unfinished(root)
    if active:
        return None, active
    ledger, problems = _resolve_ledger(root, ledger, chosen)
    if problems:
        return None, problems
    previous = _archive_previous(root)
    state = {
        "version": "0.35.0",
        "previous_runs": previous,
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
    secret_path = os.path.join(root, ".branding-run",
                               "prompt-secret")
    if not os.path.isfile(secret_path):
        with open(secret_path, "w", encoding="utf-8") as handle:
            handle.write(secrets.token_hex(32) + "\n")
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


def _pass_test(gate, sketch):
    if sketch:
        return ""
    return f" + gate_validator --through {gate} passes" if gate \
        else " + full gate_validator passes"


def card_text(state):
    """One short stage card; never the whole SPEC."""
    stage = state.get("stage", "brief")
    sketch = state.get("mode") == "sketch"
    path = os.path.join(CARDS_DIR, ("sketch-" if sketch else "")
                        + stage + ".md")
    body = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as handle:
            body = handle.read().strip()
    row = stage_row(state)
    lines = [f"Stage: {stage}  Mode: {state.get('mode')}"]
    if not sketch:
        lines.append(
            f"Ledger: {state.get('ledger') or DEFAULT_LEDGER} "
            "(append events here; submit validates it)")
    if state.get("missing_capabilities") and not sketch:
        lines.append("Missing capabilities (named, concept mode): "
                     + ", ".join(state["missing_capabilities"]))
    if body:
        lines.append(body)
    if row:
        gate, picker, delivery, required = row[1], row[2], \
            row[3], row[4]
        lines.append("Required files: " + ", ".join(required))
        lines.append(
            "Pass test: files exist" + _pass_test(gate, sketch)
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
    row = stage_row(state)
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


def _sync_marker(state):
    """Keep the compatibility marker's stage + ledger current."""
    marker_path = os.path.join(state["root"], ".logo-run",
                               "active.json")
    if not os.path.isfile(marker_path):
        return
    with open(marker_path, encoding="utf-8") as handle:
        marker = json.load(handle)
    marker["stage"] = state.get("stage", marker.get("stage"))
    marker["ledger"] = state.get("ledger", "")
    with open(marker_path, "w", encoding="utf-8") as handle:
        json.dump(marker, handle, indent=2, sort_keys=True)
        handle.write("\n")


def _legacy_ledger(state):
    """Recover a pre-v0.29 run whose state records no ledger.

    Creates and records the default ledger so submit validates
    real (missing) evidence instead of dead-ending. An existing
    non-empty default is never adopted silently.
    """
    path = os.path.join(state["root"], DEFAULT_LEDGER)
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        return [f"no ledger recorded in state, but "
                f"{DEFAULT_LEDGER} already has events: it is "
                "not adopted silently; stop this run and "
                f"re-run start --ledger {DEFAULT_LEDGER}, or "
                "rename it and submit again to create a fresh "
                "ledger"]
    try:
        with open(path, "a", encoding="utf-8"):
            pass
    except OSError as error:
        return [f"no ledger recorded in state and default "
                f"ledger {path} cannot be created: {error}; "
                "fix the folder permissions, or stop and "
                "re-run start --ledger <existing writable file>"]
    state["ledger"] = DEFAULT_LEDGER
    _sync_marker(state)
    return []


def _stage_gate(state):
    row = stage_row(state)
    return row[1] if row else None


def _validator_problems(state, *chosen_gate):
    """Validator result at the stage's gate, or at a chosen one."""
    ledger = state.get("ledger") or ""
    if not ledger:
        problems = _legacy_ledger(state)
        if problems:
            return problems
        ledger = state["ledger"]
    if not os.path.isabs(ledger):
        ledger = os.path.join(state["root"], ledger)
    if not os.path.isfile(ledger):
        return ["ledger cannot be opened: " + ledger
                + "; recovery: create it empty at that path "
                "and re-record the evidence, or stop and "
                "re-run start without --ledger to create "
                + DEFAULT_LEDGER]
    gate = chosen_gate[0] if chosen_gate else _stage_gate(state)
    witness = os.path.join(state["root"], ".branding-run",
                           "user-prompts.jsonl")
    arguments = ["--user-prompts", witness] + \
        (["--through", gate] if gate else [])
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


SKETCH_PICKER = {
    "title": "Approve this brief?", "options": [
        {"label": "Approve brief", "approve": True},
        {"label": "Change it"}]}


def _sketch_approval(state, approved):
    """(source, problems) for the brief approval in sketch mode.

    The hook leaves hook-seen when this host runs it. Then the yes
    must be the user's own answer after brief.md was last saved.
    """
    label = approval_rules.approve_label(SKETCH_PICKER)
    is_label = approval_rules.plain_label(approved) == label
    if not is_label and not approval_rules.is_plain_yes(approved):
        return "", ["brief: not approved yet; show it, ask "
                    f"{SKETCH_PICKER['title']!r} with the options "
                    "'Approve brief' and 'Change it', then submit "
                    "with --approved \"<the user's own words>\". A "
                    "yes with conditions is not a yes"]
    if not os.path.isfile(os.path.join(
            state["root"], ".branding-run", "hook-seen")):
        return "typed_unwitnessed", []
    saved = os.path.getmtime(
        os.path.join(state["root"], "out", "brief.md"))
    shown = dict(SKETCH_PICKER, ts=datetime.datetime.fromtimestamp(
        saved, datetime.timezone.utc).isoformat())
    digest = _prompt_digest(state, approved)
    for tap in ([True, False] if is_label else [False]):
        match = _witness_match(state, [], shown, digest, tap)
        if match is not None:
            return match.get("source"), []
    return "", ["brief approval is typed, not witnessed: the user "
                "has not said that since brief.md was last saved. "
                f"Show the brief, ask exactly {shown['title']!r} "
                "with exactly 'Approve brief' and 'Change it', or "
                "save the brief again and let the user reply to it"]


def _early_drawings(state):
    """Image files made in out/ since start, before the brief."""
    started = datetime.datetime.fromisoformat(
        state["created_at"]).timestamp()
    out = os.path.join(state["root"], "out")
    early = [os.path.relpath(path, state["root"]) for path in
             sorted(glob.glob(os.path.join(out, "**", "*"),
                              recursive=True))
             if path.lower().endswith(IMAGE_SUFFIXES)
             and os.path.getmtime(path) > started]
    return ["drawn before the brief was approved: "
            + ", ".join(early[:5]) + ". Move them out of out/; "
            "logos are drawn from an approved brief"] \
        if early else []


def _sketch_brief(state, approved):
    problems = _early_drawings(state)
    if problems:
        return problems
    source, problems = _sketch_approval(state, approved.strip())
    if not problems:
        state["brief_approval"] = approved.strip()
        state["brief_approval_source"] = source
    return problems


def _sketch_problems(state, approved):
    """Brief: the user's own yes. Sketch: build the labelled sheet."""
    if state["stage"] == "brief":
        return _sketch_brief(state, approved)
    out = os.path.join(state["root"], "out")
    result = _run_bundled(
        PRESENT, "--sketches", os.path.join(out, "sketches"),
        "--sheet-out", os.path.join(out, "sketches.html"))
    if result.returncode == 0:
        return []
    return [line[len("BLOCKED: "):]
            for line in result.stdout.splitlines()
            if line.startswith("BLOCKED: ")] \
        or ["sketch sheet failed: " + result.stderr.strip()[-200:]]


def _stage_problems(state, approved):
    problems = _required_problems(state)
    if state.get("mode") == "sketch":
        return problems or _sketch_problems(state, approved)
    if state["stage"] == "deliver" \
            and state.get("mode") == "concept":
        # Concept delivery is the report only, never a kit.
        return problems + [p for p in _validator_problems(state)
                           if "kit" in p.lower()]
    return problems + _validator_problems(state) \
        + _naming_problems(state)


def _move_to(state, stage):
    """Set the stage in the state and the compatibility marker."""
    state["stage"] = stage
    if stage in FINISHED:
        state["finished_at"] = time.time()
    _sync_marker(state)


def stop(directory, reason=""):
    """End the run. Also clears an armed session with no run."""
    root = os.path.abspath(directory)
    path = find_state(root) or os.path.join(
        root, ".branding-run", "state.json")
    state = load_state(path) if os.path.isfile(path) else {
        "root": root, "mode": "none", "history": []}
    state.setdefault("history", []).append({
        "stage": state.get("stage", "none"), "event": "stop",
        "at": _now(), "problems": [reason] if reason else []})
    _move_to(state, "stopped")
    save_state(path, state)
    return state


def submit(state_path, approved=""):
    """Compute stage evidence; advance or list what is missing."""
    state = load_state(state_path)
    stage = state.get("stage")
    if stage in FINISHED:
        return state, [f"run already {stage}"]
    problems = _stage_problems(state, approved)
    state.setdefault("history", []).append({
        "stage": stage,
        "event": "submit-pass" if not problems else "submit-block",
        "at": _now(), "invocation_id": uuid.uuid4().hex,
        "problems": problems[:10]})
    if not problems:
        _move_to(state, next_stage(state))
    save_state(state_path, state)
    return state, problems



SELF_ACCEPTORS = {"consumer", "model", "self", "agent", "ai",
                  "claude", "orchestrator", "generator"}
RECORD_DECISIONS = {"provisional-acceptance", "brief-signoff",
                    "direction", "select-finalist",
                    "beyond-depth-8"}
VISUAL_DECISIONS = {"direction", "select-finalist"}


def _event_hash(event, prev_hash):
    payload = {k: v for k, v in event.items() if k != "hash"}
    canonical = json.dumps(payload, sort_keys=True,
                           separators=(",", ":"))
    return hashlib.sha256(
        (prev_hash + canonical).encode()).hexdigest()


def _read_ledger(path):
    events = []
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    events.append(json.loads(line))
    except (OSError, ValueError) as error:
        return None, [f"ledger is not readable JSONL: {error}; "
                      "record never repairs evidence silently"]
    return events, []


def _ledger_events(state):
    ledger = state.get("ledger") or ""
    if not ledger:
        return None, ["no ledger recorded; run.py start first"]
    path = ledger if os.path.isabs(ledger) else os.path.join(
        state["root"], ledger)
    if not os.path.isfile(path):
        return None, ["ledger cannot be opened: " + path]
    events, problems = _read_ledger(path)
    if problems:
        return None, problems
    for index, event in enumerate(events):
        if event.get("seq") != index + 1:
            return None, [
                f"ledger seq gap at event {index + 1}; record "
                "refuses to append onto broken evidence"]
    return (path, events), []


def _next_ts(events):
    now = datetime.datetime.now(datetime.timezone.utc)
    if events:
        try:
            last = datetime.datetime.fromisoformat(
                str(events[-1].get("ts")).replace("Z", "+00:00"))
        except ValueError:
            last = None
        if last is not None and now <= last:
            now = last + datetime.timedelta(milliseconds=1)
    return now.isoformat()


def _first_event(events, kind):
    return next((e for e in events if e.get("kind") == kind), None)


def _required_tokens(events):
    preflight = _first_event(events, "preflight") or {}
    capabilities = preflight.get("capabilities") or {}
    handoff = _first_event(events, "handoff")
    tokens = set()
    if handoff is not None and not handoff.get("approved"):
        tokens.add("provisional_handoff")
    for capability in ("subagents", "ai_hero", "search",
                       "human_approver", "network", "tools"):
        if capabilities and not capabilities.get(capability):
            tokens.add(f"degraded:{capability}")
    return tokens, capabilities


def _prompt_digest(state, text):
    secret_path = os.path.join(state["root"], ".branding-run",
                               "prompt-secret")
    if not os.path.isfile(secret_path):
        return ""
    with open(secret_path, encoding="utf-8") as handle:
        secret = handle.read().strip()
    normalized = unicodedata.normalize(
        "NFC", str(text or "").replace("\r\n", "\n")).strip()
    return hmac.new(secret.encode(), normalized.encode(),
                    hashlib.sha256).hexdigest()


def _used_witness_keys(events):
    """Consumed witnesses, keyed by hash + timestamp: the same
    yes said again later is a new witness, one witness (even
    duplicated in the file) is consumed once."""
    keys = set()
    for event in events:
        approval = event.get("approval")
        if isinstance(approval, dict) \
                and approval.get("prompt_sha256"):
            keys.add((str(approval["prompt_sha256"]),
                      str(approval.get("prompt_ts") or "")))
    return keys


def _answers_to(state, picker):
    """(taps on this question, all replies) since the picker."""
    shown = approval_rules.event_picker_sha256(picker)
    asked_at = str(picker.get("ts") or "")
    later = [entry for entry in _witness_entries(os.path.join(
        state["root"], ".branding-run", "user-prompts.jsonl"))
        if str(entry.get("ts") or "") > asked_at]
    replies = [entry for entry in later
               if entry.get("source") != "picker_tap"
               or entry.get("picker_sha256") == shown]
    return [entry for entry in replies
            if entry.get("source") == "picker_tap"], replies


def _witness_match(state, events, picker, digest, tap):
    """The witness that answers this picker, or None.

    Tap: the latest tap on this same question. Prompt: the first
    reply after the picker; a later "yes" answers something else.
    """
    taps, replies = _answers_to(state, picker)
    found = taps[-1:] if tap else replies[:1]
    if not digest or not found:
        return None
    entry = found[0]
    key = (digest, str(entry.get("ts") or ""))
    is_tap = entry.get("source") == "picker_tap"
    if entry.get("prompt_sha256") != digest or is_tap != tap \
            or key in _used_witness_keys(events):
        return None
    return entry


def _witness_entries(witness_path):
    entries = []
    if not os.path.isfile(witness_path):
        return entries
    with open(witness_path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                entries.append(json.loads(line))
    return entries


def _approval(state, events, picker, approval_text, label):
    """Match approval to a hook witness, or refuse.

    `label` is the one option whose tap records this event: the
    option marked approve, or the chosen candidate's option.
    """
    text = str(approval_text or "").strip()
    is_label = bool(label) \
        and approval_rules.plain_label(text) == label
    plain_yes = picker.get("decision") in \
        approval_rules.APPROVE_DECISIONS \
        and approval_rules.is_plain_yes(text)
    if not is_label and not plain_yes:
        return None, [
            f"this is not an approval: it must be the option "
            f"{label!r}, or for a yes/no question a short plain yes. "
            "A yes with conditions is not a yes: settle the "
            "condition, record the picker again and ask again"]
    if is_label:
        digest = _prompt_digest(state, label)
        match = _witness_match(state, events, picker, digest, True)
        if match is not None:
            return {"source": "picker_tap", "prompt_sha256": digest,
                    "prompt_ts": match.get("ts"),
                    "option_label": label}, []
    digest = _prompt_digest(state, text)
    match = _witness_match(state, events, picker, digest, False)
    if match is not None:
        return {"source": "user_prompt_submit",
                "prompt_sha256": digest, "clear_yes": True,
                "prompt_ts": match.get("ts")}, []
    _tokens, capabilities = _required_tokens(events)
    if capabilities.get("enforcement_hooks"):
        return None, [
            "approval is typed, not witnessed: the user has not "
            "answered this recorded picker with that text. Ask "
            f"exactly {picker.get('title')!r} with exactly the "
            "recorded option labels, or let the user reply right "
            "after it (hooks are claimed in preflight)"]
    return {"source": "typed_unwitnessed"}, []


OPTION_FLAGS = {"recommended", "approve"}


def _picker_option(raw):
    parts = [part.strip() for part in raw.split("|")]
    flags = {flag.strip().lower() for part in parts[2:]
             for flag in part.split(",") if flag.strip()}
    if len(parts) < 2 or not parts[0] or not parts[1] \
            or flags - OPTION_FLAGS:
        return None
    option = {"label": parts[0], "tradeoff": parts[1],
              "recommended": "recommended" in flags}
    if "approve" in flags:
        option["approve"] = True
    return option


def _picker_options(options, decision):
    parsed = [_picker_option(raw)
              for raw in options.get("option") or []]
    if None in parsed:
        return None, ["each --option is 'label|tradeoff|flags'; "
                      "flags: recommended, approve"]
    if len(parsed) < 2 or sum(
            1 for o in parsed if o["recommended"]) != 1:
        return None, ["picker needs at least two options and "
                      "exactly one recommended"]
    if len({approval_rules.plain_label(o["label"])
            for o in parsed}) != len(parsed):
        return None, ["picker option labels must differ"]
    problems = _approve_flag_problems(parsed, decision)
    return (None if problems else parsed), problems


def _approve_flag_problems(parsed, decision):
    if decision not in approval_rules.APPROVE_DECISIONS:
        return [f"decision {decision} has no approve option; "
                "the tapped option is the answer"] \
            if any(o.get("approve") for o in parsed) else []
    if approval_rules.approve_label({"options": parsed}):
        return []
    return [f"decision {decision} needs exactly one option marked "
            "approve, and its label starts with a yes: "
            "'Approve brief|draw next|recommended,approve'"]


def _picker_presentation(options):
    presentation = options.get("presentation") or "host_picker"
    if presentation != "host_picker" and not str(
            options.get("fallback_reason") or "").strip():
        return None, ["fallback presentation needs "
                      "--fallback-reason"]
    return presentation, []


def _visual_picker_fields(decision, events, options, capabilities):
    if decision not in VISUAL_DECISIONS:
        return {}, []
    if not any(e.get("kind") == "visual_pick_sheet"
               and e.get("decision") == decision for e in events):
        return None, [f"visual decision {decision} needs a "
                      "visual_pick_sheet event first; marks are "
                      "seen before the picker"]
    if capabilities.get("image_options"):
        return {"image_options": True}, []
    reason = str(options.get("image_fallback_reason") or "").strip()
    if reason:
        return {"image_fallback_reason": reason}, []
    return None, ["visual picker needs image options or "
                  "--image-fallback-reason"]


def _record_picker(state, events, options):
    decision = options.get("decision") or ""
    if decision not in RECORD_DECISIONS:
        return None, [f"decision {decision!r} is not one of "
                      f"{sorted(RECORD_DECISIONS)}"]
    if not str(options.get("status_line") or "").strip():
        return None, ["picker needs --status-line naming "
                      "provisional/blocked state"]
    if not str(options.get("title") or "").strip():
        return None, ["picker needs --title: the exact question "
                      "the user will see"]
    parsed, problems = _picker_options(options, decision)
    if problems:
        return None, problems
    presentation, problems = _picker_presentation(options)
    if problems:
        return None, problems
    tokens, capabilities = _required_tokens(events)
    visual, problems = _visual_picker_fields(
        decision, events, options, capabilities)
    if problems:
        return None, problems
    return _picker_event(state, decision, presentation, options,
                         parsed, visual, tokens), []


def _picker_event(state, decision, presentation, options, parsed,
                  visual, tokens):
    event = {
        "kind": "decision_picker", "decision": decision,
        "presentation": presentation,
        "title": options["title"].strip(),
        "status_line": options["status_line"],
        "provisional_visible": bool(tokens)
        or state.get("mode") == "concept",
        "options": parsed,
    }
    event.update(visual)
    if presentation == "host_picker":
        event["tap_reply"] = True
    else:
        event["fallback_reason"] = options["fallback_reason"]
    return event


def _acceptance_picker(events, kind, options):
    decision = kind
    event_kind = {"brief-signoff": "brief_signoff",
                  "provisional-acceptance":
                  "provisional_acceptance"}[kind]
    if _first_event(events, event_kind) is not None:
        return None, [f"{event_kind} already recorded; a second "
                      "acceptance is never appended silently"]
    picker = approval_rules.latest_picker(events, event_kind)
    if picker is None:
        return None, [f"record picker --decision {decision} "
                      "before the acceptance it presents"]
    by = str(options.get("by") or "").strip()
    if not by or by.lower() in SELF_ACCEPTORS:
        return None, ["acceptance needs --by <named Approver>"]
    return (picker, by), []


def _brief_signoff_event(state, options, by, approval):
    brief = options.get("brief") or "out/brief.md"
    path = brief if os.path.isabs(brief) else os.path.join(
        state["root"], brief)
    if not os.path.isfile(path):
        return None, [f"brief file {brief} does not exist; "
                      "sign-off binds the brief artifact"]
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    return {"kind": "brief_signoff", "signed_by": by,
            "artifact": {"path": brief, "sha256": digest},
            "scope_tokens": ["brief"], "approval": approval}, []


def _record_acceptance(state, events, kind, options):
    found, problems = _acceptance_picker(events, kind, options)
    if problems:
        return None, problems
    picker, by = found
    tokens, _capabilities = _required_tokens(events)
    approval, problems = _approval(
        state, events, picker, options.get("approval_text"),
        approval_rules.approve_label(picker))
    if problems:
        return None, problems
    if kind == "brief-signoff":
        problems = _early_drawings(state)
        if problems:
            return None, problems
        return _brief_signoff_event(state, options, by, approval)
    if not tokens:
        return None, ["no provisional scope required; "
                      "provisional acceptance is not recorded "
                      "for a full run"]
    return {"kind": "provisional_acceptance", "accepted_by": by,
            "scope_tokens": sorted(tokens),
            "approval": approval}, []


def _named_approver(options, what):
    by = str(options.get("by") or "").strip()
    if not by or by.lower() in SELF_ACCEPTORS:
        return "", [f"{what} needs --by <named Approver>"]
    return by, []


def _record_selection(state, events, options):
    if _first_event(events, "selection") is not None:
        return None, ["selection already recorded; a second "
                      "selection is never appended silently"]
    picker = approval_rules.latest_picker(events, "selection")
    if picker is None:
        return None, ["record picker --decision select-finalist "
                      "before the selection it presents"]
    by, problems = _named_approver(options, "selection")
    if problems:
        return None, problems
    candidate = str(options.get("candidate") or "").strip()
    label = approval_rules.candidate_label(picker, candidate)
    if not label:
        return None, [f"candidate {candidate!r} is not an option "
                      "on the select-finalist picker"]
    approval, problems = _approval(
        state, events, picker, options.get("approval_text"), label)
    if problems:
        return None, problems
    return {"kind": "selection", "candidate": candidate,
            "selected_by": by, "decision": "select-finalist",
            "approval": approval}, []


DEPTH_LADDER = (4, 8)
IDEA_QUALITIES = {"good", "weak", "none_good"}


def _depth_shape_problems(depth, quality):
    if not isinstance(depth, int) or isinstance(depth, bool):
        return ["generation-depth needs --depth <integer>"]
    if quality not in IDEA_QUALITIES:
        return ["generation-depth --idea-quality must be "
                "good, weak, or none_good"]
    if depth < DEPTH_LADDER[0] or \
            DEPTH_LADDER[0] < depth < DEPTH_LADDER[1]:
        return [f"generation depth {depth} is off the ladder "
                "(4, then 8, then beyond 8 only with recorded "
                "permission)"]
    return []


def _depth_record_problems(events, depth, quality):
    problems = _depth_shape_problems(depth, quality)
    if problems:
        return problems
    records = [e for e in events
               if e.get("kind") == "generation_depth"]
    checks = (
        (not records and depth != DEPTH_LADDER[0],
         "generation starts at depth 4 (depth rule)"),
        (bool(records)
         and depth < int(records[-1].get("depth") or 0),
         "generation depth goes backwards"),
        (depth > DEPTH_LADDER[1] and _first_event(
            events, "depth_permission") is None,
         "generation beyond depth 8 needs recorded "
         "depth-permission first (silence is not permission)"),
    )
    return [message for failed, message in checks if failed]


def _record_generation_depth(state, events, options):
    depth = options.get("depth")
    quality = str(options.get("idea_quality") or "").strip()
    problems = _depth_record_problems(events, depth, quality)
    if problems:
        return None, problems
    return {"kind": "generation_depth", "depth": depth,
            "idea_quality": quality}, []


def _record_depth_disclosure(state, events, options):
    by, problems = _named_approver(options, "depth disclosure")
    if problems:
        return None, problems
    weak8 = any(e.get("kind") == "generation_depth"
                and e.get("depth") == DEPTH_LADDER[1]
                and e.get("idea_quality") in ("weak", "none_good")
                for e in events)
    if not weak8:
        return None, ["depth disclosure needs a weak/none_good "
                      "depth-8 generation_depth record first"]
    if _first_event(events, "depth_disclosure") is not None:
        return None, ["depth_disclosure already recorded"]
    return {"kind": "depth_disclosure", "depth": DEPTH_LADDER[1],
            "idea_quality": "none_good", "disclosed_to": by}, []


def _record_depth_permission(state, events, options):
    if _first_event(events, "depth_permission") is not None:
        return None, ["depth_permission already recorded"]
    if _first_event(events, "depth_disclosure") is None:
        return None, ["record depth-disclosure before asking "
                      "permission to go beyond depth 8"]
    picker = approval_rules.latest_picker(events,
                                          "depth_permission")
    if picker is None:
        return None, ["record picker --decision beyond-depth-8 "
                      "before the permission it presents"]
    by, problems = _named_approver(options, "depth permission")
    if problems:
        return None, problems
    approval, problems = _approval(
        state, events, picker, options.get("approval_text"),
        approval_rules.approve_label(picker))
    if problems:
        return None, problems
    return {"kind": "depth_permission", "granted_by": by,
            "scope_tokens": ["beyond_depth_8"],
            "approval": approval}, []


RECORD_KINDS = ("picker", "brief-signoff",
                "provisional-acceptance", "selection",
                "generation-depth", "depth-disclosure",
                "depth-permission")


def record(state_path, kind, options):
    """Append one picker/acceptance event; code fills evidence."""
    state = load_state(state_path)
    if state.get("mode") == "sketch":
        return None, ["sketch mode has no ledger; brief approval "
                      "is submit --approved"]
    if state.get("stage") in FINISHED:
        return None, [f"run already {state.get('stage')}"]
    found, problems = _ledger_events(state)
    if problems:
        return None, problems
    path, events = found
    handlers = {
        "picker": lambda: _record_picker(state, events, options),
        "selection": lambda: _record_selection(
            state, events, options),
        "generation-depth": lambda: _record_generation_depth(
            state, events, options),
        "depth-disclosure": lambda: _record_depth_disclosure(
            state, events, options),
        "depth-permission": lambda: _record_depth_permission(
            state, events, options),
    }
    handler = handlers.get(kind)
    if handler is not None:
        event, problems = handler()
    else:
        event, problems = _record_acceptance(
            state, events, kind, options)
    if problems:
        return None, problems
    _append_event(path, events, event)
    return event, []


def _append_event(path, events, event):
    event["seq"] = len(events) + 1
    event["ts"] = _next_ts(events)
    event["invocation_id"] = uuid.uuid4().hex
    prev = str(events[-1].get("hash") or "") if events else ""
    event["hash"] = _event_hash(event, prev)
    needs_newline = os.path.getsize(path) > 0
    if needs_newline:
        with open(path, "rb") as handle:
            handle.seek(-1, os.SEEK_END)
            needs_newline = handle.read() != b"\n"
    with open(path, "a", encoding="utf-8") as handle:
        if needs_newline:
            handle.write("\n")
        handle.write(json.dumps(event, sort_keys=True) + "\n")



EXPORT_FILES = ("brief.md", "research.md", "logo-brief.md",
                "checks.md", "sheet.md", "report.md")
EXPORT_DIRS = (("rooms", 3), ("judges", 2), ("candidates", 3))


def _export_stage_problems(state):
    problems = []
    if state.get("mode") == "sketch":
        problems.append(
            "sketch mode never exports: delivery is only the "
            "labelled out/sketches.html")
    if state.get("stage") not in ("deliver", "done"):
        problems.append(
            f"export refused at stage {state.get('stage')}: "
            "only deliver/done runs export")
    if state.get("test_mode"):
        problems.append("export refused for a hook-test run")
    return problems


def _export_required_problems(state):
    problems = []
    out = os.path.join(state["root"], "out")
    for name in EXPORT_FILES:
        path = os.path.join(out, name)
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            problems.append(f"export missing out/{name}")
    for folder, minimum in EXPORT_DIRS:
        found = [path for path in glob.glob(
            os.path.join(out, folder, "*"))
            if os.path.isfile(path) and os.path.getsize(path) > 0]
        if len(found) < minimum:
            problems.append(
                f"export missing out/{folder}/* "
                f"(need {minimum}, found {len(found)})")
    return problems


def _sha256_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _artifact_path(state, artifact):
    path = str((artifact or {}).get("path") or "")
    if not path:
        return ""
    return path if os.path.isabs(path) else os.path.join(
        state["root"], path)


def _verified_artifact(state, artifact, label, problems):
    path = _artifact_path(state, artifact)
    if not path or not os.path.isfile(path):
        problems.append(f"export missing {label} artifact {path}")
        return ""
    if _sha256_file(path) != (artifact or {}).get("sha256"):
        problems.append(
            f"export refused: {label} artifact changed since "
            "it was recorded (sha256 mismatch)")
        return ""
    return path


def _receipt_body(state, events, problems):
    receipt = next((e for e in reversed(events)
                    if e.get("kind") == "present_receipt"), None)
    if receipt is None:
        problems.append("export missing present_receipt event")
        return "", {}
    path = _verified_artifact(state, receipt.get("artifact"),
                              "present_receipt", problems)
    if not path:
        return "", {}
    try:
        with open(path, encoding="utf-8") as handle:
            return path, json.load(handle)
    except (OSError, ValueError):
        problems.append("export receipt is not readable JSON")
        return "", {}


def _ledger_prefix_matches(ledger_path, evidence):
    with open(ledger_path, "rb") as handle:
        data = handle.read()
    cuts = [index + 1 for index, byte in enumerate(data)
            if byte == 10] + [len(data)]
    return any(hashlib.sha256(data[:cut]).hexdigest() == evidence
               or hashlib.sha256(
                   data[:cut].rstrip(b"\r\n")).hexdigest() == evidence
               for cut in cuts)


def _export_evidence_problems(state, events, ledger_path, body):
    problems = []
    evidence = str(body.get("evidence_log_sha256") or "")
    if evidence and not _ledger_prefix_matches(ledger_path,
                                               evidence):
        problems.append(
            "export refused: ledger history edited since the "
            "receipt (evidence_log_sha256 matches no ledger "
            "prefix)")
    sheet = body.get("sheet") or {}
    sheet_path = _artifact_path(state, sheet)
    if sheet_path and os.path.isfile(sheet_path):
        if _sha256_file(sheet_path) != sheet.get("sha256"):
            problems.append(
                "export refused: presented sheet changed since "
                "the receipt (sha256 mismatch)")
    elif sheet:
        problems.append("export missing presented sheet artifact")
    return problems


def _export_candidate_problems(state, events, body):
    problems = []
    comparison = _first_event(events, "comparison") or {}
    bound = body.get("candidates") or {}
    for entry in comparison.get("candidates") or []:
        label = str(entry.get("candidate") or "")
        path = _verified_artifact(
            state, entry.get("artifact"),
            f"candidate {label}", problems)
        if path and bound.get(label) not in (
                None, _sha256_file(path)):
            problems.append(
                f"export refused: candidate {label} changed "
                "since the receipt")
    return problems


def _export_validator_problems(state):
    problems = _validator_problems(state)
    if state.get("mode") == "concept":
        problems = [p for p in problems if "kit" in p.lower()]
    return problems


def _export_kit_problems(state):
    kit_dir = os.path.join(state["root"], "out", "kit")
    if os.path.isdir(kit_dir) and state.get("mode") != "full":
        return ["export refused: out/kit exists in "
                f"{state.get('mode')} mode (kit bypass evidence; "
                "concept/sketch never package a kit)"]
    return []


def _export_dir_plan(state):
    plan = []
    for folder, _minimum in EXPORT_DIRS:
        for path in sorted(glob.glob(os.path.join(
                state["root"], "out", folder, "*"))):
            if os.path.isfile(path):
                plan.append((folder, path, os.path.join(
                    folder, os.path.basename(path))))
    return plan


def _export_candidate_plan(state, events):
    plan = []
    comparison = _first_event(events, "comparison") or {}
    for entry in comparison.get("candidates") or []:
        path = _artifact_path(state, entry.get("artifact"))
        if path and os.path.isfile(path):
            label = str(entry.get("candidate") or "candidate")
            plan.append(("candidate", path, os.path.join(
                "candidates",
                f"{label}-{os.path.basename(path)}")))
    return plan


def _export_kit_plan(state):
    kit_dir = os.path.join(state["root"], "out", "kit")
    if state.get("mode") != "full" or not os.path.isdir(kit_dir):
        return []
    return [("kit", path, os.path.join(
        "kit", os.path.relpath(path, kit_dir)))
        for path in sorted(glob.glob(
            os.path.join(kit_dir, "**", "*"), recursive=True))
        if os.path.isfile(path)]


def _export_plan(state, events, ledger_path, receipt_path):
    """(role, source_path, export_rel) rows copied from disk."""
    root = state["root"]
    plan = [(name[:-3], os.path.join(root, "out", name), name)
            for name in EXPORT_FILES]
    plan += _export_dir_plan(state)
    plan.append(("ledger", ledger_path, "ledger.jsonl"))
    if receipt_path:
        plan.append(("receipt", receipt_path, "receipt.json"))
    plan += _export_candidate_plan(state, events)
    plan += _export_kit_plan(state)
    naming = state.get("naming") or ""
    if naming:
        path = naming if os.path.isabs(naming) else os.path.join(
            root, naming)
        plan.append(("naming", path, "naming.json"))
    return plan


def _export_destination(state, out_parent, judge=False):
    parent = out_parent or os.path.join(state["root"], "export")
    if not os.path.isabs(parent):
        parent = os.path.join(state["root"], parent)
    parent = os.path.abspath(parent)
    for reserved in ("out", ".branding-run", ".logo-run"):
        if parent == os.path.join(state["root"], reserved) or \
                parent.startswith(os.path.join(
                    state["root"], reserved) + os.sep):
            return "", [f"export destination inside {reserved}/ "
                        "is refused"]
    stamp = datetime.datetime.now(
        datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    name = f"{str(state.get('run_id') or 'run')[:8]}-" \
        + ("judge-" if judge else "") + stamp
    destination = os.path.join(parent, name)
    if os.path.exists(destination):
        return "", ["export destination already exists; "
                    "earlier exports are never overwritten"]
    return destination, []


def _write_export(state, body, plan, destination, judge=False,
                  problems=()):
    parent = os.path.dirname(destination)
    os.makedirs(parent, exist_ok=True)
    staging = destination + ".tmp"
    if os.path.exists(staging):
        shutil.rmtree(staging)
    os.makedirs(staging)
    files = []
    for role, source, export_rel in plan:
        target = os.path.join(staging, export_rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(source, target)
        files.append({
            "role": role,
            "source_rel": judge_export.relative_to(
                source, state["root"]),
            "export_rel": export_rel,
            "sha256": _sha256_file(target),
            "bytes": os.path.getsize(target)})
    redacted = dict(state, root="")
    state_target = os.path.join(staging, "state.json")
    with open(state_target, "w", encoding="utf-8") as handle:
        json.dump(redacted, handle, indent=2, sort_keys=True)
        handle.write("\n")
    files.append({"role": "state", "source_rel": ".branding-run/state.json",
                  "export_rel": "state.json",
                  "sha256": _sha256_file(state_target),
                  "bytes": os.path.getsize(state_target)})
    if judge:
        banner = os.path.join(staging, "NOT-DELIVERY.txt")
        with open(banner, "w", encoding="utf-8") as handle:
            handle.write(
                "NOT DELIVERY - judge evidence bundle, read-only.\n"
                "This export proves nothing passed; missing and "
                "changed artefacts are listed in "
                "export-manifest.json problems.\n")
        files.append({
            "role": "banner", "source_rel": "",
            "export_rel": "NOT-DELIVERY.txt",
            "sha256": _sha256_file(banner),
            "bytes": os.path.getsize(banner)})
        for name in judge_export.write(
                staging, state.get("run_id"),
                _judge_sections(state, problems)):
            target = os.path.join(staging, name)
            files.append({
                "role": "judge-export", "source_rel": "",
                "export_rel": name, "sha256": _sha256_file(target),
                "bytes": os.path.getsize(target)})
    manifest = {
        "version": 1, "run_id": state.get("run_id"),
        "mode": state.get("mode"), "stage": state.get("stage"),
        "exported_at": _now(), "judge": judge,
        "delivery": not judge,
        "validator_version": body.get("validator_version"),
        "missing_capabilities":
            state.get("missing_capabilities") or [],
        "open_flags": body.get("open_flags") or [],
        "files": files, "problems": list(problems)}
    manifest_path = os.path.join(staging, "export-manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.rename(staging, destination)
    return os.path.join(destination, "export-manifest.json")


def _ledger_text(state):
    ledger = state.get("ledger") or ""
    path = ledger if os.path.isabs(ledger) else os.path.join(
        state["root"], ledger)
    if not ledger or not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def _loose_events(text):
    """Every readable ledger line; a broken line is skipped here
    and still shown in the ledger section."""
    events = []
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _chain_result(events):
    prev = ""
    for number, event in enumerate(events, 1):
        if event.get("hash") != _event_hash(event, prev):
            return f"Hash chain: BROKEN at event {number}"
        prev = event["hash"]
    return f"Hash chain: intact over {len(events)} events"


def _ledger_artifacts(value):
    if isinstance(value, dict):
        if value.get("path") and value.get("sha256"):
            yield str(value["path"]), str(value["sha256"])
        for item in value.values():
            yield from _ledger_artifacts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _ledger_artifacts(item)


def _judge_evidence(state, events):
    """(files to embed, notes on missing/changed/withheld ones)."""
    root = state["root"]
    files = {os.path.realpath(path): path
             for _role, path, _rel in _judge_out_plan(state)}
    notes = []
    for name, sha in dict.fromkeys(_ledger_artifacts(events)):
        path = name if os.path.isabs(name) \
            else os.path.join(root, name)
        if not os.path.isfile(path):
            notes.append(f"MISSING: {name} is in the ledger, "
                         "not on disk")
            continue
        if _sha256_file(path) != sha:
            notes.append(f"CHANGED: {name} no longer matches the "
                         "hash in the ledger")
        if judge_export.is_exportable(root, path):
            files.setdefault(os.path.realpath(path), path)
        else:
            notes.append(f"NOT SHOWN: {name} is outside the run "
                         "folder or may hold a key")
    return sorted(files.values()), notes


def _gate_results(state):
    ledger = state.get("ledger") or ""
    if not ledger or state.get("mode") == "sketch":
        return ["No gates: sketch mode or no ledger."]
    lines = []
    for gate in [f"G{number}" for number in range(7)] + [None]:
        found = _validator_problems(state, gate)
        lines.append(f"**{gate or 'Full run'}**: "
                     + ("PASS" if not found
                        else f"BLOCKED ({len(found)})"))
        lines += [f"{gate or 'Full'}: {problem}"
                  for problem in found]
    return lines


def _plugin_version():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "..", ".claude-plugin", "plugin.json")
    try:
        with open(path, encoding="utf-8") as handle:
            return str(json.load(handle).get("version"))
    except (OSError, ValueError):
        return "unknown (not a plugin install)"


def _judge_run_info(state):
    return [f"Plugin version: {_plugin_version()}",
            f"Logo tools version: {state.get('version')}",
            f"Mode: {state.get('mode')}",
            f"Stage: {state.get('stage')}",
            f"Started: {state.get('created_at')}",
            f"Exported: {_now()}",
            "Missing capabilities: " + (", ".join(
                state.get("missing_capabilities") or []) or "none"),
            *earlier_run_lines(state)]


def _judge_approvals(state, events):
    lines = [f"{event['kind']}: " + json.dumps(
        {key: value for key, value in event.items()
         if key not in ("kind", "hash")}, ensure_ascii=False,
        sort_keys=True)
        for event in events
        if event.get("kind") in approval_rules.KIND_DECISIONS]
    if state.get("mode") == "sketch":
        lines.append("Sketch brief approval: " + json.dumps(
            state.get("brief_approval") or "", ensure_ascii=False)
            + f" ({_sketch_approval_note(state)})")
    return lines


def _judge_sections(state, problems):
    """What the one judge file holds, in reading order."""
    text = _ledger_text(state)
    events = _loose_events(text)
    paths, notes = _judge_evidence(state, events)
    root = state["root"]
    drawings = [path for path in paths
                if path.lower().endswith(".svg")]
    brief = [path for path in paths
             if os.path.relpath(path, root)
             == os.path.join("out", "brief.md")]
    others = [path for path in paths
              if path not in drawings and path not in brief]

    def show(chosen):
        return [block for path in chosen for block in
                judge_export.file_blocks(root, path)]

    def listed(items):
        return [judge_export.list_block(items)]

    return [
        ("Run", listed(_judge_run_info(state))),
        ("Brief", show(brief)),
        ("Every SVG in full", show(drawings)),
        ("Other run files", show(others)),
        ("Missing or changed", listed(notes + list(problems))),
        ("Validator results", listed(_gate_results(state))),
        ("Approvals", listed(_judge_approvals(state, events))),
        ("History", listed([
            json.dumps(entry, ensure_ascii=False, sort_keys=True)
            for entry in state.get("history") or []])),
        ("Ledger", [judge_export.list_block([_chain_result(events)])]
         + judge_export.ledger_blocks(text))]


def judge_files(manifest_path):
    folder = os.path.dirname(manifest_path)
    with open(manifest_path, encoding="utf-8") as handle:
        files = json.load(handle)["files"]
    return [os.path.join(folder, entry["export_rel"])
            for entry in files if entry["role"] == "judge-export"]


def _register_judge_files(state, paths):
    """The hook lets exactly these bytes through at any stage."""
    path = os.path.join(state["root"], ".branding-run",
                        "judge-exports.json")
    known = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as handle:
            known = json.load(handle)
    known.update({_sha256_file(item): os.path.basename(item)
                  for item in paths})
    save_state(path, known)


def _judge_out_plan(state):
    out = os.path.join(state["root"], "out")
    if not os.path.isdir(out):
        return []
    return [("out", path, os.path.relpath(path, out))
            for path in sorted(glob.glob(
                os.path.join(out, "**", "*"), recursive=True))
            if judge_export.is_exportable(state["root"], path)]


def _judge_extra_plan(state, ledger_path, receipt_path):
    plan = []
    if ledger_path and os.path.isfile(ledger_path):
        plan.append(("ledger", ledger_path, "ledger.jsonl"))
    if receipt_path and os.path.isfile(receipt_path):
        plan.append(("receipt", receipt_path, "receipt.json"))
    naming = state.get("naming") or ""
    if naming:
        path = naming if os.path.isabs(naming) else os.path.join(
            state["root"], naming)
        if os.path.isfile(path):
            plan.append(("naming", path, "naming.json"))
    return plan


def _judge_plan(state, ledger_path, receipt_path):
    """Everything on disk under out/, plus ledger/receipt/state.

    Judge export copies what exists; what is missing or changed
    is listed in the manifest, never refused and never hidden.
    """
    plan = _judge_out_plan(state) + _judge_extra_plan(
        state, ledger_path, receipt_path)
    seen, unique = set(), []
    for role, source, export_rel in plan:
        if export_rel not in seen:
            seen.add(export_rel)
            unique.append((role, source, export_rel))
    return unique


def _judge_problems(state, events, ledger_path):
    problems = ["NOT DELIVERY: judge evidence bundle only; "
                "nothing here is a passed or delivered result"]
    problems += _export_required_problems(state)
    problems += _export_kit_problems(state)
    if state.get("test_mode"):
        problems.append("hook-test run")
    body = {}
    if events is None:
        problems.append("no readable ledger recorded")
        return problems, "", body
    receipt_path, body = _receipt_body(state, events, problems)
    problems += _export_evidence_problems(
        state, events, ledger_path, body)
    problems += _export_candidate_problems(state, events, body)
    problems += _validator_problems(state)
    return problems, receipt_path, body


def _export_judge(state, out_parent):
    """Read-only evidence at any stage/mode; never delivery."""
    found, ledger_problems = _ledger_events(state)
    if ledger_problems:
        ledger_path, events = "", None
    else:
        ledger_path, events = found
    problems, receipt_path, body = _judge_problems(
        state, events, ledger_path)
    problems += ledger_problems
    destination, dest_problems = _export_destination(
        state, out_parent, judge=True)
    if dest_problems:
        return None, dest_problems
    plan = _judge_plan(state, ledger_path, receipt_path)
    manifest = _write_export(state, body, plan, destination,
                             judge=True, problems=problems)
    _register_judge_files(state, judge_files(manifest))
    return manifest, []


def export(state_path, out_parent="", judge=False):
    """Copy run artefacts from disk; refuse blocked evidence.

    judge=True is the read-only evidence bundle: any stage or
    mode, missing/changed artefacts listed, NOT DELIVERY.
    """
    state = load_state(state_path)
    if judge:
        return _export_judge(state, out_parent)
    problems = _export_stage_problems(state)
    problems += _export_required_problems(state)
    problems += _export_kit_problems(state)
    found, ledger_problems = _ledger_events(state)
    if ledger_problems:
        return None, problems + ledger_problems
    ledger_path, events = found
    receipt_path, body = _receipt_body(state, events, problems)
    problems += _export_evidence_problems(
        state, events, ledger_path, body)
    problems += _export_candidate_problems(state, events, body)
    problems += _export_validator_problems(state)
    destination, dest_problems = _export_destination(
        state, out_parent)
    problems += dest_problems
    if problems:
        return None, problems
    plan = _export_plan(state, events, ledger_path, receipt_path)
    missing = [source for _role, source, _rel in plan
               if not os.path.isfile(source)]
    if missing:
        return None, [f"export missing artefact {path}"
                      for path in missing]
    return _write_export(state, body, plan, destination), []


def _sketch_approval_note(state):
    source = state.get("brief_approval_source")
    return {"picker_tap": "the user tapped it",
            "user_prompt_submit": "the user typed it",
            }.get(source, "typed by the model, not witnessed")


def report_text(state):
    lines = [
        f"Run {state.get('run_id')} mode={state.get('mode')} "
        f"stage={state.get('stage')}",
        "Missing capabilities: "
        + (", ".join(state.get("missing_capabilities") or [])
           or "none"),
        "Ledger: " + (state.get("ledger") or "none recorded"),
    ]
    lines += earlier_run_lines(state)
    if not state.get("naming"):
        lines.append("Naming validator: not run (no --naming record; "
                     "the name came from outside this run).")
    if state.get("mode") == "concept":
        lines.append("Concept mode: concepts only, missing "
                     "checks named above, no final kit.")
    if state.get("mode") == "sketch":
        lines.append("Sketch mode: exploration only. No gates ran, "
                     "nothing here is a candidate, no kit.")
        lines.append("Brief approval: "
                     + (state.get("brief_approval") or "none")
                     + f" ({_sketch_approval_note(state)})")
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


def _parser():
    parser = argparse.ArgumentParser(prog="run.py")
    sub = parser.add_subparsers(dest="command", required=True)
    start_parser = sub.add_parser("start")
    start_parser.add_argument("--dir", default=".")
    start_parser.add_argument(
        "--ledger", default="",
        help="existing writable ledger file; omit and start "
             "creates run.jsonl in the run folder")
    start_parser.add_argument(
        "--naming", default="",
        help="naming run record (JSON); its validator must pass "
             "before the logo stages")
    start_parser.add_argument(
        "--mode", choices=["auto", "concept", "full", "sketch"],
        default="auto")
    start_parser.add_argument("--test-hook", action="store_true")
    for name in CAPABILITIES:
        start_parser.add_argument("--" + name,
                                  action="store_true")
    record_parser = sub.add_parser("record")
    record_parser.add_argument(
        "record_kind", choices=list(RECORD_KINDS))
    record_parser.add_argument("--dir", default=".")
    record_parser.add_argument("--decision", default="")
    record_parser.add_argument("--title", default="")
    record_parser.add_argument("--status-line", default="")
    record_parser.add_argument(
        "--presentation",
        choices=["host_picker", "numbered_list", "plain_text"],
        default="host_picker")
    record_parser.add_argument("--fallback-reason", default="")
    record_parser.add_argument("--image-fallback-reason",
                               default="")
    record_parser.add_argument("--option", action="append",
                               default=[])
    record_parser.add_argument("--by", default="")
    record_parser.add_argument("--brief", default="out/brief.md")
    record_parser.add_argument("--approval-text", default="")
    record_parser.add_argument("--candidate", default="")
    record_parser.add_argument("--depth", type=int, default=None)
    record_parser.add_argument("--idea-quality", default="")
    export_parser = sub.add_parser("export")
    export_parser.add_argument("--dir", default=".")
    export_parser.add_argument("--out", default="")
    export_parser.add_argument(
        "--judge", action="store_true",
        help="read-only evidence bundle at any stage/mode; "
             "NOT DELIVERY, problems listed not refused")
    for name in ("card", "submit", "report", "status", "stop"):
        item = sub.add_parser(name)
        item.add_argument("--dir", default=".")
        if name == "submit":
            item.add_argument(
                "--approved", default="",
                help="sketch brief: the user's own words of approval")
        if name == "stop":
            item.add_argument("--reason", default="")
    return parser


def _blocked(problems):
    print("\n".join("BLOCKED: " + p for p in problems))
    return 1


def _record_command(state_path, args):
    event, problems = record(state_path, args.record_kind, {
        "decision": args.decision, "title": args.title,
        "status_line": args.status_line,
        "presentation": args.presentation,
        "fallback_reason": args.fallback_reason,
        "image_fallback_reason": args.image_fallback_reason,
        "option": args.option, "by": args.by,
        "brief": args.brief,
        "approval_text": args.approval_text,
        "candidate": args.candidate, "depth": args.depth,
        "idea_quality": args.idea_quality})
    if problems:
        return _blocked(problems)
    print(f"Recorded {event['kind']} seq {event['seq']}")
    if event["kind"] == "decision_picker":
        print("Now ask exactly this question with exactly these "
              "labels, or the tap will not count:")
        print("Question: " + event["title"])
        print("\n".join("Option: " + option["label"]
                        for option in event["options"]))
    if (event.get("approval") or {}).get("source") == \
            "typed_unwitnessed":
        print("Approval typed, not witnessed: provisional, "
              "kit blocked (host without prompt witness).")
    return 0


def _submit_command(state_path, args):
    state, problems = submit(state_path, args.approved)
    if problems:
        return _blocked(problems)
    print(card_text(state))
    return 0


def _export_command(state_path, args):
    manifest, problems = export(state_path, args.out,
                                judge=args.judge)
    if problems:
        return _blocked(problems)
    if args.judge:
        print("NOT DELIVERY: judge evidence bundle, read-only; "
              "missing/changed artefacts are listed in the "
              "manifest problems.")
        for path in judge_files(manifest):
            print("Send this file to the user: " + path)
    print(f"Exported: {manifest}")
    print("Manifest sha256: " + _sha256_file(manifest))
    return 0


def main(argv):
    args = _parser().parse_args(argv)
    if args.command == "stop":
        stop(args.dir, args.reason)
        print("Run stopped. Nothing from it is a passed result.")
        return 0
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
        print("".join(line + "\n"
                      for line in earlier_run_lines(state)), end="")
        print(card_text(state))
        if args.test_hook:
            print(hook_test_text(state))
        return 0
    state_path = find_state(args.dir)
    if state_path is None:
        print("BLOCKED: no .branding-run/state.json found in "
              "this folder or any parent; run `run.py start`")
        return 1
    if args.command == "export":
        return _export_command(state_path, args)
    if args.command == "record":
        return _record_command(state_path, args)
    if args.command == "submit":
        return _submit_command(state_path, args)
    state = load_state(state_path)
    print(report_text(state) if args.command in
          ("report", "status") else card_text(state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
