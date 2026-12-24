"""run.py state machine + hook stage-from-state tests (v0.23)."""
import json
import pathlib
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

    def test_picker_during_rooms_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion", "tool_input": {}},
                self._state(tmp, "rooms"))
            self.assertEqual(result["decision"], "deny")
            self.assertIn("rooms", result["reason"])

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


if __name__ == "__main__":
    unittest.main()
