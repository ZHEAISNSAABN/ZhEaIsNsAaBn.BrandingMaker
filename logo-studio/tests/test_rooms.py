"""How ideas are born: words, four closed rooms, many black drawings, three finished logos."""
from __future__ import annotations

import json
import threading
import unittest
from unittest import mock

import support
import test_job
from logostudio import Art, circle, looking, record, rect, rooms, scenes, workshop
from PIL import Image


class Words(test_job.Job):
    def refuse(self, reason: str, old: str, new: str) -> None:
        self.assertIn(old, test_job.WORDS)
        self.write("words.md", test_job.WORDS.replace(old, new, 1))
        self.blocked(reason, "next")

    def test_things_come_before_shapes(self) -> None:
        self.to_words()
        self.blocked("words.md", "next")
        self.refuse("39 different words; map at least 40", "part7,", "part8,")
        self.refuse("mark at least 10 words you can see", "moment3*", "moment3")
        self.refuse("four rooms, A to D", "C: a character that rests\n", "")
        self.refuse("`Things A: ...` with at least 6 starred", "Things A: moon*, window*,", "Things A: moon, window,")
        self.refuse("`Things B: ...`", "Things B: pillow", "Other B: pillow")
        self.refuse("room D must start with the word open", "D: open, the", "D: the")
        self.refuse("two rooms have the same start", "B: wind meets sleep", "B: Moon meets window")
        self.write("words.md", test_job.WORDS)
        self.assertIn("STAGE rooms", self.passes("next"))

    def test_each_room_gets_its_own_start_and_nothing_of_the_others(self) -> None:
        self.to_rooms()
        first, last = ((self.root / f"logo/rooms/{name}/START.md").read_text("utf-8") for name in "AD")
        self.assertIn("moon meets window", first)
        self.assertIn("snowflakes and swooshes", first)
        self.assertIn('studio.py" look A ideas', first)
        self.assertIn("moon, window, curtain", first)
        self.assertIn("Never draw: snowflake, sun, swoosh", first)
        self.assertNotIn("pillow", first)
        self.assertIn("`status A`", first)
        self.assertNotIn("arabic.md", first)
        self.assertNotIn("wind meets sleep", first)
        self.assertIn("Not these, they are taken: moon meets window; wind meets sleep; a character that rests", last)


