"""Research must come from SearchUnsearchable; this proves that it did.

SearchUnsearchable judges its own log. Its `round_log.py check` is run
here and its verdict is read; none of its rules are copied, so a new
release of it needs no change in this file.

Limit: a log shows what was searched and opened, not that the notes
understood it. Without its recorder hook the log is typed by the assistant,
and the report says so.
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Any

from .record import Record, digest
from .workshop import ScriptError

LEAST_VERSION = (2, 5, 4)
FIRST_DEPTH = 4
DEEPER_BY = 4
LAST_DEPTH = FIRST_DEPTH + DEEPER_BY
LEAST_NEW = 3  # new searches a deeper round must add
PLACE_ENV = "SEARCH_UNSEARCHABLE_SKILL"
LOG_ENV = "SEARCH_UNSEARCHABLE_ROUND_LOG"
SKILL = "skills/search-unsearchable"
FINISHED = ("reached", "stopped early: nothing left to split")
CHECK_SECONDS = 60


@dataclass
class Skill:
    folder: pathlib.Path
    version: tuple[int, ...]

    @property
    def script(self) -> pathlib.Path:
        return self.folder / "scripts" / "round_log.py"

    @property
    def label(self) -> str:
        return ".".join(map(str, self.version))


def _places() -> list[pathlib.Path]:
    """Where a host installs it: named, beside this plugin, or in Claude's folders."""
    named = os.environ.get(PLACE_ENV)
    if named:
        return [pathlib.Path(named)]
    beside = pathlib.Path(__file__).resolve().parents[3]
    home = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude")
    found = [*beside.glob(f"*/{SKILL}"), beside / "search-unsearchable"]
    for pattern in (f"synced/*/*/{SKILL}", f"cache/*/*/*/{SKILL}"):
        found += (home / "plugins").glob(pattern)
    return [*found, home / SKILL, pathlib.Path.cwd() / ".claude" / SKILL,
            pathlib.Path("/mnt/skills/user/search-unsearchable")]


def _read(folder: pathlib.Path) -> Skill | None:
    page = folder / "SKILL.md"
    if not page.is_file() or not (folder / "scripts" / "round_log.py").is_file():
        return None
    version = re.search(r"^version:\s*['\"]?(\d+(?:\.\d+)*)", page.read_text(encoding="utf-8"), re.MULTILINE)
    return Skill(folder, tuple(map(int, version[1].split(".")))) if version else None


INSTALL = (
    "Claude Code: /plugin marketplace add ZHEAISNSAABN/ZhEaIsNsAaBn.Skills, then "
    "/plugin install search-unsearchable@zheaisnsaabn. Any host with a skills folder: "
    "download the release zip from github.com/ZHEAISNSAABN/ZhEaIsNsAaBn.SearchUnsearchable"
    "/releases (or clone that repo) and put its skills/search-unsearchable folder in the "
    "host's skills folder, or upload it where the host takes skill uploads. Installed "
    f"somewhere unusual: set {PLACE_ENV} to its skill folder. If this host cannot install "
    "skills or run Python, Logo Studio cannot run here: keep the brief and move to a host "
    "that can; do not research another way")


def find() -> Skill:
    """The newest installed copy, or a refusal naming the install path."""
    found = [skill for skill in map(_read, _places()) if skill]
    needed = ".".join(map(str, LEAST_VERSION))
    if not found:
        raise ScriptError(
            f"Logo Studio needs the SearchUnsearchable plugin, {needed} or newer, and it is not "
            f"installed. Ask the user to install it, then start again. {INSTALL}")
    best = max(found, key=lambda skill: skill.version)
    if best.version < LEAST_VERSION:
        raise ScriptError(
            f"SearchUnsearchable {best.label} is too old; Logo Studio needs {needed} or newer. "
            "Ask the user to update it, then start again. Claude Code: "
            "/plugin marketplace update zheaisnsaabn, then "
            "/plugin update search-unsearchable@zheaisnsaabn. A manual copy: replace its "
            f"skills/search-unsearchable folder with the {needed} release. {INSTALL}")
    return best


def log_path(record: Record) -> pathlib.Path:
    named = os.environ.get(LOG_ENV)
    return pathlib.Path(named) if named else record.root / "round-log.jsonl"


def depth(record: Record) -> int:
    return int(record.data.get("depth", FIRST_DEPTH))


def commands(record: Record) -> list[str]:
    """What to run before the first search of this round."""
    script, goal = find().script, depth(record)
    start = " ".join(f'"{part}"' if " " in part else part for part in (sys.executable, str(script)))
    start += " event"
    if goal == FIRST_DEPTH:
        return [f"{start} mode full --target-depth {goal}"]
    return [f"{start} mode full --target-depth {goal} --override",
            f'{start} depth_override "Logo Studio went from depth {FIRST_DEPTH} to {goal}: '
            'not enough data or no good idea"']


