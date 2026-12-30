"""A whole job through the command line and the real hook script."""
from __future__ import annotations

import json
import subprocess
import unittest
import zipfile
from unittest import mock

import support
from logostudio import looking, rooms
from PIL import Image

HOOK = support.HERE.parent / "hooks" / "run_hook.sh"
BRIEF = """## Name
Naseem
## What it does
Cools homes in Cairo quietly and well.
## Who it is for
Families in first flats
## Should feel
calm local exact
## Must avoid
- snowflakes and swooshes
## Letters
Latin: Naseem
## Where it appears
Scene: shop
app icon and vans
"""
RESEARCH = """## Competitors
- One: https://one.example a leaf [text]
- Two (https://two.example/ac) a drop [text]
- Three: http://three.example/ a flake [text]
## Repeated ideas to avoid
snowflakes, sun pairs, three air lines
Never draw: snowflake, sun, swoosh
## What we learned
They all sell cold. Nobody sells calm air, so this one should show rest.
## Limits
Pictures: this test has no web, so no logo of a competitor could be opened.
"""
WORDS = """## Words
Parts: {parts}
Moments: """ + ", ".join(f"moment{n}*" for n in range(10)) + """
## Rooms
A: moon meets window
Things A: moon*, window*, curtain*, star*, bed*, lamp*
B: wind meets sleep
Things B: pillow*, cloud*, flag*, kite*, blanket*, feather*
C: a character that rests
Things C: cat*, owl*, camel*, hammock*, tent*, palm tree*
D: open, the idea nobody expects
"""
WORDS = WORDS.format(parts=", ".join(f"part{n}" for n in range(30)))
IDEAS = """from logostudio import *
def cells(n):
    bits = n * 40503 >> 3 & 0xFFFF  # far apart, but the same every time
    return join(*(rect(k % 4 * 100, k // 4 * 100, 100, 100)
                  for k in range(16) if k in (0, 15) or bits >> k & 1))
IDEAS = {f"{n:02d} idea": Art().add(cells(n)) for n in range(1, 41)}
"""
SIX = IDEAS.replace("IDEAS = {", "SIX = {").replace("range(1, 41)", "range(1, 7)")
SHAPES = {"A": "circle(500, 500, 400) - circle(660, 420, 330)", "B": "circle(500, 500, 400) - circle(140, 420, 330)",
          "C": "ring(500, 500, 400, 250)", "D": "rect(100, 100, 800, 800) - circle(500, 500, 250)"}
MARK = """from logostudio import *
IDEA = "A round mark with one side opened by air"
UNIT = 80
shape = ({shape}) | rect(470 - {x}, 850, 60 + 2 * {x}, 90)
MEANT = {{"weight": "the solid moon is the idea itself"}}
symbol = Art().add(shape, "{ink}")
word = text("Naseem", {font!r}, 300, 600)
place = 2 * UNIT + shape.width + word.width / 2
primary = Art().put(symbol).add(word.at(place, 400), "{ink}", lettering=True)
LOGO = {{"primary": primary, "symbol": symbol, "small": symbol}}
"""
ALONE = "LOGO = {'symbol': symbol}\n"
NOTES = """Name: Sleeping moon
Phone: a moon with a window cut in it
First: a moon
Second: an open window
Strangers: moon, calm, night, rest, home
Wrong: could be read as a biscuit with a bite
Nearest: other night apps use a thin crescent
Weak: the window is hard to see at 16 pixels
Type: name + symbol, because nobody knows it yet
Layout: side by side, because it lives on vans
Avoid 1: no flake and no swoosh here
"""
CHOICE = """Show: A, B, C
Best: A, because a tired family sees rest before it sees a machine
Lookalike A: not searched, this test has no web
Lookalike B: not searched, this test has no web
Lookalike C: not searched, this test has no web
"""
SYSTEM = {"colours": [{"name": "Shade", "hex": "#0f4c4a", "role": "main"},
                      {"name": "Paper", "hex": "#ffffff", "role": "background"}],
          "fonts": [{"name": "Cairo", "role": "all text", "licence": "OFL"}],
          "rules": ["one", "two", "three"]}


