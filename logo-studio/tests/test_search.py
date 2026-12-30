"""No SearchUnsearchable, no job; and the depth rule: 4, then 4 more."""
from __future__ import annotations

import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import unittest
from unittest import mock

import support
import test_job
from logostudio import search
from logostudio.workshop import ScriptError

REAL = os.environ.get("REAL_SEARCH_SKILL", "")  # a checkout of the real skill, for the last test


class Job(test_job.Job):
    def to_research(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", test_job.BRIEF)
        self.tap("Yes, start")
        self.passes("next")
        self.write("research.md", test_job.RESEARCH)


class Needed(Job):
    def test_no_plugin_no_job(self) -> None:
        shutil.rmtree(self.skill)
        self.blocked("needs the SearchUnsearchable plugin", "start", "Naseem")
        self.assertFalse((self.root / ".logo-studio").exists())

    def test_old_version_is_refused(self) -> None:
        support.install_search(self.skill, "2.5.3")
        self.blocked("2.5.3 is too old", "start", "Naseem")

    def test_missing_stop_names_the_install_path_per_host(self) -> None:
        shutil.rmtree(self.skill)
        code, said = self.run_studio("start", "Naseem")
        self.assertEqual(code, 1, said)
        for named in ("/plugin marketplace add ZHEAISNSAABN/ZhEaIsNsAaBn.Skills",
                       "/plugin install search-unsearchable@zheaisnsaabn",
                       "ZhEaIsNsAaBn.SearchUnsearchable",
                       "skills/search-unsearchable",
                       search.PLACE_ENV,
                       "cannot install"):
            self.assertIn(named, said)

    def test_old_stop_names_the_update_path(self) -> None:
        support.install_search(self.skill, "2.5.3")
        code, said = self.run_studio("start", "Naseem")
        self.assertEqual(code, 1, said)
        self.assertIn("/plugin update search-unsearchable@zheaisnsaabn", said)

    def test_installed_copies_quote_the_version(self) -> None:
        support.install_search(self.skill, "'2.5.4'")
        self.passes("start", "Naseem")

    def test_removed_during_a_job(self) -> None:
        self.to_research()
        self.search()
        shutil.rmtree(self.skill)
        self.blocked("not installed", "next")

    def test_found_in_claude_folders_and_never_in_the_trash(self) -> None:
        home = self.root / "claude"
        inside = "search-unsearchable~g2/skills/search-unsearchable"
        support.install_search(home / "plugins/.trash/x" / inside, "9.0.0")
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(home)}):
            os.environ.pop(search.PLACE_ENV)
            with mock.patch.object(pathlib.Path, "resolve", lambda path: self.root / "a/b/c/d/e.py"):
                with self.assertRaises(ScriptError):
                    search.find()
                support.install_search(home / "plugins/synced/account" / inside, "2.5.4")
                support.install_search(home / "plugins/cache/market/su/2.10.0/skills/search-unsearchable", "2.10.0")
                self.assertEqual(search.find().label, "2.10.0")


class Proof(Job):
    def setUp(self) -> None:
        super().setUp()
        self.to_research()

    def test_the_card_asks_for_depth_four(self) -> None:
        said = self.passes("status")
        self.assertIn("mode full --target-depth 4\n", said)
        self.assertIn("no search yet", said)
        self.blocked("no search yet", "next")

    def test_unfinished_rounds_are_refused(self) -> None:
        for reason, changes in (
                ("still owed: signs: not searched", {"depth_result": "incomplete", "computed_depth": 2,
                                                     "depth_open_branches": ["signs: not searched"]}),
                ("not declared at depth 4", {"target_depth": 2}),
                ("not declared at depth 4", {"mode": "light"}),
                ("check failed: stuffed_zero", {"all_floors_pass": False, "compliance_floors": {
                    "stuffed_zero": False, "execution_evidence": True}}),
                ("from before this job", {"first_event": "2026-01-01T00:00:00+00:00"})):
            with self.subTest(reason):
                self.search(**changes)
                self.blocked(reason, "next")

    def test_a_topic_with_nothing_left_to_split_is_finished(self) -> None:
        self.search(computed_depth=3, depth_result="stopped early: nothing left to split")
        self.passes("next")

    def test_links_must_be_pages_the_search_opened(self) -> None:
        self.search()
        self.write("research.md", test_job.RESEARCH.replace(
            "Three: http://three.example/", "Closed: https://closed.example"))
        self.blocked("closed.example was never opened", "next")

    def test_typed_searches_are_named_in_the_report(self) -> None:
        self.search(signed_queries=0)
        self.passes("next")
        self.passes("report")
        self.assertIn("typed by the assistant; no recorder hook", (self.root / "logo/report.md").read_text("utf-8"))

    def test_a_job_from_before_this_rule_goes_back(self) -> None:
        self.search()
        self.passes("next")
        path = self.root / ".logo-studio/record.json"
        data = json.loads(path.read_text("utf-8"))
        del data["research"], data["depth"]
        path.write_text(json.dumps(data), "utf-8")
        self.write("words.md", test_job.WORDS)
        self.blocked("never proven", "next")


class Deeper(Job):
    def test_thin_data_adds_four_layers_once(self) -> None:
        self.to_research()
        self.write("research.md", test_job.RESEARCH.replace("https://one.example", "one"))
        self.blocked("finish the depth 4 round first", "deeper", "--why", "too few real competitors")
        self.search()
        self.blocked("Run deeper and say why", "next")
        self.blocked("say what is missing", "deeper")
        said = self.passes("deeper", "--why", "too few real competitors")
        self.assertIn("mode full --target-depth 8 --override", said)
        self.assertIn("event depth_override", said)
        self.blocked("not declared at depth 8", "next")
        self.search(8, 10)
        self.write("research.md", test_job.RESEARCH)
        self.blocked("at least 3 new searches", "next")
        self.search(8, 12)
        self.passes("next")
        self.blocked("depth 8 is the last step", "deeper", "--why", "still too few competitors")


@unittest.skipUnless(REAL, "set REAL_SEARCH_SKILL to the skill folder of a SearchUnsearchable checkout")
class RealSkill(Job):
    def event(self, *arguments: str) -> None:
        subprocess.run([sys.executable, str(pathlib.Path(REAL, "scripts/round_log.py")), *arguments],
                       check=True, capture_output=True, cwd=self.root)

    def test_our_commands_and_its_verdict_fit_together(self) -> None:
        os.environ.update(SEARCH_UNSEARCHABLE_SKILL=REAL,
                          SEARCH_UNSEARCHABLE_KEY_FILE=str(self.root / "no.key"))
        self.to_research()
        for line in self.passes("status").splitlines():
            if "round_log.py" in line:
                subprocess.run(shlex.split(line), check=True, capture_output=True, cwd=self.root)
        self.event("event", "category", "competitors")
        self.event("query", "ac logos", "--results", "5", "--intake-gate", "passed", "--category", "competitors")
        self.event("page", "https://one.example", "--method", "host_fetch", "--category", "competitors")
        code, said = self.run_studio("next")
        self.assertEqual(code, 1)
        self.assertIn("reached depth 1 of 4", said)
        self.assertIn("still owed: competitors: not split", said)
        self.assertIn("skill_version_attestation", said)


if __name__ == "__main__":
    unittest.main()
