"""run.py state machine + hook stage-from-state tests (v0.23)."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
# sibling tool import after sys.path setup
import run as run_tool  # noqa: E402
# sibling fixture import after sys.path setup
import test_gate_validator as fixture  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent
                       / "hooks"))
# sibling hook import after sys.path setup
import enforcement_hook as hook  # noqa: E402

ALL = {name: True for name in run_tool.CAPABILITIES}


def write_ledger(directory, events=None):
    path = pathlib.Path(directory) / "run.jsonl"
    rows = events if events is not None else fixture.full_events()
    path.write_text("\n".join(json.dumps(e) for e in rows),
                    encoding="utf-8")
    return str(path)


class RunTest(unittest.TestCase):
    def test_start_creates_state_and_marker_concept(self):
        with tempfile.TemporaryDirectory() as tmp:
            caps = dict(ALL, image=False, human=False)
            state, problems = run_tool.start(
                tmp, caps, ledger="run.jsonl")
            self.assertEqual(problems, [])
            self.assertEqual(state["mode"], "concept")
            self.assertEqual(state["missing_capabilities"],
                             ["image", "human"])
            self.assertTrue((pathlib.Path(tmp) / ".branding-run"
                             / "state.json").is_file())
            self.assertTrue((pathlib.Path(tmp) / ".logo-run"
                             / "active.json").is_file())
            self.assertIn("Stage: brief", run_tool.card_text(state))

    def test_full_refused_when_capability_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, problems = run_tool.start(
                tmp, dict(ALL, search=False), mode="full")
            self.assertIsNone(state)
            self.assertIn("full mode refused", problems[0])

    def test_submit_blocks_missing_files_then_advances(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_ledger(tmp)
            state, _ = run_tool.start(tmp, ALL, ledger="run.jsonl")
            path = str(pathlib.Path(tmp) / ".branding-run"
                       / "state.json")
            _, problems = run_tool.submit(path)
            self.assertTrue(any("out/brief.md" in p
                                for p in problems))
            brief = pathlib.Path(tmp) / "out" / "brief.md"
            brief.parent.mkdir(parents=True)
            brief.write_text("signed brief", encoding="utf-8")
            state, problems = run_tool.submit(path)
            self.assertEqual(problems, [], problems)
            self.assertEqual(state["stage"], "research")

    def test_find_state_from_subfolder(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL, ledger="run.jsonl")
            deep = pathlib.Path(tmp) / "a" / "b"
            deep.mkdir(parents=True)
            found = run_tool.find_state(str(deep))
            self.assertTrue(found.endswith("state.json"))

    def test_hook_test_arms_always_deny(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, _ = run_tool.start(tmp, ALL, test_hook=True)
            self.assertEqual(state["test_mode"], "always_deny")
            self.assertIn("hooks fire",
                          run_tool.hook_test_text(state))


class HookStateTest(unittest.TestCase):
    def _state(self, tmp, stage, **extra):
        marker = {"ledger": write_ledger(tmp), "stage": stage,
                  "mode": "full"}
        marker.update(extra)
        return marker

    def test_normal_picker_at_brief_no_extra_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion", "tool_input": {}},
                self._state(tmp, "brief"))
            self.assertEqual(result["decision"], "allow",
                             result["reason"])

    def _events_through(self, gate, drop=()):
        """The honest ledger cut right after one gate's validator run."""
        events = [e for e in fixture.full_events()
                  if e["kind"] not in drop]
        end = next(i for i, e in enumerate(events)
                   if e["kind"] == "validator_run"
                   and e["through"] == gate)
        return fixture.restamp(events[:end + 1])

    def test_picker_during_research_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion", "tool_input": {}},
                self._state(tmp, "research"))
            self.assertEqual(result["decision"], "deny")
            self.assertIn("research", result["reason"])

    def test_direction_picker_possible_before_g4(self):
        call = {"tool_name": "AskUserQuestion", "tool_input": {}}
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "rooms")
            write_ledger(tmp, self._events_through("G3"))
            result = hook.decide(call, marker)
            self.assertEqual(result["decision"], "allow",
                             result["reason"])
            write_ledger(tmp, self._events_through("G2"))
            self.assertEqual(hook.decide(call, marker)["decision"],
                             "deny")

    def test_acceptance_picker_not_blocked_by_itself(self):
        events = fixture.full_events()[:3]
        fixture.find(events, "preflight")["capabilities"][
            "ai_hero"] = False
        call = {"tool_name": "AskUserQuestion", "tool_input": {}}
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "brief")
            write_ledger(tmp, fixture.restamp(events))
            result = hook.decide(call, marker)
            self.assertEqual(result["decision"], "allow",
                             result["reason"])
            started = [*events, {"kind": "generation"}]
            write_ledger(tmp, fixture.restamp(started))
            self.assertEqual(hook.decide(call, marker)["decision"],
                             "deny")

    def test_concept_report_allowed_kit_file_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "deliver", mode="concept")
            write_ledger(tmp, self._events_through("G2"))
            for name, expected in (("out/report.md", "allow"),
                                   ("out/brand-kit.pdf", "deny"),
                                   ("out/logos.zip", "deny")):
                result = hook.decide(
                    {"tool_name": "SendUserFile",
                     "tool_input": {"files": [name]}}, marker)
                self.assertEqual(result["decision"], expected, name)

    def test_shell_on_run_state_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "brief")
            for command, expected in (
                    ("echo {} > .branding-run/state.json", "deny"),
                    ("python3 tools/run.py submit", "allow")):
                result = hook.decide(
                    {"tool_name": "Bash",
                     "tool_input": {"command": command}}, marker)
                self.assertEqual(result["decision"], expected)

    def test_send_user_file_side_door_denied_before_pick(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "SendUserFile", "tool_input": {}},
                self._state(tmp, "logo-drawing"))
            self.assertEqual(result["decision"], "deny")

    def test_send_user_file_at_logo_pick_allows(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "SendUserFile", "tool_input": {}},
                self._state(tmp, "logo-pick"))
            self.assertEqual(result["decision"], "allow",
                             result["reason"])

    def test_direct_state_write_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "Write",
                 "tool_input": {"file_path":
                                "/x/.branding-run/state.json"}},
                self._state(tmp, "brief"))
            self.assertEqual(result["decision"], "deny")

    def test_concept_kit_package_denied_at_deliver(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "package_kit", "tool_input": {}},
                self._state(tmp, "deliver", mode="concept"))
            self.assertEqual(result["decision"], "deny")
            self.assertIn("concept", result["reason"])

    def test_marker_found_from_subfolder(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL, ledger="run.jsonl")
            deep = pathlib.Path(tmp) / "x" / "y"
            deep.mkdir(parents=True)
            marker = hook._load_marker({"cwd": str(deep)})
            self.assertEqual(marker["stage"], "brief")