def _verdict(log: pathlib.Path) -> dict[str, Any]:
    """SearchUnsearchable's own check of the log."""
    try:
        ran = subprocess.run([sys.executable, str(find().script), "check", "--file", str(log)],
                             capture_output=True, text=True, encoding="utf-8", check=False,
                             timeout=CHECK_SECONDS)
        found = json.loads(ran.stdout)
    except (ValueError, subprocess.TimeoutExpired) as error:
        raise ScriptError(f"SearchUnsearchable could not check {log.name}: {error}") from error
    if not isinstance(found, dict):
        raise ScriptError(f"SearchUnsearchable gave no report for {log.name}")
    return {**found, "passed": ran.returncode == 0 and found.get("all_floors_pass") is True}


def _older_than_job(record: Record, verdict: dict[str, Any]) -> bool:
    first = str(verdict.get("first_event") or "")
    return bool(first) and datetime.datetime.fromisoformat(first) < \
        datetime.datetime.fromisoformat(str(record.data["created"]))


def _depth_problems(goal: int, verdict: dict[str, Any]) -> list[str]:
    if verdict.get("mode") != "full" or int(verdict.get("target_depth") or 0) < goal:
        return [f"the search was not declared at depth {goal}; run the SEARCH line of `status`"]
    if verdict.get("depth_result") in FINISHED:
        return []
    owed = [str(branch) for branch in verdict.get("depth_open_branches") or []]
    return [f"the search reached depth {verdict.get('computed_depth')} of {goal}",
            *(f"still owed: {branch}" for branch in owed[:5])]


def round_problems(record: Record) -> tuple[dict[str, Any], list[str]]:
    """(SearchUnsearchable's verdict, what keeps this round from being finished)."""
    log = log_path(record)
    if not log.is_file():
        return {}, [f"no search yet: load the search-unsearchable skill and search to depth "
                    f"{depth(record)}; its log must be {log}"]
    verdict = _verdict(log)
    if _older_than_job(record, verdict):
        return verdict, [f"{log.name} is from before this job; rename it and search for this one"]
    problems = _depth_problems(depth(record), verdict)
    if not verdict["passed"]:
        failed = [name for name, fine in (verdict.get("compliance_floors") or {}).items() if not fine]
        problems.append(f"SearchUnsearchable's own check failed: {', '.join(failed) or 'no searches'}")
    before = record.data.get("searched_before")
    if before is not None and int(verdict.get("searches") or 0) < before + LEAST_NEW:
        problems.append(f"the deeper round needs at least {LEAST_NEW} new searches")
    return verdict, problems


def _same(link: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", link.split("#")[0]).rstrip("/.,;").casefold()


def not_opened(record: Record, links: set[str]) -> list[str]:
    """Links in the notes that the log never shows as opened."""
    opened = set()
    for line in log_path(record).read_text(encoding="utf-8").splitlines():
        event = json.loads(line) if line.strip() else {}
        if event.get("type") == "page" and event.get("status") == "opened":
            opened.add(_same(str(event.get("url"))))
    return sorted(link for link in links if _same(link) not in opened)


def keep_proof(record: Record, verdict: dict[str, Any], rivals: dict[str, int]) -> None:
    """Save what was proven, so the report can show it."""
    signed = int(verdict.get("signed_queries") or 0)
    record.data["research"] = {
        "skill": find().label, "depth": depth(record), "reached": verdict.get("computed_depth"),
        "result": verdict.get("depth_result"), "searches": verdict.get("searches"),
        "pages": verdict.get("pages_opened"), "log": digest(log_path(record)),
        "rivals": rivals,
        "seen_by": "SearchUnsearchable's recorder hook" if signed and signed == verdict.get("searches")
        else "typed by the assistant; no recorder hook on this host"}
    record.save()


def deepen(record: Record, why: str) -> None:
    """Four layers more, once: back to research with a bigger goal."""
    if depth(record) >= LAST_DEPTH:
        raise ScriptError(f"depth {LAST_DEPTH} is the last step. Tell the user plainly what is "
                          "still missing and ask what they want to change")
    verdict, problems = round_problems(record)
    if problems:
        raise ScriptError(f"finish the depth {depth(record)} round first: {problems[0]}")
    record.note("deeper", f"depth {depth(record)} to {LAST_DEPTH}: {why}")
    record.data.update(depth=LAST_DEPTH, stage="research", pending=None, research=None,
                       searched_before=int(verdict.get("searches") or 0),
                       notes_before=digest(record.work / "research.md"))
    record.save()