class Rooms(test_job.Job):
    def setUp(self) -> None:
        super().setUp()
        self.to_rooms()

    def test_quantity_first_and_only_in_black(self) -> None:
        self.write("rooms/A/ideas.py", test_job.IDEAS.replace("range(1, 41)", "range(1, 21)"))
        self.passes("look", "A", "ideas")
        self.assertIn("A: 19 different ideas; at least 30", self.passes("status"))
        self.write("rooms/A/ideas.py", test_job.IDEAS.replace("cells(n))", "cells(n), '#c02020')"))
        self.assertIn("FIX   colour comes last", self.passes("look", "A", "ideas"))
        self.write("rooms/A/six.py", test_job.SIX.replace("range(1, 7)", "range(1, 4)"))
        self.assertIn("FIX   put exactly 6 side by side", self.passes("look", "A", "six"))

    def test_blobs_banned_things_and_repeats_do_not_count(self) -> None:
        extra = """
IDEAS["41 rotational hooks"] = Art().add(rect(0, 0, 100, 100))
IDEAS["42 sun door"] = IDEAS["43 gate"] = Art().add(ring(0, 0, 100, 70) | rect(-10, 0, 20, 200))
"""
        self.write("rooms/A/ideas.py", test_job.IDEAS.replace("range(1, 41)", "range(1, 11)") + extra)
        said = self.passes("look", "A", "ideas")
        self.assertIn("NOTE  41 rotational hooks is a plain shape", said)
        self.assertIn("NOTE  42 sun door is on the never-draw list (sun)", said)
        self.assertIn("A: 11 different ideas", self.passes("status", "A"))

    def test_only_a_changed_shape_is_a_new_version(self) -> None:
        self.room("A", 5)
        for unit in (81, 82, 83):  # only the layout changes
            body = (self.root / "logo/rooms/A/mark.py").read_text("utf-8")
            self.write("rooms/A/mark.py", body + f"UNIT = {unit}\n")
            self.passes("look", "A", "--fixed", "moved the name a little")
        with mock.patch.object(rooms, "LEAST_SHAPES", 6):
            self.assertIn("A: 5 different shapes; draw at least 6", self.passes("status", "A"))
        self.assertNotIn("TODO", self.passes("status", "A"))
        self.passes("report")
        self.assertIn("**A**: 8 looks, 5 different shapes", (self.root / "logo/report.md").read_text("utf-8"))

    def test_the_first_versions_are_the_shape_alone(self) -> None:
        self.write("rooms/B/mark.py", test_job.MARK.format(
            shape=test_job.SHAPES["B"], x=0, ink="#111111", font=support.FONT))
        self.blocked("the first 4 versions are the shape alone", "look", "B")
        self.mark("B", 0, "", "#111111", "B", True)
        self.assertIn("is still the shape alone", " ".join(looking.look_problems(self.job(), "B", 1)))

    def job(self) -> record.Record:
        found = record.Record.load(self.root)
        assert found is not None
        return found

    def test_the_small_version_may_not_fall_apart(self) -> None:
        body = test_job.MARK.format(shape=test_job.SHAPES["A"], x=0, ink="#111111", font=support.FONT)
        self.write("rooms/A/mark.py", body + "LOGO['small'] = Art().add(circle(0, 0, 90) | rect(200, 0, 90, 90))\n")
        with mock.patch.object(looking, "BLACK_LOOKS", 0):
            self.assertIn("FIX   small: falls-apart: 1 piece at full size, 2 in the small version", self.passes("look", "A"))

    def test_colour_comes_after_the_shape(self) -> None:
        self.write("rooms/B/mark.py", test_job.MARK.format(
            shape=test_job.SHAPES["B"], x=0, ink="#0f4c4a", font=support.FONT) + test_job.ALONE)
        self.blocked("the first 4 versions are drawn in one black", "look", "B")

    def test_the_new_version_stands_beside_the_one_before(self) -> None:
        self.mark("A", 0, alone=True)
        self.mark("A", 40, "made the foot a lot wider", alone=True)
        with Image.open(self.root / "logo/rooms/A/sheets/look-2.png") as sheet:
            self.assertGreater(sheet.height, 1200)
        self.write("rooms/A/mark.py", test_job.MARK.format(
            shape=test_job.SHAPES["A"], x=80, ink="#111111", font=support.FONT) + test_job.ALONE)
        self.blocked("say what you saw", "look", "A")

    def test_broken_script_says_where(self) -> None:
        self.write("rooms/A/mark.py", "from logostudio import *\ncircle(1, 2)\n")
        self.blocked("mark.py (line 2): TypeError", "look", "A")

    def test_a_drawing_that_takes_too_long_is_stopped(self) -> None:
        self.write("rooms/A/ideas.py", "from logostudio import *\n\n\nwhile True:\n    circle(0, 0, 9)\n")
        with mock.patch.object(workshop, "LONGEST", 1):
            self.blocked("ideas.py (line ", "look", "A", "ideas")
            self.blocked("move a point a little", "look", "A", "ideas")

    def test_notes_are_honest(self) -> None:
        self.quick()
        self.room("A")
        for old, new, reason in (
                ("Phone: a moon with a window cut in it", "Phone: " + "word " * 13, "12 words or fewer"),
                ("Second: an open window\n", "", "`Second: ...`"),
                ("Second: an open window", "Second: a moon", "First and Second are the same"),
                ("moon, calm, night, rest, home", "moon, calm", "five words"),
                ("Avoid 1: no flake", "Avoid 1: breaks it, a flake", "breaks the brief (snowflakes and swooshes)"),
                ("Type: name + symbol", "Type: nice one", "starts with one of wordmark"),
                ("Layout: side by side, because it lives on vans", "Layout: stacked", "`Layout: ...`")):
            with self.subTest(reason):
                self.assertIn(old, test_job.NOTES)
                self.write("rooms/A/notes.md", test_job.NOTES.replace(old, new))
                self.assertIn(reason, self.passes("status"))
        self.write("rooms/A/notes.md", test_job.NOTES.replace("an open window", "none, the moon alone is stronger"))
        self.assertNotIn("A: ", self.passes("status"))
        self.assertIn("DONE  room A is finished", self.passes("status", "A"))

    def test_three_good_rooms_are_enough(self) -> None:
        self.quick()
        self.room("A")
        self.room("B")
        self.blocked("2 rooms are finished; at least 3", "next")
        self.room("C")
        self.assertIn("TODO  D: draw about 40", self.passes("status"))  # still told, never forced
        self.assertIn("STAGE pick", self.passes("next"))

    def test_a_room_asks_only_about_itself(self) -> None:
        said = self.passes("status", "B")
        self.assertNotIn("DONE", said)
        self.assertIn("TODO  B: draw", said)
        for other in ("A: ", "C: ", "D: ", "ROOM"):
            self.assertNotIn(other, said)
        self.blocked("a room is A, B, C or D", "status", "Z")

    def test_a_dark_version_with_the_name_is_judged_like_the_others(self) -> None:
        body = test_job.MARK.format(shape=test_job.SHAPES["A"], x=0, ink="#111111", font=support.FONT)
        own = body + "LOGO['dark'] = Art().add(symbol.layers[0].shape, '#ffffff').add(word.at(place, 400), " \
                     "'#f0c060', lettering=True)\n"
        self.write("rooms/A/mark.py", own.replace("LOGO = ", "BLACK = ").replace("LOGO['dark']", "DARK")
                   + "LOGO = {**BLACK, 'dark': DARK}\n")
        with mock.patch.object(looking, "BLACK_LOOKS", 0):
            self.assertNotIn("FIX", self.passes("look", "A"))

    def test_rooms_working_at_the_same_time_lose_nothing(self) -> None:
        job = record.Record.load(self.root)
        assert job is not None

        def work(name: str) -> None:
            own = record.Record.load(self.root)
            assert own is not None
            for n in range(20):
                own.add_look(name, {"seal": str(n), "faults": [], "notes": [], "fixed": ""})
        threads = [threading.Thread(target=work, args=(name,)) for name in "ABCD"]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual([len(job.looks(name)) for name in "ABCD"], [20] * 4)


