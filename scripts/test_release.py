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
        self.assertGreater(tuple(map(int, plugin.split("."))), (0, 1, 20))  # the release before
        self.assertIn(f"## {plugin}", read(".slopthreshold/breaking-changes.md"))

    def test_the_accepted_reason_names_every_script_that_is_run(self) -> None:
        run = {"final.py", "rooms/*/ideas.py", "rooms/*/six.py", "rooms/*/mark.py"}
        code = read("logo-studio/logostudio/looking.py")
        for place in ('record.work / "final.py"', '"rooms" / name / "mark.py"', '"rooms" / room / f"{part}.py"'):
            self.assertIn(place, code)
        reason = next(line for line in read(".skillspector/logo-studio-baseline.yaml").splitlines()
                      if "runs only the drawing script" in line)
        self.assertEqual([name for name in sorted(run) if f"logo/{name}" not in reason], [])

    def test_naming_stop_names_the_install_path(self) -> None:
        naming = read("brand-naming/SKILL.md")
        for text in ("/plugin install search-unsearchable@zheaisnsaabn",
                     "/plugin update search-unsearchable@zheaisnsaabn",
                     "skills/search-unsearchable",
                     "cannot install skills or run Python"):
            self.assertIn(text, naming)
        self.assertIn("A missing dependency names its install path", naming)
        self.assertIn("A missing dependency names its install path", read("SKILL.md"))


class PullRequestTextTest(unittest.TestCase):
    def test_ci_blocks_an_attribution_footer(self) -> None:
        flow = read(".github/workflows/pr-description.yml")
        self.assertIn("run: zh pr-description\n", flow)
        self.assertIn("edited", flow)  # the text can change without a new commit
        self.assertNotIn("continue-on-error", flow)
        self.assertNotIn("pr_attribution", read("zh.json"))  # the default blocks


if __name__ == "__main__":
    unittest.main()
