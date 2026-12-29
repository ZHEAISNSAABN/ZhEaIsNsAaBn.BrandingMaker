"""Questions to the user, and which reply counts.

The question and its options are written here, by code. A tap counts
when the hook saw it on exactly this question, after it was asked, and
the files the user was shown have not changed since.
"""
from __future__ import annotations

import pathlib
from collections.abc import Sequence
from typing import Any

from .record import Record, digest, now

NO = ("Change it", "None, try again")


def plain(label: Any) -> str:
    text = " ".join(str(label).split())
    return text[:-len("(Recommended)")].strip() if text.endswith("(Recommended)") else text


def ask(record: Record, question: str, options: Sequence[str], shown: Sequence[pathlib.Path],
        several: bool = False) -> dict[str, Any]:
    """Save the question; returns it ready for the host's picker."""
    if not 2 <= len(options) <= 4:
        raise ValueError("a question needs 2 to 4 options")
    record.data["pending"] = {
        "stage": record.stage, "question": question, "options": list(options), "asked": now(),
        "several": several, "taps_before": len(record.taps()),
        "shown": {path.relative_to(record.root).as_posix(): digest(path) for path in shown}}
    record.note("ask", question)
    return {"question": question, "header": record.stage[:12], "multiSelect": several,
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
    pieces = [plain(piece).casefold() for piece in said.split(",")] if pending["several"] \
        else [plain(said).casefold()]
    labels = {plain(option).casefold(): plain(option) for option in pending["options"]}
    return [labels[piece] for piece in pieces] if all(p in labels for p in pieces) else []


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
    record.data["pending"] = None
    record.note("answer", ", ".join(chosen))
    return chosen, []