class HookProcessTest(unittest.TestCase):
    """The real command from hooks.json, fed the host's JSON."""

    def _run(self, payload):
        script = pathlib.Path(hook.__file__).with_name("run_hook.sh")
        return subprocess.run(
            [shutil.which("sh"), str(script)], check=True, text=True,
            input=json.dumps(payload), capture_output=True).stdout

    def test_silent_when_not_objecting(self):
        # An "allow" here would skip the user's permission prompt.
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual("", self._run(
                {"tool_name": "Write", "cwd": tmp,
                 "tool_input": {"file_path": "a.txt"}}))

    def test_denies_in_active_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL, ledger="missing.jsonl")
            out = json.loads(self._run(
                {"tool_name": "SendUserFile", "cwd": tmp,
                 "tool_input": {}}))["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "deny")

    def test_crash_in_active_run_denies(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL, ledger="missing.jsonl")
            out = json.loads(self._run(
                {"tool_name": "Write", "cwd": tmp,
                 "tool_input": "not an object"}))
            self.assertIn("hook failed", out["hookSpecificOutput"][
                "permissionDecisionReason"])

    def test_matcher_covers_mcp_and_shell(self):
        config = pathlib.Path(hook.__file__).parents[2] / "hooks"
        rules = json.loads((config / "hooks.json").read_text(
            encoding="utf-8"))["hooks"]["PreToolUse"]
        for tool in ("Bash", "Write", "SendUserFile",
                     "mcp__files__publish_files"):
            self.assertRegex(tool, rules[0]["matcher"])
        self.assertNotRegex("Read", rules[0]["matcher"])


class NamingValidatorTest(unittest.TestCase):
    def test_naming_record_checked_at_judges(self):
        with tempfile.TemporaryDirectory() as tmp:
            record = pathlib.Path(tmp) / "naming.json"
            record.write_text("{}", encoding="utf-8")
            state = {"stage": "judges", "root": tmp,
                     "naming": "naming.json"}
            problems = run_tool._naming_problems(state)
            self.assertIn("naming: winner missing", problems)
            self.assertEqual(run_tool._naming_problems(
                dict(state, naming="")), [])

    def test_report_says_when_naming_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, _ = run_tool.start(tmp, ALL)
            self.assertIn("Naming validator: not run",
                          run_tool.report_text(state))


if __name__ == "__main__":
    unittest.main()
