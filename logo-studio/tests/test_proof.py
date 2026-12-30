"""Findings from the first real job (Greens): what the user refuses, reads and asked for."""
from __future__ import annotations

import unittest

import support
import test_job
from PIL import Image

TWO_SCRIPTS = test_job.BRIEF.replace("Latin: Naseem", "Latin: Naseem\nArabic: \u0646\u0633\u064a\u0645")
SECOND = test_job.SKETCHES.replace('"logo": Art()', '"second": Art().add(s | rect(200, 20, 90, 90), "#0f4c4a"), "logo": Art()')


class Refused(test_job.Job):
    def to_question(self) -> None:
        self.to_ideas()
        self.passes("back", "directions", "--why", "show the three again")

    def test_refused_directions_search_deeper_once(self) -> None:
        self.to_question()
        self.tap("None, try again")
        said = self.passes("next")
        self.assertIn("mode full --target-depth 8 --override", said)
        self.assertIn("what did not fit", said)
        self.search(8, 20)
        self.write("research.md", test_job.RESEARCH + "Towers catch wind.\n")
        self.passes("next")
        self.blocked("refused", "ask")
        self.write("directions.md", test_job.DIRECTIONS.replace("## Tower", "## Roof"))
        self.write("directions.py", test_job.SKETCHES.replace('"Tower"', '"Roof"'))
        self.passes("look", "directions")
        self.blocked("already refused: Edge, Letter, Roof", "ask")  # a new name on an old drawing
        self.write("directions.py", test_job.SKETCHES.replace('"Tower": rect(0, 0, 60', '"Roof": rect(0, 0, 90'))
        self.passes("look", "directions")
        self.blocked("already refused: Edge, Letter;", "ask")
        fresh = {"Tower": "Roof", "Letter": "Wave", "Edge": "Door"}
        for name, body in (("directions.md", test_job.DIRECTIONS), ("directions.py", test_job.SKETCHES)):
            for old, new in fresh.items():
                body = body.replace(old, new)
            self.write(name, body.replace("rect(200, 60, 300, 40)", "rect(220, 90, 260, 30)"))
        self.passes("look", "directions")
        self.tap("None, try again")
        self.blocked("already searched", "next")

    def test_everything_shown_is_kept_with_its_answer(self) -> None:
        self.to_question()
        self.tap("None, try again")
        self.passes("next")
        first = self.root / "logo/shown/directions-2"
        self.assertEqual(sorted(p.name for p in first.iterdir()),
                         ["directions.md", "directions.png", "directions.py"])
        self.write("directions.py", "changed")
        self.assertNotEqual((first / "directions.py").read_text("utf-8"), "changed")
        self.passes("report")
        story = (self.root / "logo/report.md").read_text("utf-8")
        self.assertIn("## Shown to the user", story)
        self.assertIn("directions 1: Tower, Letter, Edge -> Letter", story)
        self.assertIn("directions 2: Tower, Letter, Edge -> None, try again", story)

    def test_asking_the_same_thing_twice_is_one_round(self) -> None:
        self.to_question()
        self.passes("ask")
        self.passes("ask")
        self.assertFalse((self.root / "logo/shown/directions-3").exists())


class Research(test_job.Job):
    def setUp(self) -> None:
        super().setUp()
        self.passes("start", "Naseem")
        self.write("brief.md", test_job.BRIEF)
        self.tap("Yes, start")
        self.passes("next")
        self.search()

    def refuse(self, reason: str, old: str, new: str) -> None:
        self.assertIn(old, test_job.RESEARCH)
        self.write("research.md", test_job.RESEARCH.replace(old, new))
        self.blocked(reason, "next")

    def test_an_article_about_a_brand_is_not_its_site(self) -> None:
        self.refuse("only 2 link to the competitor's own site: Eataly", "- One:", "- Eataly:")

    def test_the_last_depth_may_end_with_a_named_limit(self) -> None:
        self.write("research.md", test_job.RESEARCH)
        self.passes("deeper", "--why", "too few real competitors")
        self.search(8, 20)
        thin = test_job.RESEARCH.replace("- One:", "- Eataly:")
        self.write("research.md", thin)
        self.blocked("## Limits", "next")
        self.write("research.md", thin + "## Limits\nOnly two sites opened; the third brand is known from an article.\n")
        self.passes("next")
        self.passes("report")
        self.assertIn("own sites opened: 2", (self.root / "logo/report.md").read_text("utf-8"))

    def test_every_claim_needs_an_opened_link(self) -> None:
        more = "## Same name\n- A shop in Alexandria sells fruit under this name\n"
        self.refuse("`Same name`: a line has no link", "## Repeated", more + "## Repeated")
        self.refuse("closed.example was never opened", "## Repeated",
                    more.replace("A shop", "https://closed.example a shop") + "## Repeated")

    def test_how_a_logo_was_seen_must_be_true(self) -> None:
        self.refuse("say how its look is known", "a leaf [text]", "a leaf")
        self.refuse("logo/seen/one.png is not a picture", "a leaf [text]", "a leaf [picture: logo/seen/one.png]")
        (self.root / "logo/seen").mkdir()
        Image.new("RGB", (300, 200), "white").save(self.root / "logo/seen/one.png")
        self.passes("next")
        self.passes("report")
        self.assertIn("seen as a picture: 1, known from page text only: 2",
                      (self.root / "logo/report.md").read_text("utf-8"))


