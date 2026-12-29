"""The job's own record. Only this code writes it.

Kept in `.logo-studio/` next to the work, so it survives a new chat:
  record.json   stage, looks, answers, history
  taps.jsonl    answers the hook saw the user give
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
from typing import Any

FOLDER = ".logo-studio"


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


class Record:
    def __init__(self, root: pathlib.Path, data: dict[str, Any]) -> None:
        self.root = root
        self.data = data

    @classmethod
    def create(cls, root: pathlib.Path, name: str, first_stage: str) -> Record:
        record = cls(root, {"version": 1, "name": name, "created": now(), "stage": first_stage,
                            "looks": {}, "answers": [], "picked": "", "shortlist": [],
                            "pending": None, "history": [], "depth": 4, "research": None})
        (root / FOLDER).mkdir(parents=True, exist_ok=True)
        (root / FOLDER / "taps.jsonl").touch()
        record.note("start", name)
        return record

    @classmethod
    def load(cls, root: pathlib.Path) -> Record | None:
        path = root / FOLDER / "record.json"
        if not path.is_file():
            return None
        return cls(root, json.loads(path.read_text(encoding="utf-8")))

    @property
    def stage(self) -> str:
        return str(self.data["stage"])

    @property
    def work(self) -> pathlib.Path:
        return self.root / "logo"

    def save(self) -> None:
        path = self.root / FOLDER / "record.json"
        path.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), encoding="utf-8")

    def note(self, event: str, detail: str = "") -> None:
        self.data["history"].append({"at": now(), "stage": self.stage, "event": event,
                                     "detail": detail})
        self.save()

    def taps(self) -> list[dict[str, Any]]:
        path = self.root / FOLDER / "taps.jsonl"
        if not path.is_file():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    def hook_seen(self) -> bool:
        """The host runs our hook, so real taps can be witnessed."""
        return (self.root / FOLDER / "hook-seen").is_file()

    def looks(self, name: str) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = self.data["looks"].get(name, [])
        return found

    def add_look(self, name: str, entry: dict[str, Any]) -> None:
        self.data["looks"].setdefault(name, []).append({"at": now(), **entry})
        self.note("look", name)
