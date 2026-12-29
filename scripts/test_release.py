"""Release wiring. Run: python3 -m unittest discover -s scripts"""
from __future__ import annotations

import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


class ReleaseTest(unittest.TestCase):
    def test_plugin_and_skill_share_a_version_newer_than_prod(self) -> None:
        plugin = str(json.loads(read(".claude-plugin/plugin.json"))["version"])
        skill = re.search(r"^version: (.+)$", read("SKILL.md"), re.MULTILINE)
        self.assertEqual(skill[1] if skill else "", plugin)
        self.assertGreater(tuple(map(int, plugin.split("."))), (0, 1, 15))  # already on Prod
        self.assertIn(f"## {plugin}", read(".slopthreshold/breaking-changes.md"))

    def test_the_accepted_reason_names_every_script_that_is_run(self) -> None:
        run = set(re.findall(r'record\.work / "(\w+\.py)"', read("logo-studio/logostudio/stages.py")))
        self.assertIn("directions.py", run)
        reason = next(line for line in read(".skillspector/logo-studio-baseline.yaml").splitlines()
                      if "runs only the drawing script" in line)
        self.assertEqual([name for name in sorted(run) if f"logo/{name}" not in reason], [])


class PullRequestTextTest(unittest.TestCase):
    def test_ci_blocks_an_attribution_footer(self) -> None:
        flow = read(".github/workflows/pr-description.yml")
        self.assertIn("run: zh pr-description\n", flow)
        self.assertIn("edited", flow)  # the text can change without a new commit
        self.assertNotIn("continue-on-error", flow)
        self.assertNotIn("pr_attribution", read("zh.json"))  # the default blocks


if __name__ == "__main__":
    unittest.main()
