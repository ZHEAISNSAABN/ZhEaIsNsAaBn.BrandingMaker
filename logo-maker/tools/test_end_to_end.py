"""One whole run through run.py and the real hook script (v0.33).

Taps only, hooks claimed, from start to done. The judge export must
be sendable at every stage and denied after an edit.
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
# sibling tool import after sys.path setup
import approval  # noqa: E402
# sibling tool import after sys.path setup
import judge_export  # noqa: E402
# sibling fixture import after sys.path setup
import test_gate_validator as fixture  # noqa: E402

FENCE = "\x60" * 3
TOOLS = pathlib.Path(__file__).resolve().parent
HOOK = TOOLS.parent / "hooks" / "run_hook.sh"
RECORDED = {"brief_signoff", "selection", "generation_depth",
            "decision_picker"}
BRIEF = ["Approve brief|draw next|recommended,approve",
         "Change it|revise|"]
FINALISTS = ["A - ribbon|distinct|recommended", "B - arch|safe|"]


class Session:
    """A host: runs run.py, fires hooks, writes the ledger."""

    def __init__(self, folder):
        self.root = pathlib.Path(folder)
        self.session_id = uuid.uuid4().hex

    def run(self, *arguments):
        result = subprocess.run(
            [sys.executable, str(TOOLS / "run.py"), *arguments],
            cwd=self.root, capture_output=True, text=True,
            check=False)
        return result.returncode, result.stdout + result.stderr

    def hook(self, event, **payload):
        body = dict(payload, hook_event_name=event,
                    session_id=self.session_id, cwd=str(self.root))
        read = payload.get("tool_name") in ("Read", "Grep", "Glob")
        result = subprocess.run(
            ["sh", str(HOOK), *(["read"] if read else [])],
            cwd=self.root, input=json.dumps(body), check=True,
            capture_output=True, text=True)
        found = re.search(r'"permissionDecision": "(\w+)"',
                          result.stdout)
        return found.group(1) if found else "allow", result.stdout

    def send(self, path):
        return self.hook("PreToolUse", tool_name="SendUserFile",
                         tool_input={"files": [str(path)]})[0]

    def state(self):
        return json.loads((self.root / ".branding-run/state.json")
                          .read_text(encoding="utf-8"))

    def events(self):
        return [json.loads(line) for line in
                (self.root / "run.jsonl").read_text(
                    encoding="utf-8").splitlines()]

    def append(self, event):
        events = self.events()
        event = {key: value for key, value in event.items()
                 if key not in ("hash", "ts", "seq")}
        event["seq"] = len(events) + 1
        event["ts"] = datetime.datetime.now(
            datetime.timezone.utc).isoformat()
        events.append(event)
        fixture._bind_pass(events, len(events) - 1)
        prev = events[-2]["hash"] if len(events) > 1 else ""
        event["hash"] = fixture.event_hash(event, prev)
        with open(self.root / "run.jsonl", "a",
                  encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")

    def record_picker(self, decision, title, options):
        flags = [part for option in options
                 for part in ("--option", option)]
        return self.run("record", "picker", "--decision", decision,
                        "--title", title, "--status-line",
                        "full run", *flags)

    def tap(self, title, options, label):
        shown = {"questions": [{"question": title, "options": [
            {"label": option.split("|")[0]} for option in options]}]}
        before = self.hook("PreToolUse", tool_input=shown,
                           tool_name="AskUserQuestion")
        self.hook("PostToolUse", tool_input=shown,
                  tool_name="AskUserQuestion",
                  tool_response={"answers": {title: label}})
        return before


def stage_files(session, stage):
    out = session.root / "out"
    names = {"brief": ["brief.md"], "research": ["research.md"],
             "rooms": [f"rooms/{i}.md" for i in range(3)],
             "judges": [f"judges/{i}.md" for i in range(2)],
             "logo-brief": ["logo-brief.md"],
             "logo-drawing": [f"candidates/{i}.svg"
                              for i in range(3)],
             "logo-checks": ["checks.md"], "logo-pick": ["sheet.md"],
             "deliver": ["report.md"]}[stage]
    for name in names:
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(f"<svg id='{name}'/>\n",
                                encoding="utf-8")


class EndToEndTest(unittest.TestCase):
    maxDiff = None

    def _ok(self, result):
        self.assertEqual(result[0], 0, result[1])

    def _judge(self, session, stage):
        """Export, send, then prove an edited copy is refused."""
        code, text = session.run("export", "--judge")
        self.assertEqual(code, 0, text)
        path = pathlib.Path(re.search(
            r"Send this file to the user: (.+)", text).group(1))
        self.assertEqual(path.name, "judge-export.md")
        self.assertEqual(session.send(path), "allow", stage)
        text = path.read_text(encoding="utf-8")
        path.write_text("edited after export", encoding="utf-8")
        if stage not in ("logo-pick", "deliver", "done"):
            self.assertEqual(session.send(path), "deny", stage)
        return text

    def _feed(self, session, rows, kind, **match):
        """Append fixture events up to and including one event."""
        while rows:
            event = rows.pop(0)
            if event["kind"] not in RECORDED \
                    or event.get("decision") == "direction":
                session.append(event)
            if event["kind"] == kind and all(
                    event.get(k) == v for k, v in match.items()):
                return
        self.fail(f"fixture has no {kind} {match}")

    def _submit(self, session, stage):
        self.assertEqual(session.state()["stage"], stage)
        stage_files(session, stage)
        self._judge(session, stage)
        self._ok(session.run("submit"))

    def test_taps_only_run_from_start_to_done(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Session(folder)
            self._ok(session.run(
                "start", "--search", "--browser", "--agents",
                "--image", "--human", "--mode", "full"))
            rows = fixture.full_events()
            stage_files(session, "brief")

            self._feed(session, rows, "validator_run", through="G2")
            title = "Is this brief right?"
            self._ok(session.record_picker("brief-signoff", title,
                                           BRIEF))
            shown = session.tap(title, BRIEF, "Approve brief")
            self.assertEqual(shown[0], "allow", shown[1])
            self._ok(session.run(
                "record", "brief-signoff", "--by", "Hassan",
                "--approval-text", "Approve brief"))
            self._submit(session, "brief")

            self._feed(session, rows, "validator_run", through="G3")
            self._submit(session, "research")
            self._ok(session.run("record", "generation-depth",
                                 "--depth", "4",
                                 "--idea-quality", "good"))
            self._feed(session, rows, "validator_run", through="G4")
            self._submit(session, "rooms")
            self._feed(session, rows, "validator_run", through="G5")
            self._submit(session, "judges")
            self._submit(session, "logo-brief")
            self._submit(session, "logo-drawing")
            self._feed(session, rows, "checker", name="construction")
            self._submit(session, "logo-checks")

            self._feed(session, rows, "present_receipt")
            title = "Which logo do you pick?"
            self._ok(session.record_picker("select-finalist", title,
                                           FINALISTS))
            shown = session.tap(title, FINALISTS,
                                "A - ribbon (Recommended)")
            self.assertEqual(shown[0], "allow", shown[1])
            code, text = session.run(
                "record", "selection", "--by", "Hassan",
                "--candidate", "B", "--approval-text", "B - arch")
            self.assertEqual(code, 1, text)
            self._ok(session.run(
                "record", "selection", "--by", "Hassan",
                "--candidate", "A", "--approval-text", "A - ribbon"))
            self._submit(session, "logo-pick")
            self._feed(session, rows, "package")
            self._submit(session, "deliver")
            self.assertEqual(session.state()["stage"], "done")

            text = self._judge(session, "done")
            self.assertIn("**Full run**: PASS", text)
            self.assertIn("Hash chain: intact", text)


class JudgeFileTest(unittest.TestCase):
    def _sketch(self, folder):
        session = Session(folder)
        code, text = session.run("start", "--mode", "sketch")
        self.assertEqual(code, 0, text)
        return session

    def _export(self, session):
        code, text = session.run("export", "--judge")
        self.assertEqual(code, 0, text)
        return [pathlib.Path(path) for path in re.findall(
            r"Send this file to the user: (.+)", text)]

    def test_sketch_and_stopped_runs_export_one_file(self):
        with tempfile.TemporaryDirectory() as folder:
            session = self._sketch(folder)
            sketches = session.root / "out" / "sketches"
            sketches.mkdir(parents=True)
            drawing = "<svg><path d='M0 0'/></svg>\n"
            (sketches / "a.svg").write_text(drawing)
            before = (session.root / ".branding-run/state.json"
                      ).read_bytes()
            [path] = self._export(session)
            self.assertEqual((session.root / ".branding-run/state.json"
                              ).read_bytes(), before)
            text = path.read_text(encoding="utf-8")
            self.assertIn("NOT A DELIVERY", text)
            self.assertIn(drawing, text)
            self.assertIn("export missing out/brief.md", text)
            self.assertEqual(session.send(path), "allow")
            self.assertEqual(
                session.send(path.parent / "state.json"), "deny")
            self.assertEqual(session.run("stop")[0], 0)
            self.assertEqual(len(self._export(session)), 1)

    def test_missing_and_changed_files_are_listed_keys_are_not(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Session(folder)
            session.run("start")
            outside = str(TOOLS / "present.py")
            for name in ("kept.md", "changed.md", "api-secret.md"):
                (session.root / name).write_text("body of " + name)
            secret = (session.root / ".branding-run/prompt-secret"
                      ).read_text().strip()
            session.append({"kind": "note", "files": [
                {"path": name, "sha256": fixture.SHA}
                for name in ("changed.md", "api-secret.md",
                             "gone.md", ".branding-run/prompt-secret",
                             outside)]})
            [path] = self._export(session)
            text = path.read_text(encoding="utf-8")
            self.assertIn("CHANGED: changed.md", text)
            self.assertIn("body of changed.md", text)
            self.assertIn("MISSING: gone.md", text)
            self.assertIn("NOT SHOWN: " + outside, text)
            self.assertNotIn("body of api-secret.md", text)
            self.assertNotIn(secret, text)

    def test_big_run_splits_into_parts_and_loses_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            session = self._sketch(folder)
            sketches = session.root / "out" / "sketches"
            sketches.mkdir(parents=True)
            body = "<svg>" + "".join(
                f"<g id='n{i}'/>" for i in range(60000)) + "</svg>"
            (sketches / "big.svg").write_text(body)
            paths = self._export(session)
            self.assertGreater(len(paths), 1)
            joined = "".join(p.read_text(encoding="utf-8")
                             for p in paths)
            pieces = re.findall(r"original file back\.\n\n" + FENCE
                                + r"xml\n(.*?)\n" + FENCE + r"\n",
                                joined, re.S)
            self.assertEqual("".join(pieces), body)
            for path in paths:
                self.assertIn("NOT A DELIVERY",
                              path.read_text(encoding="utf-8"))
                self.assertLess(path.stat().st_size, 400_000)
                self.assertEqual(session.send(path), "allow")

    def test_file_on_another_windows_drive_is_not_a_crash(self):
        with mock.patch.object(judge_export.os.path, "relpath",
                               side_effect=ValueError("drives")):
            self.assertFalse(judge_export.is_exportable(
                str(TOOLS), str(TOOLS / "run.py")))
            self.assertEqual(
                judge_export.relative_to(str(TOOLS), "D:/x"),
                str(TOOLS))

    def test_code_fence_survives_backticks_in_a_file(self):
        text = judge_export._code(FENCE + "\nx", "md")
        self.assertTrue(text.startswith(FENCE + "\x60md\n"), text)


class ApprovalRuleTest(unittest.TestCase):
    def test_only_a_whole_plain_yes_counts(self):
        for text in ("yes", "Yes, go ahead.", "ok thanks", "تمام",
                     "أيوه، كمل", "Accept provisional, go ahead",
                     "looks good", "\U0001f44d"):
            self.assertTrue(approval.is_plain_yes(text), text)
        for text in ("ok but change the name first", "no",
                     "yes?", "yes if it is cheap", "not yet", "",
                     "approve nothing", "thanks", "ماشي بس غير الاسم"):
            self.assertFalse(approval.is_plain_yes(text), text)

    def _run(self, folder, options):
        session = Session(folder)
        session.run("start")
        caps = dict(fixture.full_events()[1]["capabilities"],
                    ai_hero=False)
        session.append({"kind": "preflight", "capabilities": caps})
        title = "Go on without images?"
        self.assertEqual(session.record_picker(
            "provisional-acceptance", title, options)[0], 0)
        return session, title

    def _accept(self, session, text):
        return session.run("record", "provisional-acceptance", "--by",
                           "Hassan", "--approval-text", text)[0]

    def test_tap_on_another_question_never_approves(self):
        options = ["Yes|concept|recommended,approve", "No|wait|"]
        with tempfile.TemporaryDirectory() as folder:
            session, title = self._run(folder, options)
            session.tap("Do you like dark mode?", options, "Yes")
            self.assertEqual(self._accept(session, "Yes"), 1)
            session.tap(title, options, "Yes")
            self.assertEqual(self._accept(session, "Yes"), 0)

    def test_approve_label_may_contain_no(self):
        options = ["Accept provisional - no kit|c|recommended,approve",
                   "Change it|wait|"]
        with tempfile.TemporaryDirectory() as folder:
            session, title = self._run(folder, options)
            session.tap(title, options, "Accept provisional - no kit")
            self.assertEqual(self._accept(
                session, "Accept provisional - no kit"), 0)

    def test_last_tap_wins_and_a_late_yes_is_not_the_answer(self):
        options = ["Approve|concept|recommended,approve",
                   "Change it|wait|"]
        with tempfile.TemporaryDirectory() as folder:
            session, title = self._run(folder, options)
            session.tap(title, options, "Approve")
            session.tap(title, options, "Change it")
            self.assertEqual(self._accept(session, "Approve"), 1)
        with tempfile.TemporaryDirectory() as folder:
            session, _title = self._run(folder, options)
            session.hook("UserPromptSubmit",
                         prompt="ok but change the name first")
            self.assertEqual(self._accept(
                session, "ok but change the name first"), 1)
            session.hook("UserPromptSubmit", prompt="yes")
            self.assertEqual(self._accept(session, "yes"), 1)

    def test_approval_picker_needs_one_marked_yes_option(self):
        with tempfile.TemporaryDirectory() as folder:
            session, _title = self._run(folder, [
                "Approve|a|recommended,approve", "Stop|b|"])
            for options in (["Approve|a|recommended", "Stop|b|"],
                            ["Approve|a|recommended", "Stop|b|approve"],
                            ["A|a|recommended,maybe", "Stop|b|"]):
                self.assertEqual(session.record_picker(
                    "brief-signoff", "Right?", options)[0], 1, options)


if __name__ == "__main__":
    unittest.main()