class Pick(test_job.Job):
    def test_the_choice_is_three_with_one_favourite(self) -> None:
        self.to_pick()
        for old, new, reason in (("Show: A, B, C", "Show: A", "2 or 3 rooms"),
                                 ("Show: A, B, C", "Show: A, B, D", "room D is not finished"),
                                 ("Show: A, B, C", "Show: A, B", "`Left out C: ...`"),
                                 ("Best: A, because", "Best: D, because", "`Best: ...`"),
                                 ("Lookalike A: not searched, this test", "Lookalike A: nothing like it", "`Lookalike A: ...`"),
                                 ("Lookalike B: not searched, this test", "Lookalike B: searched, none", "needs the link")):
            with self.subTest(reason):
                self.assertIn(old, test_job.CHOICE)
                self.write("choice.md", test_job.CHOICE.replace(old, new))
                self.blocked(reason, "ask")
        self.write("choice.md", test_job.CHOICE)
        said = self.passes("ask")
        self.assertIn("SAY   A. Sleeping moon: A round mark with one side opened by air. "
                      "Weak point: the window is hard to see at 16 pixels", said)
        self.assertIn("SAY   my pick: A, because a tired family", said)
        options = json.loads(said.splitlines()[-1])["questions"][0]["options"]
        self.assertEqual([o["label"] for o in options], [
            "A. Sleeping moon (Recommended)", "B. Sleeping moon", "C. Sleeping moon", "None, try again"])
        for name in ("pick.png", "concept-A.png", "concept-B.png", "concept-C.png"):
            self.assertIn(name, said)

    def test_only_one_of_the_shown_logos_may_be_letters(self) -> None:
        self.to_pick()
        for name, first in (("A", "First: the letters Na"), ("B", "First: a bold N")):
            self.write(f"rooms/{name}/notes.md", test_job.NOTES.replace("First: a moon", first))
        self.blocked("A and B both start from letters; show one of them at most", "ask")

    def test_the_user_hears_when_no_rival_was_seen(self) -> None:
        self.to_pick()
        self.assertIn("SAY   pictures: no logo of a competitor was seen, because this test has no web", self.passes("ask"))

    def test_two_rooms_with_one_drawing_are_not_two_logos(self) -> None:
        self.to_pick()
        self.mark("B", 80, "used the shape of A", "#0f4c4a", "A")
        self.blocked("A and B look the same", "ask")

    def test_refusing_all_goes_deeper_once_and_nothing_comes_back(self) -> None:
        self.to_pick()
        self.tap("None, try again")
        said = self.passes("next")
        self.assertIn("mode full --target-depth 8 --override", said)
        self.assertIn("what did not fit", said)
        self.assertTrue((self.root / "logo/shown/pick-1/sheets-pick.png").is_file())
        self.assertTrue((self.root / "logo/shown/rooms-1/A/mark.py").is_file())
        self.assertFalse((self.root / "logo/rooms/A/mark.py").exists())
        self.search(8, 20)
        self.blocked("add what the deeper search found", "next")
        self.write("research.md", test_job.RESEARCH + "Towers catch wind.\n")
        self.passes("next")
        self.blocked("the user already refused: a character that rests, moon meets window, wind meets sleep", "next")
        self.write("words.md", test_job.WORDS.replace("moon meets", "tower meets").replace("wind meets", "curtain meets")
                   .replace("a character that rests", "food meets night"))
        self.passes("next")
        for name in "ABC":
            self.room(name)
        self.assertIn("too close to a logo the user refused", self.passes("status"))
        self.blocked("0 rooms are finished", "next")
        self.passes("report")
        story = (self.root / "logo/report.md").read_text("utf-8")
        self.assertIn("pick 1: A. Sleeping moon, B. Sleeping moon, C. Sleeping moon -> None, try again", story)

    def test_a_second_refusal_goes_back_to_words(self) -> None:
        self.to_pick()
        job = record.Record.load(self.root)
        assert job is not None
        job.data["depth"] = 8
        job.save()
        self.tap("None, try again")
        said = self.passes("next")
        self.assertIn("STAGE words", said)
        self.assertIn("already searched", said)

    def test_a_new_start_empties_only_that_room(self) -> None:
        self.quick()
        self.to_rooms()
        self.room("A")
        self.room("B")
        self.passes("back", "words", "--why", "room A was empty")
        self.write("words.md", test_job.WORDS.replace("moon meets window", "tower meets window"))
        self.passes("next")
        self.assertFalse((self.root / "logo/rooms/A/mark.py").exists())
        said = self.passes("status")
        self.assertIn("A: ", said)
        self.assertNotIn("B: ", said)

    def test_a_job_from_the_old_path_says_so(self) -> None:
        self.to_words()
        path = self.root / ".logo-studio/record.json"
        path.write_text(path.read_text("utf-8").replace('"stage": "words"', '"stage": "directions"')
                        .replace('"version": 2', '"version": 1'), "utf-8")
        self.blocked("started with an older Logo Studio", "status")


