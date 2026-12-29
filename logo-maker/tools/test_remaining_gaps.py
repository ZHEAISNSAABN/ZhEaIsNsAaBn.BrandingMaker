"""v0.34: sketch approval, run history, sealed rooms, early
drawings, stopped-run delivery. All through the real hook script."""
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
# sibling fixture import after sys.path setup
import test_end_to_end as host  # noqa: E402

QUESTION = "Approve this brief?"
OPTIONS = ["Approve brief", "Change it"]
SVG = "<" + "svg/>"


class GapCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.session = host.Session(temporary.name)
        self.out = self.session.root / "out"

    def write(self, name, text="text\n"):
        path = self.out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def start(self, mode="sketch"):
        code, text = self.session.run("start", "--mode", mode)
        self.assertEqual(code, 0, text)
        self.write("brief.md")
        return text

    def tool(self, name, agent="", **tool_input):
        extra = {"agent_id": agent} if agent else {}
        return self.session.hook("PreToolUse", tool_name=name,
                                 tool_input=tool_input, **extra)[0]

    def submit(self, words):
        self.tool("Bash", command="python3 run.py submit")
        return self.session.run("submit", "--approved", words)


class SketchApprovalTest(GapCase):
    def test_invented_approval_is_refused_when_the_hook_runs(self):
        self.start()
        self.session.hook("UserPromptSubmit", prompt="no, change it")
        self.assertEqual(self.submit("yes")[0], 1)
        self.assertEqual(self.submit("Approve brief")[0], 1)
        self.assertEqual(self.session.state()["stage"], "brief")

    def test_tap_and_typed_yes_approve(self):
        self.start()
        self.session.tap(QUESTION, OPTIONS, "Approve brief")
        code, text = self.submit("Approve brief")
        self.assertEqual(code, 0, text)
        self.assertEqual(
            self.session.state()["brief_approval_source"],
            "picker_tap")
        self.assertIn("the user tapped it",
                      self.session.run("report")[1])

    def test_yes_before_the_last_brief_edit_does_not_count(self):
        self.start()
        self.session.hook("UserPromptSubmit", prompt="yes")
        self.write("brief.md", "a different brief\n")
        self.assertEqual(self.submit("yes")[0], 1)
        self.session.hook("UserPromptSubmit", prompt="yes")
        self.assertEqual(self.submit("yes")[0], 0)

    def test_host_without_hooks_is_labelled(self):
        self.start()
        self.assertEqual(self.session.run(
            "submit", "--approved", "yes but bigger")[0], 1)
        self.assertEqual(self.session.run(
            "submit", "--approved", "yes")[0], 0)
        self.assertIn("not witnessed", self.session.run("report")[1])


class RunHistoryTest(GapCase):
    def test_restart_keeps_and_names_the_stopped_run(self):
        self.start("concept")
        first = self.session.state()
        self.write("brief.md", "the first brief\n")
        self.session.run("stop", "--reason", "blocked at G0")
        text = self.start("sketch")
        self.assertIn("concept mode, stopped at stage brief", text)
        self.assertIn("did not pass", text)
        kept = self.session.root / ".branding-run" / "history" \
            / first["run_id"]
        self.assertEqual((kept / "out" / "brief.md").read_text(),
                         "the first brief\n")
        old = json.loads((kept / "state.json").read_text())
        self.assertEqual(old["history"][-1]["event"], "stop")
        self.assertTrue((kept / "prompt-secret").is_file())
        for command in (["report"], ["export", "--judge"]):
            code, text = self.session.run(*command)
            self.assertEqual(code, 0, text)
        shown = next(self.session.root.glob(
            "export/*/judge-export.md")).read_text(encoding="utf-8")
        self.assertIn("blocked at G0", shown)
        self.session.run("stop")
        self.start("sketch")
        self.assertEqual(
            len(self.session.state()["previous_runs"]), 2)