class Job(support.InFolder):
    many = IDEAS

    def hook(self, **payload: object) -> str:
        result = subprocess.run(["sh", str(HOOK)], input=json.dumps(payload), text=True, cwd=self.root,
                                capture_output=True, check=True, encoding="utf-8")
        self.assertEqual(result.stderr, "")
        return result.stdout

    def write(self, name: str, body: str) -> None:
        path = self.root / "logo" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def passes(self, *arguments: str) -> str:
        code, said = self.run_studio(*arguments)
        self.assertEqual(code, 0, said)
        return said

    def blocked(self, reason: str, *arguments: str) -> None:
        code, said = self.run_studio(*arguments)
        self.assertEqual(code, 1, said)
        self.assertIn(reason, said)

    def tap(self, answer: str, *keep: str) -> None:
        question = json.loads(self.passes("ask", *keep).splitlines()[-1])
        text = question["questions"][0]["question"]
        self.hook(hook_event_name="PostToolUse", tool_name="AskUserQuestion", tool_input=question,
                  tool_response={"answers": {text: answer}})

    def to_words(self, brief: str = BRIEF) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", brief)
        self.tap("Yes, start")
        self.passes("next")
        self.search()
        self.write("research.md", RESEARCH)
        self.passes("next")

    def to_rooms(self) -> None:
        self.to_words()
        self.write("words.md", WORDS)
        self.passes("next")

    def mark(self, name: str, x: int, fixed: str = "", ink: str = "#111111", shape: str = "A",
             alone: bool = False) -> str:
        """Draw one version of a logo and look at it."""
        self.write("final.py" if name == "final" else f"rooms/{name}/mark.py",
                   MARK.format(shape=SHAPES[shape], x=x, ink=ink, font=support.FONT) + (ALONE if alone else ""))
        return self.passes("look", name, "--fixed", fixed)

    def room(self, name: str, looks: int = 2) -> None:
        """A finished room, with fewer looks than a real one needs."""
        folder = f"rooms/{name}"
        self.write(f"{folder}/ideas.py", self.many)
        self.passes("look", name, "ideas")
        self.write(f"{folder}/six.py", SIX)
        self.passes("look", name, "six")
        for x in range(looks):
            self.mark(name, x * 80, "moved the opening a little more" if x else "",
                      "#111111" if x < looks - 1 else "#0f4c4a", name, x < min(looks - 1, looking.BLACK_LOOKS))
        self.write(f"{folder}/notes.md", NOTES)

    def quick(self) -> None:
        """Fewer ideas and looks than a real room needs: only the numbers change."""
        self.many = IDEAS.replace("range(1, 41)", "range(1, 7)")
        for module, limit, value in ((rooms, "LEAST_SHAPES", 2), (rooms, "LEAST_IDEAS", 6),
                                     (looking, "BLACK_LOOKS", 1)):
            change = mock.patch.object(module, limit, value)
            change.start()
            self.addCleanup(change.stop)

    def to_pick(self) -> None:
        self.quick()
        self.to_rooms()
        for name in "ABC":
            self.room(name)
        self.passes("next")
        self.write("choice.md", CHOICE)