class Scenes(support.InFolder):
    def test_every_scene_is_drawn_with_the_logo_in_it(self) -> None:
        mark = Art().add(circle(50, 50, 50), "#0f4c4a")
        logo = Art().add(circle(50, 50, 50) | rect(120, 30, 200, 40), "#0f4c4a")
        art = {"logo": logo.svg(), "symbol": mark.svg()}
        empty = {"logo": logo.one_colour("#ffffff").svg(), "symbol": mark.one_colour("#ffffff").svg()}
        for name in scenes.SCENES:
            with self.subTest(name):
                tiles = scenes.tiles(name, art, (15, 76, 74))
                self.assertEqual({tile.size for tile in tiles}, {scenes.TILE})
                self.assertEqual(len(tiles), 4)
                plain = scenes.tiles(name, empty, (15, 76, 74))
                self.assertTrue(any(a.tobytes() != b.tobytes() for a, b in zip(tiles, plain)))

    def test_a_dark_version_is_used_on_dark(self) -> None:
        mark = Art().add(circle(50, 50, 50), "#0f4c4a")
        art = {"logo": mark.svg(), "symbol": mark.svg()}
        thin = {**art, "dark": Art().add(circle(50, 50, 50), "#e2743b").svg()}
        for name in ("developer", "channel"):
            plain, own = (scenes.tiles(name, given, (15, 76, 74)) for given in (art, thin))
            self.assertTrue(any(a.tobytes() != b.tobytes() for a, b in zip(plain, own)))


if __name__ == "__main__":
    unittest.main()
