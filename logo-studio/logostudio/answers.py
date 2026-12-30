"""Questions to the user, and which reply counts.

The question and its options are written here, by code. A tap counts
when the hook saw it on exactly this question, after it was asked, and
the files the user was shown have not changed since.
"""
from __future__ import annotations

import pathlib
import shutil
from collections.abc import Sequence
from typing import Any

from .record import Record, digest, now

NO = ("Change it", "None, try again")


def plain(label: Any) -> str:
    text = " ".join(str(label).split())
    return text[:-len("(Recommended)")].strip() if text.endswith("(Recommended)") else text


def _flat(record: Record, path: pathlib.Path) -> str:
    """rooms/A/mark.py -> rooms-A-mark.py, so files with one name do not hide each other."""
    return path.relative_to(record.work).as_posix().replace("/", "-")


def _keep(record: Record, options: Sequence[str], files: Sequence[pathlib.Path]) -> None:
    """A copy of what the user is about to see, so a refused set is never lost."""
    rounds = record.data.setdefault("shown", [])
    same = [entry for entry in rounds if entry["stage"] == record.stage]
    seals = {_flat(record, path): digest(path) for path in files}
    choices = [plain(option) for option in options if option not in NO]
    if same and not same[-1]["answer"] and same[-1]["files"] == seals:
        same[-1]["options"] = choices
        return
    folder = record.work / "shown" / f"{record.stage}-{len(same) + 1}"
    folder.mkdir(parents=True, exist_ok=True)
    for path in files:
        shutil.copyfile(path, folder / _flat(record, path))
    rounds.append({"at": now(), "stage": record.stage, "number": len(same) + 1, "options": choices,
                   "files": seals, "answer": ""})


def ask(record: Record, question: str, options: Sequence[str], shown: Sequence[pathlib.Path],
        made_by: Sequence[pathlib.Path] = ()) -> dict[str, Any]:
    """Save the question; returns it ready for the host's picker."""
    if not 2 <= len(options) <= 4:
        raise ValueError("a question needs 2 to 4 options")
    _keep(record, options, [*shown, *made_by])
    record.data["pending"] = {
        "stage": record.stage, "question": question, "options": list(options), "asked": now(),
        "taps_before": len(record.taps()),
        "shown": {path.relative_to(record.root).as_posix(): digest(path) for path in shown}}
    record.note("ask", question)
    return {"question": question, "header": record.stage[:12], "multiSelect": False,
            "options": [{"label": label} for label in options]}


def _changed(record: Record, pending: dict[str, Any]) -> list[str]:
    return [name for name, seen in pending["shown"].items() if digest(record.root / name) != seen]


def _witnessed(record: Record, pending: dict[str, Any]) -> list[str]:
    for tap in reversed(record.taps()[pending["taps_before"]:]):
        same = plain(tap.get("question")) == plain(pending["question"]) and sorted(
            map(plain, tap.get("options") or [])) == sorted(map(plain, pending["options"]))
        if same:
            return [plain(label) for label in tap.get("chosen") or []]
    return []


def _typed(pending: dict[str, Any], said: str) -> list[str]:
    """A typed reply must name an option; anything else is a comment."""
    labels = {plain(option).casefold(): plain(option) for option in pending["options"]}
    label = labels.get(plain(said).casefold())
    return [label] if label else []


def _close_round(record: Record, chosen: list[str]) -> None:
    """Write the answer beside the set the user saw."""
    for entry in [e for e in record.data.get("shown", []) if e["stage"] == record.stage][-1:]:
        entry["answer"] = ", ".join(chosen)


def answer(record: Record, said: str = "") -> tuple[list[str], list[str]]:
    """(chosen labels, problems) for the current stage's question."""
    pending = record.data.get("pending")
    if not pending or pending["stage"] != record.stage:
        return [], ["ask the user first: run `ask`"]
    changed = _changed(record, pending)
    if changed:
        return [], [f"{', '.join(changed)} changed after the user saw it; run `ask` again"]
    chosen = _witnessed(record, pending)
    source = "tap seen by the hook"
    if not chosen and said:
        if record.hook_seen():
            return [], ["this host has the hook, so only the user's own tap counts; use the picker"]
        chosen = _typed(pending, said)
        source = "reported by the assistant; no hook on this host"
        if not chosen:
            return [], [f"the reply must be one of: {'; '.join(pending['options'])}"]
    if not chosen:
        return [], ["no answer from the user yet"]
    record.data["answers"].append({"at": now(), "stage": record.stage, "source": source,
                                   "question": pending["question"], "chosen": chosen})
    _close_round(record, chosen)
    record.data["pending"] = None
    record.note("answer", ", ".join(chosen))
    return chosen, []