class SealedRoomsTest(GapCase):
    def _at(self, stage):
        self.start("concept")
        path = self.session.root / ".branding-run" / "state.json"
        state = json.loads(path.read_text())
        state["stage"] = stage
        path.write_text(json.dumps(state))

    def test_a_room_reads_only_its_own_file(self):
        self._at("rooms")
        mine = str(self.out / "rooms" / "a.md")
        self.assertEqual(self.tool("Write", "room-a", file_path=mine,
                                   content="x"), "allow")
        self.write("rooms/a.md")
        self.assertEqual(
            self.tool("Read", "room-a", file_path=mine), "allow")
        for name, given in (
                ("Read", {"file_path": mine}),
                ("Write", {"file_path": mine, "content": "x"}),
                ("Bash", {"command": "cat out/rooms/a.md"}),
                ("Bash", {"command": "cat out/rooms/*"}),
                ("Bash", {"command": "cd out/rooms && cat a.md"}),
                ("Grep", {"pattern": "x"}),
                ("Grep", {"pattern": "x", "path": "out"}),
                ("Glob", {"pattern": "out/rooms/*"})):
            self.assertEqual(self.tool(name, "room-b", **given),
                             "deny", (name, given))
        for name, given in (
                ("Bash", {"command": "mkdir -p out/rooms"}),
                ("Bash", {"command": "echo x > out/rooms/b.md"}),
                ("Read", {"file_path": str(self.out / "brief.md")}),
                ("Grep", {"pattern": "x", "path": "out/brief.md"})):
            self.assertEqual(self.tool(name, "room-b", **given),
                             "allow", (name, given))
        self.assertEqual(self.tool("Read", file_path=mine), "allow")

    def test_judges_stay_sealed_until_delivery(self):
        self._at("logo-checks")
        verdict = str(self.write("judges/a.md"))
        self.assertEqual(self.tool("Read", "judge-b",
                                   file_path=verdict), "deny")
        self.write("rooms/a.md")
        self.assertEqual(self.tool(
            "Read", "judge-b",
            file_path=str(self.out / "rooms" / "a.md")), "allow")
        self.session.run("stop")
        self.assertEqual(self.tool("Read", "judge-b",
                                   file_path=verdict), "allow")


class EarlyDrawingTest(GapCase):
    def test_script_that_draws_is_denied_before_the_brief(self):
        self.start()
        root = self.session.root
        (root / "draw.py").write_text("print('" + SVG + "')")
        (root / "count.py").write_text("print(1)")
        self.assertEqual(self.tool(
            "Bash", command="python3 draw.py"), "deny")
        self.assertEqual(self.tool(
            "Bash", command="python3 count.py"), "allow")
        self.assertEqual(self.tool(
            "Bash", command=f"python3 {host.TOOLS / 'present.py'}"),
            "allow")

    def test_hidden_drawing_blocks_the_brief_approval(self):
        self.write("old.svg", SVG)
        self.start()
        early = self.write("sketches/a.svg", SVG)
        code, text = self.session.run("submit", "--approved", "yes")
        self.assertEqual(code, 1)
        self.assertIn("a.svg", text)
        self.assertNotIn("old.svg", text)
        early.unlink()
        self.assertEqual(self.session.run(
            "submit", "--approved", "yes")[0], 0)


class StoppedDeliveryTest(GapCase):
    def test_file_from_a_stopped_run_asks_first(self):
        self.start("concept")
        path = self.write("draft-set/logo.svg", SVG)
        self.session.run("stop")
        decision, shown = self.session.hook(
            "PreToolUse", tool_name="SendUserFile",
            tool_input={"files": [str(path)]})
        self.assertEqual(decision, "ask")
        self.assertIn("stopped at stage brief", shown)
        self.assertEqual(self.session.send(
            self.session.root / "notes.md"), "allow")


class ReadHookTest(GapCase):
    def test_read_hook_is_wired_and_silent_without_a_run(self):
        rules = json.loads((host.HOOK.parents[2] / "hooks"
                            / "hooks.json").read_text())["hooks"]
        entry = rules["PreToolUse"][1]
        self.assertIn("Read", entry["matcher"])
        self.assertTrue(
            entry["hooks"][0]["command"].endswith(" read"))
        self.assertEqual(self.tool("Read", "x", file_path="a"),
                         "allow")


del GapCase

if __name__ == "__main__":
    unittest.main()