class FullRun(Job):
    def test_from_start_to_a_kit_that_opens(self) -> None:
        self.to_pick()
        self.tap("B. Sleeping moon")
        self.passes("next")
        self.passes("look", "final")
        self.blocked("look again", "next")
        self.mark("final", 6, "moved the opening to calm the balance", "#0f4c4a", "B")
        body = (self.root / "logo/final.py").read_text("utf-8")
        self.write("final.py", body + "LOGO['dark'] = symbol.painted('#ffffff')\n")
        self.passes("look", "final", "--fixed", "added a version for dark ground")
        self.tap("Yes, final")
        self.passes("next")
        self.write("system.json", json.dumps(SYSTEM))
        self.passes("next")
        self.assertIn("deny", self.hook(tool_name="SendUserFile", tool_input={
            "files": [str(self.root / "logo/naseem-logo-kit.zip")]}))
        self.passes("next")
        kit = self.root / "logo" / "kit"
        self.assertEqual(len(list(kit.rglob("*.svg"))), 12)
        self.assertIn('<h3>Dark</h3><div class="show dark">', (kit / "guide.html").read_text("utf-8"))
        self.assertTrue((kit / "pdf/naseem-primary.pdf").read_bytes().startswith(b"%PDF"))
        with Image.open(kit / "icons/favicon.ico") as icon:
            self.assertEqual(icon.info["sizes"], {(16, 16), (32, 32)})
        with zipfile.ZipFile(self.root / "logo/naseem-logo-kit.zip") as pack:
            self.assertIsNone(pack.testzip())
        self.assertEqual(self.hook(tool_name="SendUserFile", tool_input={
            "files": [str(self.root / "logo/naseem-logo-kit.zip")]}), "")
        self.passes("report")
        story = (self.root / "logo/report.md").read_text(encoding="utf-8")
        self.assertIn("Is this the final logo? -> Yes, final (tap seen by the hook)", story)
        self.assertIn("moved the opening to calm the balance", story)
        self.assertIn("Goal depth 4, reached 4 (reached)", story)
        self.blocked("finished", "next")


