"""A whole job through the command line and the real hook script."""
from __future__ import annotations

import json
import subprocess
import unittest
import zipfile

import support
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
app icon and vans
"""
RESEARCH = """## Competitors
- One: https://one.example a leaf [text]
- Two (https://two.example/ac) a drop [text]
- Three: http://three.example/ a flake [text]
## Repeated ideas to avoid
snowflakes, sun pairs, three air lines
## What we learned
They all sell cold. Nobody sells calm air, so this one should show rest.
"""
DIRECTIONS = "".join(f"## {name}\nType: name + symbol, because nobody knows it yet\n"
                     "Layout: side by side, because it lives on vans\n"
                     "Avoid 1: no flake and no swoosh here\n" + "word " * 26 + "\n"
                     for name in ("Tower", "Letter", "Edge"))
SKETCHES = """from logostudio import *
marks = {"Tower": rect(0, 0, 60, 160), "Letter": ring(80, 80, 80, 50), "Edge": polygon([(0, 160), (80, 0), (160, 160)])}
SKETCHES = {name: {"symbol": Art().add(s, "#0f4c4a"), "logo": Art().add(s | rect(200, 60, 300, 40), "#0f4c4a")}
            for name, s in marks.items()}
"""
IDEAS = """from logostudio import *
IDEAS = {f"{n:02d} idea": Art().add(rect(0, 0, 300, 300) - rect(20 + n % 4 * 70, 20 + n // 4 * 90, 60, 80))
         for n in range(3)}
shapes = [circle(50, 50, 50), rect(0, 0, 90, 30), rect(0, 0, 30, 90), polygon([(0, 90), (45, 0), (90, 90)]),
          ring(50, 50, 50, 30), circle(50, 50, 50) - rect(0, 0, 50, 100), rect(0, 0, 90, 90) - circle(45, 45, 35),
          polygon([(0, 0), (90, 0), (45, 90)]), rect(0, 0, 90, 20) | rect(35, 0, 20, 90),
          rect(0, 0, 20, 90) | rect(0, 70, 90, 20), repeat(circle(50, 15, 14), 5, (50, 50)),
          stroke([corner(0, 90), corner(45, 0), corner(90, 90)], 18)]
IDEAS = {f"{n:02d} idea": Art().add(s) for n, s in enumerate(shapes, 1)}
"""
MARK = """from logostudio import *
IDEA = "A round mark with one side opened by air"
UNIT = 80
shape = circle(500, 500, 400) - circle({x}, 420, 330)
MEANT = {{"weight": "the solid moon is the idea itself"}}
symbol = Art().add(shape, "#0f4c4a")
word = text("Naseem", {font!r}, 300, 600)
place = shape.width + 2 * UNIT + word.width / 2
primary = Art().put(symbol).add(word.at(place, 400), "#0f4c4a", lettering=True)
LOGO = {{"primary": primary, "symbol": symbol, "small": symbol}}
"""
SYSTEM = {"colours": [{"name": "Shade", "hex": "#0f4c4a", "role": "main"},
                      {"name": "Paper", "hex": "#ffffff", "role": "background"}],
          "fonts": [{"name": "Cairo", "role": "all text", "licence": "OFL"}],
          "rules": ["one", "two", "three"]}


class Job(support.InFolder):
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

    def to_ideas(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", BRIEF)
        self.tap("Yes, start")
        self.passes("next")
        self.search()
        self.write("research.md", RESEARCH)
        self.passes("next")
        self.write("directions.md", DIRECTIONS)
        self.blocked("cannot choose from words", "ask")
        self.write("directions.py", SKETCHES)
        self.passes("look", "directions")
        self.tap("Letter")
        self.passes("next")

    def to_draw(self) -> None:
        self.to_ideas()
        self.write("ideas.py", IDEAS)
        self.passes("look", "ideas")
        self.tap("01 idea, 06 idea", "--keep", "06,01")
        self.passes("next")

    def draw(self, name: str, x: int, fixed: str = "") -> str:
        self.write(name, MARK.format(x=x, font=support.FONT))
        return self.passes("look", name.split("/")[-1][:-3], "--fixed", fixed)


class FullRun(Job):
    def test_from_start_to_a_kit_that_opens(self) -> None:
        self.to_draw()
        for name, x in (("marks/A.py", 660), ("marks/B.py", 120)):
            self.draw(name, x)
            self.draw(name, x + 20, "opened the side a little more")
        self.passes("next")
        self.tap("B")
        self.passes("next")
        self.passes("look", "final")
        self.blocked("look again", "next")
        self.draw("final.py", 150, "moved the opening to calm the balance")
        self.tap("Yes, final")
        self.passes("next")
        self.write("system.json", json.dumps(SYSTEM))
        self.passes("next")
        self.assertIn("deny", self.hook(tool_name="SendUserFile", tool_input={
            "files": [str(self.root / "logo/naseem-logo-kit.zip")]}))
        self.passes("next")
        kit = self.root / "logo" / "kit"
        self.assertEqual(len(list(kit.rglob("*.svg"))), 9)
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

    def test_too_few_or_repeated_ideas(self) -> None:
        self.to_ideas()
        self.write("ideas.py", 'from logostudio import *\n'
                               'IDEAS = {f"{n} x": Art().add(circle(5, 5, 4 + n / 50)) for n in range(14)}\n')
        self.passes("look", "ideas")
        self.blocked("same idea", "ask")

    def test_broken_script_says_where(self) -> None:
        self.to_draw()
        self.write("marks/A.py", "from logostudio import *\ncircle(1, 2)\n")
        self.blocked("A.py (line 2): TypeError", "look", "A")

    def test_one_look_and_silent_fixes_are_not_enough(self) -> None:
        self.to_draw()
        self.draw("marks/A.py", 660)
        self.blocked("look again", "next")
        self.write("marks/A.py", MARK.format(x=700, font=support.FONT))
        self.blocked("say what you saw", "look", "A")

    def test_going_back_needs_a_reason(self) -> None:
        self.to_ideas()
        self.blocked("say why", "back", "directions")
        self.blocked("earlier stage", "back", "deliver", "--why", "a b c d")
        self.assertIn("STAGE directions", self.passes("back", "directions", "--why", "none of them fits"))

    def test_colour_missing_from_the_system(self) -> None:
        from logostudio import record, stages
        job = record.Record.create(self.root, "Naseem", "system")
        self.write("final.py", MARK.format(x=660, font=support.FONT))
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
