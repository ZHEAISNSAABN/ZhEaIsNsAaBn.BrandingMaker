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

v0.26: loading the skill arms the hook. Before this the hook
slept until the model chose to run run.py, so skipping run.py
skipped every gate. Arming is per session (Skill tool call or a
typed slash command). While armed without a run, pickers,
delivery and logo drawing are denied until `run.py start`.
Drawing also waits for the signed brief inside a run. Sketch
mode is the short honest route; `run.py stop` asks the user.

v0.30: approvals witnessed, kit folder reserved, stop variables.
UserPromptSubmit records a hash-only witness of the user's real
prompt in .branding-run/user-prompts.jsonl (never raw text);
record/validator match typed approval against it. Kit files
live only in out/kit at full deliver with validator + receipt
passing; write/shell kit paths elsewhere deny. run.py stop via
a variable executable or variable subcommand still asks.
Approvals are witnessed, not typed: record writes picker and
acceptance events, a typed approval matches a hook-witnessed
user prompt or the run stays provisional, and kit files live
only in out/kit at full deliver.

v0.32: picker taps witnessed. PostToolUse on AskUserQuestion
records a hash-only witness of the tapped option label, so a
taps-only run can approve without a typed prompt. Approvals
are witnessed, not typed: a picker tap or a clear-yes prompt
witnesses approval once, a rejection never counts, and
export --judge is read-only evidence, never delivery.

v0.33: a tap is witnessed with the question it answered, so a tap
on another question never approves this one. The Markdown file from
`run.py export --judge` may be sent at any stage while its bytes
match what run.py wrote; an edited one is denied.