class Refusals(Job):
    def test_empty_brief_and_second_job(self) -> None:
        self.passes("start", "Naseem")
        self.blocked("What it does", "ask")
        self.blocked("already lives", "start", "Other")

    def test_no_answer_wrong_answer_and_typed_answer(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", BRIEF)
        self.blocked("ask the user first", "next")
        self.tap("I would like something else")  # free text is a comment
        self.blocked("no answer", "next")
        self.blocked("only the user's own tap", "next", "--said", "Yes, start")
        self.tap("Change it")
        self.blocked("change the work", "next")

    def test_tap_on_another_question_never_counts(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", BRIEF)
        self.passes("ask")
        self.hook(hook_event_name="PostToolUse", tool_name="AskUserQuestion", tool_input={"questions": [
            {"question": "Lunch?", "options": [{"label": "Yes, start"}, {"label": "Change it"}]}]},
            tool_response={"answers": {"Lunch?": "Yes, start"}})
        self.blocked("no answer", "next")

    def test_file_changed_after_the_question(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", BRIEF)
        self.tap("Yes, start")
        self.write("brief.md", BRIEF + "more\n")
        self.blocked("changed after the user saw it", "next")

    def test_without_a_hook_the_reply_is_marked_as_reported(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", BRIEF)
        self.passes("ask")
        self.blocked("must be one of", "next", "--said", "yes but change the name")
        self.passes("next", "--said", "yes, start")
        self.passes("report")
        self.assertIn("reported by the assistant; no hook", (self.root / "logo/report.md").read_text("utf-8"))

    def test_going_back_needs_a_reason(self) -> None:
        self.to_words()
        self.blocked("say why", "back", "research")
        self.blocked("earlier stage", "back", "deliver", "--why", "a b c d")
        self.assertIn("STAGE brief", self.passes("back", "brief", "--why", "none of them fits"))

    def test_colour_missing_from_the_system(self) -> None:
        from logostudio import record, stages
        job = record.Record.create(self.root, "Naseem", "system")
        self.write("final.py", MARK.format(shape=SHAPES["A"], x=0, ink="#0f4c4a", font=support.FONT))
        wrong = json.loads(json.dumps(SYSTEM).replace("#0f4c4a", "#eeeeee"))
        self.write("system.json", json.dumps(wrong))
        said = " ".join(stages.need_system(job))
        self.assertIn("uses #0f4c4a", said)
        self.assertIn("readable together", said)


class HookTests(Job):
    def test_record_is_protected_and_readable(self) -> None:
        self.passes("start", "Naseem")
        for tool, given in (("Write", {"file_path": str(self.root / ".logo-studio/taps.jsonl")}),
                            ("Edit", {"file_path": ".logo-studio\\record.json"}),
                            ("Bash", {"command": "echo x >> .logo-studio/taps.jsonl"}),
                            ("PowerShell", {"command": "Set-Content .logo-studio/record.json x"})):
            with self.subTest(tool):
                self.assertIn("deny", self.hook(tool_name=tool, tool_input=given))
        self.assertEqual(self.hook(tool_name="Bash", tool_input={
            "command": "cat .logo-studio/record.json"}), "")
        self.assertEqual(self.hook(tool_name="Write", tool_input={"file_path": "logo/brief.md"}), "")

    def test_quiet_outside_a_job(self) -> None:
        self.assertEqual(self.hook(tool_name="Write", tool_input={"file_path": ".logo-studio/x"}), "")
        self.assertFalse((self.root / ".logo-studio").exists())

    def test_old_hook_does_not_answer_for_this_path(self) -> None:
        """Side by side: a Logo Studio job never wakes the old gates."""
        self.passes("start", "Naseem")
        old = support.HERE.parents[1] / "logo-maker" / "hooks" / "run_hook.sh"
        result = subprocess.run(["sh", str(old)], input=json.dumps(
            {"hook_event_name": "PreToolUse", "tool_name": "Skill", "session_id": "logo-studio-test",
             "tool_input": {"skill": "branding-maker:logo-studio"}, "cwd": str(self.root)}),
            text=True, cwd=self.root, capture_output=True, check=False, encoding="utf-8")
        self.assertNotIn('"deny"', result.stdout)
        picker = subprocess.run(["sh", str(old)], input=json.dumps(
            {"hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion", "session_id":
             "logo-studio-test", "tool_input": {"questions": []}, "cwd": str(self.root)}),
            text=True, cwd=self.root, capture_output=True, check=False, encoding="utf-8")
        self.assertNotIn('"deny"', picker.stdout)


class CompareTests(Job):
    GOOD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="{}"/></svg>'

    def setUp(self) -> None:
        super().setUp()
        for name, r in (("old", 20), ("new", 30), ("plain", 40)):
            (self.root / f"{name}.svg").write_text(self.GOOD.format(r), encoding="utf-8")

    def test_blind_until_the_pick(self) -> None:
        said = self.passes("compare", "start", "old=old.svg", "new=new.svg", "plain=plain.svg")
        self.assertNotIn("old", said.replace(str(self.root), ""))
        self.blocked("must be one of", "compare", "reveal", "--pick", "9")
        self.passes("compare", "reveal", "--pick", "2")
        result = (self.root / "compare/result.md").read_text(encoding="utf-8")
        sealed = json.loads((self.root / "compare/sealed.json").read_text(encoding="utf-8"))
        self.assertIn(f"made by **{sealed['who']['2']}**", result)
        self.blocked("cannot change", "compare", "reveal", "--pick", "1")

    def test_live_text_is_shown_so_the_test_is_fair(self) -> None:
        from logostudio.art import render
        if not render(self.GOOD.format(1).replace("<circle", '<text y="60" font-size="60">N</text><circle')
                      ).crop((0, 0, 40, 100)).getbbox():
            self.skipTest("no fonts on this machine")
        (self.root / "word.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<text x="5" y="70" font-size="60">No</text></svg>', encoding="utf-8")
        self.passes("compare", "start", "a=word.svg", "b=word.svg")
        with Image.open(self.root / "compare/blind.png") as sheet:
            darkest = min(sheet.convert("L").crop((20, 80, 430, 400)).tobytes())
        self.assertLess(darkest, 60)

    def test_a_comparison_is_never_overwritten(self) -> None:
        self.passes("compare", "start", "old=old.svg", "new=new.svg")
        self.blocked("already holds", "compare", "start", "old=old.svg", "new=new.svg")


if __name__ == "__main__":
    unittest.main()
