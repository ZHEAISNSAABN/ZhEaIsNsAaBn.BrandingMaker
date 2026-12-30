"""The job's own record. Only this code writes it.

Kept in `.logo-studio/` next to the work, so it survives a new chat:
  record.json   stage, answers, history
  looks/        one file for each logo, so rooms can work at the same time
  taps.jsonl    answers the hook saw the user give
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import shutil
from typing import Any

FOLDER = ".logo-studio"
VERSION = 2  # 1 had directions and ideas instead of words and rooms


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
        record = cls(root, {"version": VERSION, "name": name, "created": now(), "stage": first_stage,
                            "answers": [], "picked": "", "rooms": {},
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
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("version") != VERSION:
            raise ValueError("this job was started with an older Logo Studio, which had other steps. "
                             "Start again in a new folder; logo/brief.md and logo/research.md can be copied")
        return cls(root, data)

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

    def _looks_file(self, name: str) -> pathlib.Path:
        return self.root / FOLDER / "looks" / f"{name}.jsonl"

    def looked_at(self) -> list[str]:
        return sorted(path.stem for path in (self.root / FOLDER / "looks").glob("*.jsonl"))

    def looks(self, name: str) -> list[dict[str, Any]]:
        """Every different version seen; a second look at one version replaces the first."""
        path = self._looks_file(name)
        found: list[dict[str, Any]] = []
        for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
            entry = json.loads(line)
            if found and found[-1]["seal"] == entry["seal"]:
                entry["fixed"] = entry.get("fixed") or found[-1].get("fixed", "")
                found[-1] = entry
            else:
                found.append(entry)
        return found

    def add_look(self, name: str, entry: dict[str, Any]) -> None:
        path = self._looks_file(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps({"at": now(), **entry}, ensure_ascii=False) + "\n")

    def put_away_looks(self, name: str, folder: pathlib.Path) -> None:
        """A new start in a room begins with no looks; the old ones are kept."""
        if self._looks_file(name).is_file():
            folder.mkdir(parents=True, exist_ok=True)
            shutil.move(self._looks_file(name), folder / f"{name}-looks.jsonl")