v0.34: rooms and judges run by sub-agents cannot read each other's
files, a command that runs a drawing script counts as drawing, and
sending a stopped run's files asks the user first.
"""
import datetime
import hashlib
import hmac
import importlib.util
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_sibling(name, *folder):
    """A bundled module, by path: never another package with the
    same name, and it works under python -I."""
    spec = importlib.util.spec_from_file_location(
        "branding_maker_" + name,
        os.path.join(HERE, *folder, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


approval_rules = _load_sibling("approval", "..", "tools")
room_seal = _load_sibling("room_seal")

VALIDATOR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "tools",
    "gate_validator.py")
PICKER_MARKERS = ("askuserquestion", "ask_user", "picker",
                  "question", "choose")
SHELL_TOOLS = ("bash", "powershell")
ARMED_DIR = "branding-maker-armed"
STATE_DIRS = (".branding-run", ".logo-run", ARMED_DIR)
SKILL_NAME = "branding-maker"
FINISHED = ("done", "stopped")
RUN_TOOL = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "tools",
    "run.py"))
IMAGE_SUFFIXES = (".svg", ".png", ".jpg", ".jpeg", ".webp", ".ico",
                  ".eps", ".ai")
IMAGE_TOOLS = ("generate_image", "image_gen", "imagegen",
               "text_to_image", "create_image")
SHELL_DRAWING = re.compile(
    r"(?:>|\s-o|--output[= ])\s*[\"']?[^\s\"']+"
    r"\.(?:svg|png|jpe?g|webp|ico|eps|ai)\b", re.IGNORECASE)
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


def _witness_path(ledger):
    return os.path.join(os.path.dirname(os.path.abspath(ledger)),
                        ".branding-run", "user-prompts.jsonl")


def _validator_problems(ledger, gate, receipt):
    witness = ["--user-prompts", _witness_path(ledger)]
    commands = [witness + (["--through", gate] if gate else [])
                + [ledger]]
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
    if name == "artifact":
        return "delivery"
    if any(marker in name for marker in PICKER_MARKERS):
        return "picker"
    if any(marker in name for marker in DELIVERY_MARKERS):
        return "delivery"
    if any(marker in name for marker in WRITE_MARKERS):
        return "write"
    return None


def _deny(reason):
    return {"decision": "deny", "reason": reason}


def _ask(reason):
    """The host shows the user a permission prompt."""
    return {"decision": "ask", "reason": reason}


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


def _kit_segment(segment):
    return segment == "kit" or segment.endswith("-kit") \
        or segment.startswith("kit-")


def _looks_like_kit(path):
    parts = [part for part in
             path.replace("\\", "/").lower().split("/") if part]
    if any(_kit_segment(part) for part in parts):
        return True
    name = parts[-1] if parts else ""
    return name.endswith((".zip", ".tar", ".gz", ".7z")) \
        or "kit" in re.split(r"[^a-z0-9]+", name)


def _marker_ledger(marker):
    ledger = str(marker.get("ledger") or "")
    root = str(marker.get("root") or "")
    if not ledger and root:
        ledger = os.path.join(root, "run.jsonl")
    if ledger and not os.path.isabs(ledger) and root:
        ledger = os.path.join(root, ledger)
    return ledger


def _kit_allowed(marker):
    """Kit files only at full deliver, validator + receipt pass."""
    if not marker or marker.get("mode") != "full" \
            or marker.get("stage") not in ("deliver", "done"):
        return False
    ledger = _marker_ledger(marker)
    if not ledger or not os.path.isfile(ledger):
        return False
    return not _validator_problems(ledger, None, True)


KIT_DENY = ("kit files live only in out/kit at full deliver "
            "with validator and receipt passing; concept and "
            "sketch never package a kit")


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


def _is_drawing(payload):
    """A tool call that makes a logo: SVG text or an image file.

    Also a command that runs a drawing script. A script that hides
    what it does is missed here; run.py then finds the image files
    when the brief is signed.
    """
    tool_input = payload.get("tool_input") or {}
    name = str(payload.get("tool_name") or "").lower()
    if any(word in name for word in IMAGE_TOOLS) \
            or "<svg" in json.dumps(tool_input).lower():
        return True
    if name in SHELL_TOOLS and _runs_drawing_script(payload):
        return True
    return isinstance(tool_input, dict) \
        and _names_image_file(name, tool_input)


_SCRIPT_NAME = re.compile(
    r"[^\s\"';|&<>()]+\.(?:py|js|mjs|ts|sh|rb)\b", re.IGNORECASE)
_DRAWING_CODE = ("<svg", "svgwrite", "drawsvg", "cairosvg",
                 "imagedraw", "image.new(", "savefig(")
SCRIPT_READ_LIMIT = 1_000_000


def _runs_drawing_script(payload):
    """The command runs a script whose own text draws an image.

    The plugin's own tools are not the user's logo script.
    """
    command = str((payload.get("tool_input") or {}).get("command")
                  or "")
    cwd = str(payload.get("cwd") or os.getcwd())
    bundled = os.path.realpath(os.path.join(HERE, "..", ".."))
    for name in _SCRIPT_NAME.findall(command):
        path = os.path.realpath(os.path.join(cwd, name))
        if path.startswith(bundled + os.sep) \
                or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8",
                  errors="replace") as handle:
            text = handle.read(SCRIPT_READ_LIMIT).lower()
        if any(sign in text for sign in _DRAWING_CODE):
            return True
    return False


def _names_image_file(name, tool_input):
    if name in SHELL_TOOLS:
        return bool(SHELL_DRAWING.search(
            str(tool_input.get("command") or "")))
    target = str(tool_input.get("file_path")
                 or tool_input.get("path") or "").lower()
    return _tool_kind(name) == "write" \
        and target.endswith(IMAGE_SUFFIXES)


def _brief_signed(marker):
    """Sketch: run.py left the brief stage. Otherwise: the ledger
    holds a brief_signoff event naming who signed."""
    if marker.get("mode") == "sketch":
        return marker.get("stage") != "brief"
    try:
        with open(str(marker.get("ledger") or ""),
                  encoding="utf-8") as handle:
            events = [json.loads(line) for line in handle
                      if line.strip()]
    except (OSError, ValueError):
        return False
    return any(isinstance(event, dict)
               and event.get("kind") == "brief_signoff"
               and str(event.get("signed_by") or "").strip()
               for event in events)


def _drawing_refusal(payload, marker):
    if marker.get("test_mode") \
            or not (marker.get("mode") == "sketch"
                    or marker.get("stage") in STATE_STAGES):
        return ""
    if not _is_drawing(payload) or _brief_signed(marker):
        return ""
    return ("no logo drawing before the brief is signed off: show "
            "the brief, get the Approver's yes, record it, then draw")


def _sketch_decide(payload, marker, kind):
    """Sketch mode: free questions, delivery only at the end, and
    only of the labelled sketches."""
    if kind != "delivery":
        return _allow("sketch mode")
    if marker.get("stage") != "done":
        return _deny("sketches are not submitted yet: finish the "
                     "stage and `run.py submit` first")
    name = str(payload.get("tool_name") or "").lower()
    paths = _delivered_paths(payload)
    if any(word in name for word in ("package", "kit")) \
            or any(_looks_like_kit(path) for path in paths):
        return _deny("sketch mode never packages a kit")
    if any("sketch" not in path.lower() for path in paths):
        return _deny("sketch mode delivers only out/sketches.html "
                     "and files under out/sketches/")
    return _allow("labelled sketches")


def _armed_path(payload):
    session = re.sub(r"[^A-Za-z0-9_-]", "",
                     str(payload.get("session_id") or ""))
    if not session:
        return ""
    return os.path.join(tempfile.gettempdir(), ARMED_DIR, session)


def _loads_skill(payload):
    """The model called the Skill tool, or the user typed the
    slash command (that path never reaches PreToolUse)."""
    if payload.get("hook_event_name") == "UserPromptExpansion":
        name = payload.get("command_name")
    elif payload.get("tool_name") == "Skill":
        name = (payload.get("tool_input") or {}).get("skill")
    else:
        return False
    return str(name or "").split(":")[-1] == SKILL_NAME


def _arm(payload):
    path = _armed_path(payload)
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(str(time.time()))


def _armed_at(payload):
    """When this session loaded the skill; 0.0 = it did not."""
    path = _armed_path(payload)
    if not path or not os.path.isfile(path):
        return 0.0
    try:
        with open(path, encoding="utf-8") as handle:
            return float(handle.read())
    except (OSError, ValueError):
        return time.time()


def _needs_start(payload, marker):
    """Skill loaded, and no run started since."""
    armed = _armed_at(payload)
    if not armed:
        return False
    return not marker or (
        marker.get("stage") in FINISHED
        and float(marker.get("finished_at") or 0) < armed)


def _armed_decide(payload):
    kind = _tool_kind(payload.get("tool_name"))
    if kind not in ("picker", "delivery") \
            and not _is_drawing(payload):
        return _shell_decide(payload) if kind == "shell" \
            else _allow("not a gated call")
    return _deny(
        "Branding Maker is loaded but no run is started. First run "
        f"`{os.path.basename(sys.executable)} \"{RUN_TOOL}\" start` "
        "in the session folder: `--mode sketch` for quick first "
        "ideas, or the capability flags for the real pipeline. Not "
        "sure which? Ask the user in plain text. If the user no "
        "longer wants branding work, `run.py stop` asks them")


_VARIABLE = re.compile(
    r"^(\$\{[^}]+\}|\$env:[a-z_][\w]*|\$[a-z_][\w]*"
    r"|%[a-z_][\w]*%)$")


def _stop_command(command):
    """run.py stop, including variable executable/subcommand."""
    text = command.replace("\\", "").replace('"', " ") \
        .replace("'", " ").casefold()
    for segment in re.split(r";|&&|\|\||\||\n", text):
        tokens = segment.split()
        for index, token in enumerate(tokens):
            following = tokens[index + 1] if index + 1 < len(tokens) \
                else ""
            if token.endswith("run.py") and (
                    following == "stop"
                    or _VARIABLE.match(following)):
                return True
            if _VARIABLE.match(token) and following == "stop":
                return True
    return False


def _write_decide(payload, marker=None):
    tool_input = payload.get("tool_input") or {}
    target = str(tool_input.get("file_path")
                 or tool_input.get("notebook_path")
                 or tool_input.get("path") or "")
    if any(name in target for name in STATE_DIRS):
        return _deny("run state is owned by run.py: direct "
                     "writes to .branding-run/.logo-run denied")
    if _looks_like_kit(target) and not _kit_allowed(marker):
        return _deny(KIT_DENY)
    return _allow("write outside run state")


_SHELL_KIT = re.compile(
    r"(?:^|[\s\"\'=])(?:[^\s\"\']*/)?"
    r"(?:kit|[\w.-]*-kit|kit-[\w.-]*)(?:/|\b|\.)")
_SHELL_MUTATING = re.compile(
    r"\b(mkdir|cp|mv|zip|tar|7z|tee|touch|install|rsync)\b"
    r"|>|generate_kit|kit\.py")


def _shell_decide(payload, marker=None):
    tool_input = payload.get("tool_input") or {}
    command = str(tool_input.get("command") or "")
    if _stop_command(command):
        return _ask("Stop the Branding Maker run? Its gates no "
                    "longer apply after this.")
    if any(name in command for name in STATE_DIRS):
        return _deny("run state is owned by run.py: use `run.py "
                     "status`, `card` or `submit` instead of a "
                     "shell command on .branding-run/.logo-run")
    if _SHELL_KIT.search(command.casefold()) \
            and _SHELL_MUTATING.search(command.casefold()) \
            and not _kit_allowed(marker):
        return _deny(KIT_DENY)
    return _allow("shell command outside run state")


def decide(payload, marker):
    """Pure decision: payload + marker/state -> allow/deny.

    "allow" means no objection; main() stays silent for it.
    """
    kind = _tool_kind(payload.get("tool_name"))
    if not marker or marker.get("stage") == "stopped":
        return _allow("outside an active logo run")
    refusal = _drawing_refusal(payload, marker)
    if refusal:
        return _deny(refusal)
    if kind is None:
        return _allow("not a gated call")
    return _gated_decide(payload, marker, kind)


def _gated_decide(payload, marker, kind):
    if kind == "write":
        return _write_decide(payload, marker)
    if kind == "shell":
        return _shell_decide(payload, marker)
    if marker.get("test_mode") == "always_deny":
        return _deny("enforcement hook test mode: always_deny "
                     "(proving the host blocks picker/delivery)")
    if marker.get("mode") == "sketch":
        return _sketch_decide(payload, marker, kind)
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


def _prompt_digest(secret, prompt):
    normalized = unicodedata.normalize(
        "NFC", str(prompt or "").replace("\r\n", "\n")).strip()
    return hmac.new(secret.encode(), normalized.encode(),
                    hashlib.sha256).hexdigest()


def _prompt_secret(run_dir):
    secret_path = os.path.join(run_dir, "prompt-secret")
    if os.path.isfile(secret_path):
        with open(secret_path, encoding="utf-8") as handle:
            return handle.read().strip()
    secret = secrets.token_hex(32)
    with open(secret_path, "w", encoding="utf-8") as handle:
        handle.write(secret + "\n")
    return secret


def _append_witness(run_dir, entry):
    witness_path = os.path.join(run_dir, "user-prompts.jsonl")
    needs_newline = os.path.isfile(witness_path) \
        and os.path.getsize(witness_path) > 0
    if needs_newline:
        with open(witness_path, "rb") as handle:
            handle.seek(-1, os.SEEK_END)
            needs_newline = handle.read() != b"\n"
    with open(witness_path, "a", encoding="utf-8") as handle:
        if needs_newline:
            handle.write("\n")
        handle.write(json.dumps(entry, sort_keys=True) + "\n")


def _witness_context(payload):
    """(marker, run_dir) for an active run, else (None, "")."""
    cwd = str(payload.get("cwd") or os.getcwd())
    marker_path = find_marker(cwd)
    if marker_path is None:
        return None, ""
    marker = _load_marker(payload)
    if not marker or marker.get("stage") in FINISHED:
        return None, ""
    run_dir = os.path.join(
        os.path.dirname(os.path.dirname(
            os.path.abspath(marker_path))), ".branding-run")
    os.makedirs(run_dir, exist_ok=True)
    return marker, run_dir


def _witness_entry(payload, marker, run_dir, source, text):
    return {
        "ts": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        "run_id": marker.get("run_id", ""),
        "session_id_sha256": hashlib.sha256(
            str(payload.get("session_id") or "").encode()
        ).hexdigest(),
        "source": source,
        "prompt_sha256": _prompt_digest(
            _prompt_secret(run_dir), text),
        "stage": marker.get("stage", ""),
    }


def _record_user_prompt(payload):
    """Hash-only witness of a real user prompt; never raw text."""
    marker, run_dir = _witness_context(payload)
    if marker is None:
        return _allow("no active run; prompt not witnessed")
    _append_witness(run_dir, _witness_entry(
        payload, marker, run_dir, "user_prompt_submit",
        payload.get("prompt")))
    return _allow("prompt witnessed (hash only)")


def _picker_questions(payload):
    tool_input = payload.get("tool_input") or {}
    questions = tool_input.get("questions") \
        if isinstance(tool_input, dict) else None
    return [q for q in questions if isinstance(q, dict)] \
        if isinstance(questions, list) else []


def _offered_labels(question):
    return [str(option["label"]) if isinstance(option, dict)
            else str(option)
            for option in question.get("options") or []
            if isinstance(option, str) or (
                isinstance(option, dict) and option.get("label"))]


def _answer_texts(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [text for item in value
                for text in _answer_texts(item)]
    if isinstance(value, dict):
        texts = []
        for key in ("answers", "answer", "selected", "choice",
                    "label"):
            if key in value:
                texts += _answer_texts(value[key])
        return texts
    return []


def _question_answers(payload, question, alone):
    """Answer texts for one question of the picker response."""
    response = payload.get("tool_response")
    if isinstance(response, str):
        try:
            response = json.loads(response)
        except ValueError:
            response = {"answer": response}
    answers = response.get("answers") \
        if isinstance(response, dict) else None
    if isinstance(answers, dict):
        text = str(question.get("question") or "")
        if text in answers:
            return _answer_texts(answers[text])
        return [found for value in answers.values()
                for found in _answer_texts(value)] if alone else []
    return _answer_texts(response) if alone else []


def _tapped_label(payload, question, alone):
    """The one offered label the user tapped, or "".

    Free text, or several answers at once, is not a tap.
    """
    offered = {approval_rules.plain_label(label)
               for label in _offered_labels(question)}
    answers = [approval_rules.plain_label(answer) for answer in
               _question_answers(payload, question, alone)]
    return answers[0] if len(answers) == 1 \
        and answers[0] in offered else ""


def _record_picker_tap(payload):
    """Witness each tap together with the question it answered."""
    marker, run_dir = _witness_context(payload)
    if marker is None:
        return _allow("no active run; tap not witnessed")
    questions = _picker_questions(payload)
    tapped = False
    for question in questions:
        label = _tapped_label(payload, question,
                              len(questions) == 1)
        if not label:
            continue
        tapped = True
        entry = _witness_entry(payload, marker, run_dir,
                               "picker_tap", label)
        entry["tool"] = str(payload.get("tool_name") or "")
        entry["picker_sha256"] = approval_rules.picker_sha256(
            question.get("question"), _offered_labels(question))
        _append_witness(run_dir, entry)
    return _allow("picker tap witnessed (hash only)"
                  if tapped else "no offered label tapped")


FILE_SENDERS = ("senduserfile", "send_user_file", "sendfile",
                "send_file", "present_files")


def _is_judge_export(payload, marker):
    """Files `run.py export --judge` wrote, byte for byte."""
    name = str(payload.get("tool_name") or "").lower()
    paths = _delivered_paths(payload)
    if not marker or marker.get("test_mode") or not paths \
            or not any(word in name for word in FILE_SENDERS):
        return False
    cwd = str(payload.get("cwd") or os.getcwd())
    try:
        with open(os.path.join(_run_root(payload), ".branding-run",
                               "judge-exports.json"),
                  encoding="utf-8") as handle:
            known = json.load(handle)
        return all(_file_sha256(os.path.join(cwd, path)) in known
                   for path in paths)
    except (OSError, ValueError):
        return False


def _run_root(payload):
    marker_path = find_marker(
        str(payload.get("cwd") or os.getcwd()))
    return os.path.dirname(os.path.dirname(marker_path))


def _note_hook_runs(payload, marker):
    """Proof for run.py that this host really runs the hook."""
    if payload.get("hook_event_name") != "PreToolUse" \
            or marker.get("stage") in FINISHED:
        return
    run_dir = os.path.join(_run_root(payload), ".branding-run")
    path = os.path.join(run_dir, "hook-seen")
    if os.path.isdir(run_dir) and not os.path.isfile(path):
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("PreToolUse\n")


def _stopped_delivery(payload, marker):
    """Files of a stopped run go out only when the user says so."""
    if marker.get("stage") != "stopped" \
            or _tool_kind(payload.get("tool_name")) != "delivery":
        return ""
    cwd = str(payload.get("cwd") or os.getcwd())
    out = os.path.realpath(os.path.join(_run_root(payload), "out"))
    if not any(os.path.realpath(os.path.join(cwd, path)).startswith(
            out + os.sep) for path in _delivered_paths(payload)):
        return ""
    history = marker.get("history") or [{}]
    return ("This Branding Maker run was stopped at stage "
            f"{history[-1].get('stage', 'unknown')}. This file did "
            "not pass its checks. Send it anyway?")


def _run_decide(payload, marker):
    """Checks that need the run folder, then the stage rules."""
    if not marker:
        return decide(payload, marker)
    _note_hook_runs(payload, marker)
    question = _stopped_delivery(payload, marker)
    if question:
        return _ask(question)
    refusal = room_seal.refusal(payload, marker, _run_root(payload))
    return _deny(refusal) if refusal else decide(payload, marker)


def _file_sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _guarded_decide(payload):
    """A hook that crashes must not open the gate during a run."""
    marker = None
    try:
        if payload.get("hook_event_name") == "UserPromptSubmit":
            # Fail open for the prompt itself; a missing witness
            # fails closed later at record/validator.
            try:
                return _record_user_prompt(payload)
            except Exception:  # noqa: BLE001 - never block user
                return _allow("prompt witness failed")
        if payload.get("hook_event_name") == "PostToolUse":
            # The tap already happened; witness it, never block.
            try:
                return _record_picker_tap(payload)
            except Exception:  # noqa: BLE001 - never block user
                return _allow("picker tap witness failed")
        if _loads_skill(payload):
            _arm(payload)
            return _allow("armed for this session")
        marker = _load_marker(payload)
        if _is_judge_export(payload, marker):
            return _allow("judge export, unchanged")
        if _needs_start(payload, marker):
            return _armed_decide(payload)
        return _run_decide(payload, marker)
    except Exception as error:  # noqa: BLE001 - fail closed in a run
        reason = f"enforcement hook failed: {error!r}"
        return _deny(reason + " (blocked)") if marker \
            else _allow(reason)


def main():
    result = _guarded_decide(_read_payload())
    if result["decision"] in ("deny", "ask"):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": result["decision"],
            "permissionDecisionReason": result["reason"]}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
