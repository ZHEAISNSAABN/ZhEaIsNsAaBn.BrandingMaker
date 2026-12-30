"""Findings from the first real job (Greens): what the user refuses, reads and asked for."""
from __future__ import annotations

import unittest

import support
import test_job
from PIL import Image

TWO_SCRIPTS = test_job.BRIEF.replace("Latin: Naseem", "Latin: Naseem\nArabic: \u0646\u0633\u064a\u0645")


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
        self.write("research.md", thin + "Only two sites opened; the third brand is known from an article.\n")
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
        self.refuse("open 3 logos of competitors as pictures", "## Limits\nPictures: this test has no web", "## Limits\nNo web here")
        self.refuse("logo/seen/one.png is not a picture", "a leaf [text]", "a leaf [picture: logo/seen/one.png]")
        (self.root / "logo/seen").mkdir()
        Image.new("RGB", (300, 200), "white").save(self.root / "logo/seen/one.png")
        self.passes("next")
        self.passes("report")
        self.assertIn("seen as a picture: 1, known from page text only: 2",
                      (self.root / "logo/report.md").read_text("utf-8"))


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

    def test_the_brief_says_where_people_will_meet_the_logo(self) -> None:
        self.passes("start", "Naseem")
        self.write("brief.md", test_job.BRIEF.replace("Scene: shop\n", ""))
        self.blocked("`Scene: ...` with one of shop, developer, channel, general", "ask")
        self.write("brief.md", test_job.BRIEF.replace("Scene: shop", "Scene: moon"))
        self.blocked("`Scene: ...`", "ask")

    def test_two_scripts_are_drawn_in_every_room(self) -> None:
        self.to_words(TWO_SCRIPTS)
        self.write("words.md", test_job.WORDS)
        self.passes("next")
        self.assertIn("read `arabic.md` too", (self.root / "logo/rooms/A/START.md").read_text("utf-8"))
        body = test_job.MARK.format(shape=test_job.SHAPES["A"], x=0, ink="#111111", font=support.FONT)
        self.quick()
        self.mark("A", 24, alone=True)
        self.write("rooms/A/mark.py", body)
        self.blocked("LOGO needs `second`", "look", "A", "--fixed", "added the name in Latin")
        self.write("rooms/A/mark.py", body + "LOGO['second'] = Art().add(text('\u0646\u0633\u064a\u0645', "
                                             f"{support.FONT!r}, 300, 600), '#111111', lettering=True)\n")
        self.passes("look", "A", "--fixed", "added the name in both scripts")
        self.assertTrue((self.root / "logo/build/A/second.svg").is_file())


if __name__ == "__main__":
    unittest.main()
