"""Logo Studio hook. Two small jobs, standard library only.

1. Witness the user's taps: the exact question, options and answer.
2. Protect the record: tools may not write into `.logo-studio/`; only
   studio.py does. Finished kits are sent only after delivery.

It never approves anything. The runner decides what a tap means.
Limit: it reads the tool call, so a script that hides the folder name
is not caught.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import sys
from typing import Any

FOLDER = ".logo-studio"
PICKERS = ("askuserquestion", "ask_user", "decision_picker")
WRITERS = ("write", "edit", "multiedit", "notebookedit")
SENDERS = ("senduserfile", "send_user_file", "present_files")
SHELLS = ("bash", "powershell")
READ_ONLY = re.compile(r"^\s*(cat|head|tail|less|ls|grep|wc|jq|type|get-content|dir)\b[^>;|&]*$",
                       re.IGNORECASE)


def tool_name(payload: dict[str, Any]) -> str:
    return str(payload.get("tool_name") or "").lower().split("__")[-1]


def _texts(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [text for item in value for text in _texts(item)]
    if isinstance(value, dict):
        return [text for key in ("answers", "answer", "selected", "choice", "label")
                if key in value for text in _texts(value[key])]
    return []


def _labels(question: dict[str, Any]) -> list[str]:
    return [str(o.get("label") if isinstance(o, dict) else o) for o in question.get("options") or []]


def _answers(payload: dict[str, Any], question: dict[str, Any], alone: bool) -> list[str]:
    reply = payload.get("tool_response")
    if isinstance(reply, str):
        try:
            reply = json.loads(reply)
        except ValueError:
            reply = {"answer": reply}
    given = reply.get("answers") if isinstance(reply, dict) else None
    if isinstance(given, dict):
        text = str(question.get("question") or "")
        if text in given:
            return _texts(given[text])
        return [t for value in given.values() for t in _texts(value)] if alone else []
    return _texts(reply) if alone else []


def chosen(found: list[str], offered: list[str]) -> list[str]:
    """Offered labels only; free text is a comment, not a tap."""
    if found and all(answer in offered for answer in found):
        return found
    if len(found) != 1:
        return []
    left, picked = found[0], []
    for label in sorted(offered, key=len, reverse=True):  # "03 sail, 07 fold" -> two labels
        if label in left:
            picked.append(label)
            left = left.replace(label, "", 1)
    return [label for label in offered if label in picked] if not left.strip(" ,;") else []


def witness(payload: dict[str, Any], root: pathlib.Path) -> None:
    questions = [q for q in (payload.get("tool_input") or {}).get("questions") or []
                 if isinstance(q, dict)]
    at = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with (root / FOLDER / "taps.jsonl").open("a", encoding="utf-8") as handle:
        for question in questions:
            offered = _labels(question)
            labels = chosen(_answers(payload, question, len(questions) == 1), offered)
            handle.write(json.dumps({"at": at, "question": question.get("question"),
                                     "options": offered, "chosen": labels},
                                    ensure_ascii=False) + "\n")


def _paths(tool_input: dict[str, Any]) -> list[str]:
    named = [tool_input.get(k) for k in ("file_path", "path", "notebook_path")]
    files = tool_input.get("files") or tool_input.get("filepaths") or []
    return [str(p).replace("\\", "/") for p in [*named, *(files if isinstance(files, list) else [])]
            if p]


def _writes_record(tool: str, given: dict[str, Any], paths: list[str]) -> bool:
    if tool in WRITERS:
        return any(FOLDER in path for path in paths)
    command = str(given.get("command") or "") if tool in SHELLS else ""
    return FOLDER in command and not READ_ONLY.match(command)


def _sends_kit(tool: str, paths: list[str]) -> bool:
    return tool in SENDERS and any("/kit/" in p or p.endswith("-logo-kit.zip") for p in paths)


def refusal(payload: dict[str, Any], root: pathlib.Path) -> str:
    tool, given = tool_name(payload), payload.get("tool_input") or {}
    paths = _paths(given)
    if _writes_record(tool, given, paths):
        return "the job record is written by studio.py only; reading it is fine"
    if _sends_kit(tool, paths):
        record = json.loads((root / FOLDER / "record.json").read_text(encoding="utf-8"))
        if record.get("stage") != "done":
            return "the kit is sent after the deliver stage has passed"
    return ""


def main(arguments: list[str]) -> int:
    root = pathlib.Path(arguments[1])
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        (root / FOLDER / "hook-seen").touch()
        if payload.get("hook_event_name") == "PostToolUse":
            if any(name in tool_name(payload) for name in PICKERS):
                witness(payload, root)
            return 0
        reason = refusal(payload, root)
        if reason:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse", "permissionDecision": "deny",
                "permissionDecisionReason": f"Logo Studio: {reason}"}}))
    except (OSError, ValueError) as error:
        print(f"Logo Studio hook: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
