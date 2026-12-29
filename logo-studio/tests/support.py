"""Shared by the Logo Studio tests."""
from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

# sibling imports after sys.path setup
import studio  # noqa: E402

FONT = str(HERE / "fonts" / "cairo-test.ttf")
OLD_TOOLS = HERE.parents[1] / "logo-maker" / "tools"


# Stands in for SearchUnsearchable: its check prints the verdict the test wrote.
SCRIPT = """import pathlib, sys
said = pathlib.Path(sys.argv[3] + ".verdict").read_text(encoding="utf-8")
print(said)
raise SystemExit(0 if '"all_floors_pass": true' in said else 2)
"""
RIVALS = ("https://one.example/", "https://two.example/ac", "https://www.three.example")


def install_search(folder: pathlib.Path, version: str = "2.5.4") -> pathlib.Path:
    (folder / "scripts").mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(f"---\nname: search-unsearchable\nversion: {version}\n---\n", "utf-8")
    (folder / "scripts" / "round_log.py").write_text(SCRIPT, "utf-8")
    return folder


class InFolder(unittest.TestCase):
    """Each test works in its own empty folder."""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = pathlib.Path(holder.name).resolve()
        self.addCleanup(os.chdir, pathlib.Path.cwd())
        os.chdir(self.root)
        elsewhere = tempfile.TemporaryDirectory()
        self.addCleanup(elsewhere.cleanup)
        self.skill = install_search(pathlib.Path(elsewhere.name) / "search-unsearchable")
        settings = mock.patch.dict(os.environ, {"SEARCH_UNSEARCHABLE_SKILL": str(self.skill)})
        settings.start()
        self.addCleanup(settings.stop)
        os.environ.pop("SEARCH_UNSEARCHABLE_ROUND_LOG", None)

    def search(self, depth: int = 4, searches: int = 9, **changes: object) -> None:
        """A finished round, unless `changes` says otherwise."""
        at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=1)
        pages = [{"type": "page", "url": url, "status": "opened"} for url in RIVALS]
        pages.append({"type": "page", "url": "https://closed.example", "status": "blocked"})
        (self.root / "round-log.jsonl").write_text("\n".join(map(json.dumps, pages)), "utf-8")
        verdict = {"all_floors_pass": True, "mode": "full", "target_depth": depth,
                   "computed_depth": depth, "depth_result": "reached", "depth_open_branches": [],
                   "searches": searches, "signed_queries": searches, "pages_opened": 3,
                   "compliance_floors": {}, "first_event": at.isoformat(), **changes}
        (self.root / "round-log.jsonl.verdict").write_text(json.dumps(verdict), "utf-8")

    def run_studio(self, *arguments: str) -> tuple[int, str]:
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = studio.main(list(arguments))
        return code, said.getvalue()