class SameName(unittest.TestCase):
    def test_one_name_beside_different_symbols_is_not_one_logo(self) -> None:
        from logostudio import Art, circle, rect, ring, stages, text
        from logostudio.shapes import Shape
        word = text("Naseem", support.FONT, 300, 600)

        def pair(symbol: Shape) -> dict[str, Art]:
            art = Art().add(symbol, "#0f4c4a")
            return {"logo": Art().put(art).add(word.at(200 + word.width / 2, 80), "#0f4c4a", lettering=True),
                    "symbol": art}
        drawn = {"moon": pair(circle(80, 80, 80) - circle(110, 60, 60)), "ring": pair(ring(80, 80, 80, 50)),
                 "tower": pair(rect(30, 0, 90, 160)), "tower again": pair(rect(30, 0, 91, 160))}
        self.assertEqual(stages.alike(drawn, "logo", "symbol"), [("tower", "tower again")])


class OwnSite(unittest.TestCase):
    def test_real_addresses_from_the_greens_job(self) -> None:
        from logostudio.papers import own_site, rivals
        for name, link, own in (
                ("Eataly", "https://logotyp.us/logo/eataly/", False),
                ("Whole Foods Market", "https://www.kimp.io/organic-food-branding/", False),
                ("Whole Foods Market", "https://www.wholefoodsmarket.com/", True),
                ("RDNA (\u0623\u0631\u0636\u0646\u0627)", "https://www.rdnastore.com", True),
                ("Greenuts Healthyfood", "https://greenutshealthyfood.com/", True),
                ("Marks & Spencer", "https://www.marksandspencer.com/", True),
                ("Greens", "https://www.facebook.com/greens.alex/", True),
                ("Greens", "https://www.facebook.com/some.magazine/posts/greens", False),
                ("Fresh Market", "https://www.freshplaza.com/fresh-market", False)):
            with self.subTest(name + link):
                self.assertEqual(own_site(name, link), own)
        written = "## Competitors\n- RDNA (\u0623\u0631\u0636\u0646\u0627): https://a.b x\n1. **Eataly**: https://a.b x\n"
        self.assertEqual([rival.name for rival in rivals(written)],
                         ["RDNA (\u0623\u0631\u0636\u0646\u0627)", "Eataly"])


class Brief(test_job.Job):
    def test_names_and_things_to_avoid_are_written_so_code_can_follow(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", test_job.BRIEF.replace("Latin: Naseem\n", ""))
        self.blocked("`Latin: ...`", "ask")
        self.write("brief.md", test_job.BRIEF.replace("Latin: Naseem", "Latin: Naseem\nArabic: Nasim"))
        self.blocked("has no Arabic letters", "ask")
        self.write("brief.md", test_job.BRIEF.replace("- snowflakes", "snowflakes"))
        self.blocked("one `- ` line for each", "ask")

    def test_each_direction_answers_what_to_avoid(self) -> None:
        self.to_ideas()
        self.passes("back", "directions", "--why", "check the brief again")
        self.write("directions.md", test_job.DIRECTIONS.replace("Avoid 1: no flake and no swoosh here\n", "", 1))
        self.blocked("`Tower` needs a line `Avoid 1: ...`", "ask")
        self.write("directions.md", test_job.DIRECTIONS.replace("Avoid 1: no flake", "Avoid 1: breaks it, a flake", 1))
        self.blocked("`Tower` breaks the brief (snowflakes and swooshes)", "ask")

    def test_two_scripts_are_drawn_from_the_first_sketch_to_the_logo(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", TWO_SCRIPTS)
        self.tap("Yes, start")
        self.passes("next")
        self.search()
        self.write("research.md", test_job.RESEARCH)
        self.passes("next")
        self.write("directions.md", test_job.DIRECTIONS)
        self.write("directions.py", test_job.SKETCHES)
        self.blocked("needs `second`", "look", "directions")
        self.write("directions.py", SECOND)
        self.passes("look", "directions")
        with Image.open(self.root / "logo/sheets/directions.png") as sheet:
            self.assertEqual(sheet.height, 1160 + 264)
        self.tap("Letter")
        self.passes("next")
        self.write("ideas.py", test_job.IDEAS)
        self.passes("look", "ideas")
        self.tap("01 idea", "--keep", "01")
        self.passes("next")
        body = test_job.MARK.format(x=660, font=support.FONT)
        self.write("marks/A.py", body)
        self.blocked("LOGO needs `second`", "look", "A")
        self.write("marks/A.py", body + "LOGO['second'] = Art().add(text('\u0646\u0633\u064a\u0645', "
                                        f"{support.FONT!r}, 300, 600), '#0f4c4a', lettering=True)\n")
        self.passes("look", "A")
        self.assertTrue((self.root / "logo/build/A/second.svg").is_file())


if __name__ == "__main__":
    unittest.main()
