"""run.py state machine + hook stage-from-state tests (v0.23)."""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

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
                    encoding="utf-8", newline="\n")
    witness_dir = pathlib.Path(directory) / ".branding-run"
    witness_dir.mkdir(parents=True, exist_ok=True)
    (witness_dir / "user-prompts.jsonl").write_text(
        "\n".join(json.dumps(entry) for entry in (
            {"prompt_sha256": "b" * 64,
             "ts": "2026-12-23T08:10:30+02:00"},
            {"prompt_sha256": "c" * 64,
             "ts": "2026-12-23T08:37:30+02:00"})) + "\n",
        encoding="utf-8")
    return str(path)


class RunTest(unittest.TestCase):
    def test_start_creates_state_and_marker_concept(self):
        with tempfile.TemporaryDirectory() as tmp:
            caps = dict(ALL, image=False, human=False)
            state, problems = run_tool.start(
                tmp, caps)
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
            run_tool.start(tmp, ALL)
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
            run_tool.start(tmp, ALL)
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
            run_tool.start(tmp, ALL)
            out = json.loads(self._run(
                {"tool_name": "SendUserFile", "cwd": tmp,
                 "tool_input": {}}))["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "deny")

    def test_crash_in_active_run_denies(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL)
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
        self.assertRegex("Skill", rules[0]["matcher"])
        self.assertNotRegex("Read", rules[0]["matcher"])


def svg(fill):
    return f'<svg xmlns="http://www.w3.org/2000/svg" fill="{fill}"/>'


class ArmedTest(unittest.TestCase):
    """Loading the skill is enough; run.py cannot be skipped."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name) / "work"
        self.root.mkdir()
        patch = mock.patch.object(
            hook.tempfile, "gettempdir", return_value=folder.name)
        patch.start()
        self.addCleanup(patch.stop)

    def call(self, tool, session="s1", **tool_input):
        return hook._guarded_decide({
            "tool_name": tool, "tool_input": tool_input,
            "session_id": session, "cwd": str(self.root)})["decision"]

    def load_skill(self):
        self.assertEqual(self.call(
            "Skill", skill="branding-maker:branding-maker"), "allow")

    def test_skipping_run_py_blocks_draw_ask_and_deliver(self):
        self.assertEqual(self.call("SendUserFile"), "allow")
        self.load_skill()
        self.assertEqual(self.call("SendUserFile"), "deny")
        self.assertEqual(self.call("Artifact"), "deny")
        self.assertEqual(self.call("AskUserQuestion"), "deny")
        self.assertEqual(self.call(
            "Write", file_path="a.svg", content=svg("red")), "deny")
        self.assertEqual(self.call(
            "Write", file_path="a.html", content=svg("red")), "deny")
        self.assertEqual(self.call(
            "Bash", command="python3 make.py -o logo.png"), "deny")
        self.assertEqual(self.call(
            "mcp__visualize__show_widget", widget_code=svg("red")),
            "deny")

    def test_armed_leaves_other_work_and_sessions_alone(self):
        self.load_skill()
        self.assertEqual(self.call(
            "Write", file_path="out/brief.md", content="x"), "allow")
        self.assertEqual(self.call(
            "Bash", command="python3 run.py start --mode sketch"),
            "allow")
        self.assertEqual(self.call("SendUserFile", session="s2"),
                         "allow")

    def test_other_skill_does_not_arm(self):
        self.call("Skill", skill="other:docs")
        self.assertEqual(self.call("SendUserFile"), "allow")

    def test_typed_slash_command_arms(self):
        hook._guarded_decide({
            "hook_event_name": "UserPromptExpansion",
            "command_name": "branding-maker:branding-maker",
            "session_id": "s1", "cwd": str(self.root)})
        self.assertEqual(self.call("SendUserFile"), "deny")

    def test_reloading_after_a_finished_run_arms_again(self):
        self.load_skill()
        run_tool.stop(str(self.root))
        self.assertEqual(self.call("SendUserFile"), "allow")
        armed = pathlib.Path(hook._armed_path({"session_id": "s1"}))
        armed.write_text("99999999999")
        self.assertEqual(self.call("SendUserFile"), "deny")

    def test_stop_asks_the_user(self):
        self.load_skill()
        self.assertEqual(self.call(
            "Bash", command='python3 "/p/run.py" stop'), "ask")
        self.assertEqual(self.call(
            "Bash", command='python3 run.py submit --approved '
                            '"do not stop"'), "allow")

    def test_restart_cannot_drop_an_active_run(self):
        run_tool.start(str(self.root), ALL)
        state, problems = run_tool.start(
            str(self.root), ALL, mode="sketch")
        self.assertIsNone(state)
        self.assertIn("already at stage brief", problems[0])

    def test_full_run_drawing_waits_for_signed_brief(self):
        run_tool.start(str(self.root), ALL)
        draw = {"file_path": "out/a.svg", "content": svg("red")}
        events = fixture.full_events()
        end = next(i for i, e in enumerate(events)
                   if e["kind"] == "brief_signoff")
        write_ledger(self.root, events[:end])
        self.assertEqual(self.call("Write", **draw), "deny")
        write_ledger(self.root, events[:end + 1])
        self.assertEqual(self.call("Write", **draw), "allow")

    def test_sketch_mode_end_to_end(self):
        self.load_skill()
        run_tool.start(str(self.root), {}, mode="sketch")
        path = str(self.root / ".branding-run" / "state.json")
        out = self.root / "out"
        (out / "sketches").mkdir(parents=True)
        draw = {"file_path": "out/sketches/a.svg",
                "content": svg("red")}
        self.assertEqual(self.call("AskUserQuestion"), "allow")
        self.assertEqual(self.call("Write", **draw), "deny")
        (out / "brief.md").write_text("Name: X")
        self.assertIn("not approved", run_tool.submit(path)[1][0])
        self.assertEqual(run_tool.submit(path, "yes, go")[1], [])
        self.assertEqual(self.call("Write", **draw), "allow")
        self.assertEqual(self.call(
            "SendUserFile", files=["out/sketches/a.svg"]), "deny")
        for name in "abc":
            (out / "sketches" / f"{name}.svg").write_text(svg("red"))
        self.assertIn("3 different", run_tool.submit(path)[1][0])
        for name, fill in zip("abc", ("red", "blue", "tan"),
                              strict=True):
            (out / "sketches" / f"{name}.svg").write_text(svg(fill))
        state, problems = run_tool.submit(path)
        self.assertEqual((state["stage"], problems), ("done", []))
        sheet = (out / "sketches.html").read_text()
        self.assertIn("exploration only", sheet)
        self.assertEqual(sheet.count('width="16"'), 6)
        for name, expected in (("out/sketches.html", "allow"),
                               ("out/final-logo.svg", "deny"),
                               ("out/sketch-kit.pdf", "deny")):
            self.assertEqual(self.call(
                "SendUserFile", files=[name]), expected, name)
        self.assertIn("yes, go", run_tool.report_text(state))


class LedgerStartTest(unittest.TestCase):
    """v0.29: start creates the ledger; submit never dead-ends."""

    def test_concept_start_without_ledger_reaches_submit(self):
        with tempfile.TemporaryDirectory() as tmp:
            caps = dict(ALL, image=False, human=False)
            state, problems = run_tool.start(tmp, caps)
            self.assertEqual(problems, [])
            self.assertEqual(state["mode"], "concept")
            self.assertEqual(state["ledger"], "run.jsonl")
            self.assertTrue((pathlib.Path(tmp)
                             / "run.jsonl").is_file())
            marker = json.loads((pathlib.Path(tmp) / ".logo-run"
                                 / "active.json").read_text())
            self.assertEqual(marker["ledger"], "run.jsonl")
            self.assertIn("Ledger: run.jsonl",
                          run_tool.card_text(state))
            brief = pathlib.Path(tmp) / "out" / "brief.md"
            brief.parent.mkdir(parents=True)
            brief.write_text("brief", encoding="utf-8")
            path = str(pathlib.Path(tmp) / ".branding-run"
                       / "state.json")
            _, problems = run_tool.submit(path)
            self.assertTrue(problems)
            self.assertFalse(any("no ledger" in p
                                 for p in problems), problems)

    def test_missing_explicit_ledger_refuses_at_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, problems = run_tool.start(
                tmp, ALL, ledger="missing.jsonl")
            self.assertIsNone(state)
            self.assertIn("does not exist", problems[0])
            self.assertIn("omit --ledger", problems[0])
            self.assertFalse((pathlib.Path(tmp) / ".branding-run"
                              / "state.json").exists())

    def test_nonempty_default_ledger_refuses_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = pathlib.Path(tmp) / "run.jsonl"
            ledger.write_text('{"kind": "old"}\n',
                              encoding="utf-8")
            state, problems = run_tool.start(tmp, ALL)
            self.assertIsNone(state)
            self.assertIn("earlier run", problems[0])
            self.assertEqual(ledger.read_text(),
                             '{"kind": "old"}\n')

    def test_sketch_start_creates_no_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            state, problems = run_tool.start(
                tmp, {}, mode="sketch")
            self.assertEqual(problems, [])
            self.assertEqual(state["ledger"], "")
            self.assertFalse((pathlib.Path(tmp)
                              / "run.jsonl").exists())

    def _legacy_state(self, tmp):
        run_tool.start(tmp, ALL)
        path = pathlib.Path(tmp) / ".branding-run" / "state.json"
        state = json.loads(path.read_text())
        state["ledger"] = ""
        path.write_text(json.dumps(state), encoding="utf-8")
        brief = pathlib.Path(tmp) / "out" / "brief.md"
        brief.parent.mkdir(parents=True, exist_ok=True)
        brief.write_text("brief", encoding="utf-8")
        return str(path)

    def test_legacy_no_ledger_state_recovers_at_submit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._legacy_state(tmp)
            (pathlib.Path(tmp) / "run.jsonl").unlink()
            state, problems = run_tool.submit(path)
            self.assertEqual(state["ledger"], "run.jsonl")
            self.assertTrue((pathlib.Path(tmp)
                             / "run.jsonl").is_file())
            self.assertFalse(any("no ledger" in p
                                 for p in problems), problems)
            marker = json.loads((pathlib.Path(tmp) / ".logo-run"
                                 / "active.json").read_text())
            self.assertEqual(marker["ledger"], "run.jsonl")

    def test_legacy_nonempty_default_not_adopted_silently(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._legacy_state(tmp)
            ledger = pathlib.Path(tmp) / "run.jsonl"
            ledger.write_text('{"kind": "old"}\n',
                              encoding="utf-8")
            state, problems = run_tool.submit(path)
            self.assertEqual(state["ledger"], "")
            self.assertIn("not adopted silently", problems[0])
            self.assertEqual(ledger.read_text(),
                             '{"kind": "old"}\n')

    def test_deleted_recorded_ledger_names_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL)
            (pathlib.Path(tmp) / "run.jsonl").unlink()
            brief = pathlib.Path(tmp) / "out" / "brief.md"
            brief.parent.mkdir(parents=True)
            brief.write_text("brief", encoding="utf-8")
            path = str(pathlib.Path(tmp) / ".branding-run"
                       / "state.json")
            _, problems = run_tool.submit(path)
            self.assertIn("recovery:", problems[0])
            self.assertIn("without --ledger", problems[0])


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


class DevReviewHookTest(unittest.TestCase):
    """Bugs 3-6: record, prompt witness, kit folder, stop variables."""

    def _state(self, tmp, stage, mode="full"):
        state = {"stage": stage, "mode": mode, "root": tmp,
                 "ledger": "run.jsonl", "run_id": "run-1"}
        folder = pathlib.Path(tmp) / ".branding-run"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "state.json").write_text(json.dumps(state),
                                           encoding="utf-8")
        return state

    def test_kit_folder_write_denied_outside_full_deliver(self):
        with tempfile.TemporaryDirectory() as tmp:
            for stage, mode in (("deliver", "concept"),
                                ("done", "sketch"),
                                ("logo-checks", "full")):
                marker = self._state(tmp, stage, mode)
                write_ledger(tmp, fixture.full_events())
                result = hook.decide(
                    {"tool_name": "Write",
                     "tool_input": {"file_path": "out/kit/tokens.json"}},
                    marker)
                self.assertEqual(result["decision"], "deny",
                                 (stage, mode, result))
            marker = self._state(tmp, "deliver", "concept")
            result = hook.decide(
                {"tool_name": "SendUserFile",
                 "tool_input": {"files": ["out/kit/guidelines.md"]}},
                marker)
            self.assertEqual(result["decision"], "deny", result)
            result = hook.decide(
                {"tool_name": "Bash",
                 "tool_input": {"command":
                                "zip -r out/brand-kit.zip out/kit"}},
                marker)
            self.assertEqual(result["decision"], "deny", result)
            for path in ("out/report.md", "out/kitchen/notes.md"):
                result = hook.decide(
                    {"tool_name": "Write",
                     "tool_input": {"file_path": path}}, marker)
                self.assertEqual(result["decision"], "allow", path)

    def test_kit_folder_write_allowed_full_deliver_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "deliver", "full")
            write_ledger(tmp, fixture.full_events())
            result = hook.decide(
                {"tool_name": "Write",
                 "tool_input": {"file_path": "out/kit/tokens.json"}},
                marker)
            self.assertEqual(result["decision"], "allow", result)

    def test_stop_variable_forms_ask(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._state(tmp, "brief")
            for command in ("$RUN stop", "${RUN} stop",
                            '"$RUN" stop', "%RUN% stop",
                            "$env:RUN stop", "python3 $RUN stop",
                            'run.py "stop"', "run.py $CMD",
                            "RUN.PY STOP", "~/tools/run.py stop"):
                result = hook.decide(
                    {"tool_name": "Bash",
                     "tool_input": {"command": command}}, marker)
                self.assertEqual(result["decision"], "ask", command)
            for command in ("docker stop x", "echo stop",
                            "$RUN submit"):
                result = hook.decide(
                    {"tool_name": "Bash",
                     "tool_input": {"command": command}}, marker)
                self.assertEqual(result["decision"], "allow", command)

    def test_user_prompt_submit_witnesses_hash_not_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL)
            out = hook._guarded_decide({
                "hook_event_name": "UserPromptSubmit",
                "session_id": "s1", "cwd": tmp,
                "prompt": "Accept provisional, go ahead"})
            self.assertEqual(out["decision"], "allow")
            witness = (pathlib.Path(tmp) / ".branding-run"
                       / "user-prompts.jsonl")
            self.assertTrue(witness.is_file())
            body = witness.read_text(encoding="utf-8")
            self.assertNotIn("Accept provisional", body)
            entry = json.loads(body.strip())
            self.assertIn("prompt_sha256", entry)
            config = pathlib.Path(hook.__file__).parents[2] / "hooks"
            rules = json.loads((config / "hooks.json").read_text(
                encoding="utf-8"))["hooks"]
            self.assertIn("UserPromptSubmit", rules)

    def test_record_picker_and_provisional_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            caps = dict(ALL, image=False)
            run_tool.start(tmp, caps)
            events = fixture.full_events()[:3]
            fixture.find(events, "preflight")["capabilities"][
                "ai_hero"] = False
            write_ledger(tmp, fixture.restamp(events))
            code = run_tool.main([
                "record", "picker", "--dir", tmp,
                "--decision", "provisional-acceptance",
                "--title", "Proceed provisional?",
                "--status-line", "provisional: no image tool",
                "--presentation", "host_picker",
                "--option", "Proceed|concept only|recommended,approve",
                "--option", "Stop|wait for image tool|"])
            self.assertEqual(code, 0)
            # No witness yet: hooks claimed in fixture preflight, so
            # typed approval must refuse and leave ledger unchanged.
            before = (pathlib.Path(tmp) / "run.jsonl").read_bytes()
            code = run_tool.main([
                "record", "provisional-acceptance",
                "--dir", tmp, "--by", "Hassan",
                "--approval-text", "Accept provisional, go ahead"])
            self.assertEqual(code, 1)
            self.assertEqual(
                (pathlib.Path(tmp) / "run.jsonl").read_bytes(), before)
            hook._guarded_decide({
                "hook_event_name": "UserPromptSubmit",
                "session_id": "s1", "cwd": tmp,
                "prompt": "Accept provisional, go ahead"})
            code = run_tool.main([
                "record", "provisional-acceptance",
                "--dir", tmp, "--by", "Hassan",
                "--approval-text", "Accept provisional, go ahead"])
            self.assertEqual(code, 0)
            rows = [json.loads(line) for line in
                    (pathlib.Path(tmp) / "run.jsonl")
                    .read_text(encoding="utf-8").splitlines()]
            acceptance = rows[-1]
            self.assertEqual(acceptance["kind"],
                             "provisional_acceptance")
            self.assertEqual(acceptance["scope_tokens"],
                             ["degraded:ai_hero"])
            self.assertEqual(acceptance["approval"]["source"],
                             "user_prompt_submit")
            self.assertEqual(acceptance["seq"], len(rows))
            prev = rows[-2]["hash"]
            self.assertEqual(
                acceptance["hash"],
                fixture.event_hash(acceptance, prev))



class BlockerFixTest(unittest.TestCase):
    """Dev blockers: tap witness, approval binding, record kinds,
    judge export."""

    def _provisional_run(self, tmp):
        caps = dict(ALL, image=False)
        run_tool.start(tmp, caps)
        events = fixture.full_events()[:3]
        fixture.find(events, "preflight")["capabilities"][
            "ai_hero"] = False
        write_ledger(tmp, fixture.restamp(events))
        code = run_tool.main([
            "record", "picker", "--dir", tmp,
            "--decision", "provisional-acceptance",
            "--title", "Proceed provisional?",
            "--status-line", "provisional: no image tool",
            "--presentation", "host_picker",
            "--option",
            "Proceed provisional|concept only|recommended,approve",
            "--option", "Stop|wait for image tool|"])
        self.assertEqual(code, 0)

    def _tap(self, tmp, label):
        return hook._guarded_decide({
            "hook_event_name": "PostToolUse",
            "tool_name": "AskUserQuestion",
            "session_id": "s1", "cwd": tmp,
            "tool_input": {"questions": [{
                "question": "Proceed provisional?",
                "options": [{"label": "Proceed provisional"},
                            {"label": "Stop"}]}]},
            "tool_response": {"answers": {
                "Proceed provisional?": label}}})

    def _rows(self, tmp):
        return [json.loads(line) for line in
                (pathlib.Path(tmp) / "run.jsonl")
                .read_text(encoding="utf-8").splitlines()]

    def test_picker_tap_witnesses_taps_only_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._provisional_run(tmp)
            out = self._tap(tmp, "Proceed provisional")
            self.assertEqual(out["decision"], "allow", out)
            witness = (pathlib.Path(tmp) / ".branding-run"
                       / "user-prompts.jsonl").read_text(
                           encoding="utf-8")
            self.assertNotIn("Proceed provisional", witness)
            entries = [json.loads(line)
                       for line in witness.splitlines()]
            self.assertEqual(entries[-1]["source"], "picker_tap")
            code = run_tool.main([
                "record", "provisional-acceptance",
                "--dir", tmp, "--by", "Hassan",
                "--approval-text", "Proceed provisional"])
            self.assertEqual(code, 0)
            acceptance = self._rows(tmp)[-1]
            self.assertEqual(acceptance["approval"]["source"],
                             "picker_tap")
            config = pathlib.Path(hook.__file__).parents[2] / "hooks"
            rules = json.loads((config / "hooks.json").read_text(
                encoding="utf-8"))["hooks"]
            self.assertIn("PostToolUse", rules)
            self.assertIn("AskUserQuestion",
                          rules["PostToolUse"][0]["matcher"])

    def test_rejection_never_counts_as_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._provisional_run(tmp)
            self._tap(tmp, "Stop")
            before = (pathlib.Path(tmp) / "run.jsonl").read_bytes()
            code = run_tool.main([
                "record", "provisional-acceptance",
                "--dir", tmp, "--by", "Hassan",
                "--approval-text", "Stop"])
            self.assertEqual(code, 1)
            self.assertEqual(
                (pathlib.Path(tmp) / "run.jsonl").read_bytes(), before)
            hook._guarded_decide({
                "hook_event_name": "UserPromptSubmit",
                "session_id": "s1", "cwd": tmp,
                "prompt": "No, do not proceed"})
            code = run_tool.main([
                "record", "provisional-acceptance",
                "--dir", tmp, "--by", "Hassan",
                "--approval-text", "No, do not proceed"])
            self.assertEqual(code, 1)
            self.assertEqual(
                (pathlib.Path(tmp) / "run.jsonl").read_bytes(), before)

    def test_same_yes_consumed_once_by_hash_and_ts(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._provisional_run(tmp)
            brief = pathlib.Path(tmp) / "out" / "brief.md"
            brief.parent.mkdir(parents=True, exist_ok=True)
            brief.write_text("brief", encoding="utf-8")

            def prompt_yes():
                hook._guarded_decide({
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "s1", "cwd": tmp,
                    "prompt": "Yes, go ahead"})

            prompt_yes()
            self.assertEqual(run_tool.main([
                "record", "provisional-acceptance", "--dir", tmp,
                "--by", "Hassan",
                "--approval-text", "Yes, go ahead"]), 0)
            self.assertEqual(run_tool.main([
                "record", "picker", "--dir", tmp,
                "--decision", "brief-signoff",
                "--title", "Sign off brief?",
                "--status-line", "provisional: no image tool",
                "--option",
                "Approve brief|draw next|recommended,approve",
                "--option", "Stop|revise brief|"]), 0)
            # The first yes is consumed: same text, no new witness.
            self.assertEqual(run_tool.main([
                "record", "brief-signoff", "--dir", tmp,
                "--by", "Hassan",
                "--approval-text", "Yes, go ahead"]), 1)
            # A fresh yes at a new timestamp is a new witness.
            prompt_yes()
            self.assertEqual(run_tool.main([
                "record", "brief-signoff", "--dir", tmp,
                "--by", "Hassan",
                "--approval-text", "Yes, go ahead"]), 0)

    def test_record_selection_and_depth_kinds(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, ALL)
            events = fixture.full_events()
            keep = [fixture.find(events, "preflight"),
                    fixture.find(events, "visual_pick_sheet",
                                 decision="select-finalist")]
            write_ledger(tmp, fixture.restamp(keep))
            self.assertEqual(run_tool.main([
                "record", "picker", "--dir", tmp,
                "--decision", "select-finalist",
                "--title", "Pick finalist",
                "--status-line", "full run",
                "--image-fallback-reason", "sheet shown in chat",
                "--option", "A - ribbon|clear small|recommended",
                "--option", "B - arc|softer|"]), 0)
            hook._guarded_decide({
                "hook_event_name": "PostToolUse",
                "tool_name": "AskUserQuestion",
                "session_id": "s1", "cwd": tmp,
                "tool_input": {"questions": [{
                    "question": "Pick finalist",
                    "options": [{"label": "A - ribbon"},
                                {"label": "B - arc"}]}]},
                "tool_response": {"answers": {
                    "Pick finalist": "B - arc"}}})
            # Approval binds the tapped option: A was not tapped.
            self.assertEqual(run_tool.main([
                "record", "selection", "--dir", tmp,
                "--by", "Hassan", "--candidate", "A",
                "--approval-text", "A - ribbon"]), 1)
            self.assertEqual(run_tool.main([
                "record", "selection", "--dir", tmp,
                "--by", "Hassan", "--candidate", "B",
                "--approval-text", "B - arc"]), 0)
            selection = self._rows(tmp)[-1]
            self.assertEqual(selection["kind"], "selection")
            self.assertEqual(selection["candidate"], "B")
            self.assertEqual(selection["selected_by"], "Hassan")
            self.assertEqual(selection["approval"]["source"],
                             "picker_tap")
            # Depth kinds: ladder, disclosure, permission.
            self.assertEqual(run_tool.main([
                "record", "generation-depth", "--dir", tmp,
                "--depth", "5", "--idea-quality", "weak"]), 1)
            self.assertEqual(run_tool.main([
                "record", "generation-depth", "--dir", tmp,
                "--depth", "4", "--idea-quality", "weak"]), 0)
            self.assertEqual(run_tool.main([
                "record", "generation-depth", "--dir", tmp,
                "--depth", "8", "--idea-quality", "none_good"]), 0)
            self.assertEqual(run_tool.main([
                "record", "depth-disclosure", "--dir", tmp,
                "--by", "Hassan"]), 0)
            self.assertEqual(run_tool.main([
                "record", "picker", "--dir", tmp,
                "--decision", "beyond-depth-8",
                "--title", "Go beyond depth 8?",
                "--status-line", "no good ideas at depth 8",
                "--option",
                "Approve deeper|more search|recommended,approve",
                "--option", "Stop|pick from depth 8|"]), 0)
            hook._guarded_decide({
                "hook_event_name": "UserPromptSubmit",
                "session_id": "s1", "cwd": tmp,
                "prompt": "Yes, go deeper"})
            self.assertEqual(run_tool.main([
                "record", "depth-permission", "--dir", tmp,
                "--by", "Hassan",
                "--approval-text", "Yes, go deeper"]), 0)
            permission = self._rows(tmp)[-1]
            self.assertEqual(permission["kind"], "depth_permission")
            self.assertEqual(permission["scope_tokens"],
                             ["beyond_depth_8"])
            self.assertEqual(run_tool.main([
                "record", "generation-depth", "--dir", tmp,
                "--depth", "12", "--idea-quality", "good"]), 0)

    def test_export_judge_any_stage_mode_read_only(self):
        for stage in ("brief", "research", "rooms", "judges",
                      "logo-brief", "logo-drawing", "logo-checks",
                      "logo-pick", "deliver", "done"):
            with tempfile.TemporaryDirectory() as tmp:
                run_tool.start(tmp, dict(ALL, image=False))
                state_path = (pathlib.Path(tmp) / ".branding-run"
                              / "state.json")
                state = json.loads(state_path.read_text(
                    encoding="utf-8"))
                state["stage"] = stage
                state_path.write_text(json.dumps(state),
                                      encoding="utf-8")
                before_state = state_path.read_bytes()
                before_ledger = (pathlib.Path(tmp) / "run.jsonl"
                                 ).read_bytes()
                manifest_path, problems = run_tool.export(
                    str(state_path), judge=True)
                self.assertEqual(problems, [], (stage, problems))
                manifest = json.loads(pathlib.Path(manifest_path)
                                      .read_text(encoding="utf-8"))
                self.assertTrue(manifest["judge"])
                self.assertFalse(manifest["delivery"])
                self.assertTrue(manifest["problems"], stage)
                dest = pathlib.Path(manifest_path).parent
                self.assertIn("NOT DELIVERY",
                              (dest / "NOT-DELIVERY.txt").read_text(
                                  encoding="utf-8"))
                self.assertEqual(state_path.read_bytes(), before_state)
                self.assertEqual(
                    (pathlib.Path(tmp) / "run.jsonl").read_bytes(),
                    before_ledger)
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, {}, mode="sketch")
            state_path = str(pathlib.Path(tmp) / ".branding-run"
                             / "state.json")
            manifest_path, problems = run_tool.export(
                state_path, judge=True)
            self.assertEqual(problems, [], problems)
            manifest = json.loads(pathlib.Path(manifest_path)
                                  .read_text(encoding="utf-8"))
            self.assertEqual(manifest["mode"], "sketch")
            self.assertTrue(manifest["problems"])


class ExportTest(unittest.TestCase):
    """run.py export: code-owned copy, manifest, refusals."""

    def _deliver_run(self, tmp, mode="full"):
        caps = dict(ALL) if mode == "full" else dict(ALL, image=False)
        run_tool.start(tmp, caps)
        events = fixture.full_events()
        receipt_at = next(i for i, e in enumerate(events)
                          if e["kind"] == "present_receipt")
        prefix = "\n".join(json.dumps(e)
                           for e in events[:receipt_at])
        body = json.loads(pathlib.Path(
            events[receipt_at]["artifact"]["path"])
            .read_text(encoding="utf-8"))
        body["evidence_log_sha256"] = hashlib.sha256(
            prefix.encode()).hexdigest()
        receipt_path = pathlib.Path(tmp) / "receipt.json"
        receipt_path.write_text(json.dumps(body), encoding="utf-8")
        events[receipt_at]["artifact"] = {
            "path": str(receipt_path),
            "sha256": hashlib.sha256(
                receipt_path.read_bytes()).hexdigest()}
        write_ledger(tmp, fixture.restamp(events))
        out = pathlib.Path(tmp) / "out"
        for name in ("brief.md", "research.md", "logo-brief.md",
                     "checks.md", "sheet.md", "report.md"):
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            (out / name).write_text(name, encoding="utf-8")
        for folder, count in (("rooms", 3), ("judges", 2),
                              ("candidates", 3)):
            (out / folder).mkdir(parents=True, exist_ok=True)
            for index in range(count):
                (out / folder / f"{index}.md").write_text(
                    "x", encoding="utf-8")
        state_path = pathlib.Path(tmp) / ".branding-run" / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["stage"] = "deliver"
        state["mode"] = mode
        state_path.write_text(json.dumps(state), encoding="utf-8")
        return str(state_path)

    def test_windows_line_ends_after_the_receipt_are_not_an_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "run.jsonl"
            for before in (b'{"a": 1}\r\n{"b": 2}', b'{"a": 1}\r\n'):
                evidence = hashlib.sha256(before).hexdigest()
                path.write_bytes(before + b'\r\n{"c": 3}\r\n')
                self.assertTrue(run_tool._ledger_prefix_matches(
                    str(path), evidence))
                path.write_bytes(b'{"x": 1}\r\n{"c": 3}\r\n')
                self.assertFalse(run_tool._ledger_prefix_matches(
                    str(path), evidence))

    def test_export_copies_with_manifest_and_preserves_old(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_path = self._deliver_run(tmp)
            manifest_path, problems = run_tool.export(state_path)
            self.assertEqual(problems, [], problems)
            manifest = json.loads(pathlib.Path(manifest_path)
                                  .read_text(encoding="utf-8"))
            dest = pathlib.Path(manifest_path).parent
            self.assertTrue((dest / "brief.md").is_file())
            self.assertTrue((dest / "ledger.jsonl").is_file())
            self.assertTrue((dest / "receipt.json").is_file())
            self.assertNotIn(tmp, (dest / "state.json")
                             .read_text(encoding="utf-8"))
            for entry in manifest["files"]:
                data = (dest / entry["export_rel"]).read_bytes()
                self.assertEqual(
                    entry["sha256"],
                    hashlib.sha256(data).hexdigest())
            second, problems = run_tool.export(state_path)
            self.assertEqual(problems, [], problems)
            self.assertNotEqual(second, manifest_path)
            self.assertTrue(pathlib.Path(manifest_path).is_file())

    def test_export_refuses_blocked_sketch_missing_and_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_path = self._deliver_run(tmp)
            state = json.loads(pathlib.Path(state_path)
                               .read_text(encoding="utf-8"))
            state["stage"] = "logo-checks"
            pathlib.Path(state_path).write_text(
                json.dumps(state), encoding="utf-8")
            manifest, problems = run_tool.export(state_path)
            self.assertIsNone(manifest)
            self.assertTrue(any("deliver" in p for p in problems))
            self.assertFalse((pathlib.Path(tmp) / "export").exists())
        with tempfile.TemporaryDirectory() as tmp:
            run_tool.start(tmp, {}, mode="sketch")
            state_path = str(pathlib.Path(tmp) / ".branding-run"
                             / "state.json")
            manifest, problems = run_tool.export(state_path)
            self.assertIsNone(manifest)
            self.assertTrue(any("sketch" in p for p in problems))
        with tempfile.TemporaryDirectory() as tmp:
            state_path = self._deliver_run(tmp, mode="concept")
            kit = pathlib.Path(tmp) / "out" / "kit"
            kit.mkdir(parents=True)
            (kit / "tokens.json").write_text("{}", encoding="utf-8")
            manifest, problems = run_tool.export(state_path)
            self.assertIsNone(manifest)
            self.assertTrue(any("kit" in p for p in problems),
                            problems)
        with tempfile.TemporaryDirectory() as tmp:
            state_path = self._deliver_run(tmp)
            (pathlib.Path(tmp) / "out" / "report.md").unlink()
            manifest, problems = run_tool.export(state_path)
            self.assertIsNone(manifest)
            self.assertTrue(any("report" in p for p in problems))

    def test_export_refuses_edited_ledger_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_path = self._deliver_run(tmp)
            ledger = pathlib.Path(tmp) / "run.jsonl"
            lines = ledger.read_text(encoding="utf-8").splitlines()
            lines[0] = lines[0].replace("spec_attestation",
                                        "spec_attestation_x")
            ledger.write_text("\n".join(lines), encoding="utf-8")
            manifest, problems = run_tool.export(state_path)
            self.assertIsNone(manifest)
            self.assertTrue(problems)



if __name__ == "__main__":
    unittest.main()
