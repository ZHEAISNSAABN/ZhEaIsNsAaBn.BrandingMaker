"""Reads what is written in the brief and the research notes, and what it promises."""
from __future__ import annotations

import pathlib
import re
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlsplit

SCRIPTS = {"Latin": "LATIN", "Arabic": "ARABIC"}
LINK = re.compile(r"https?://[^\s)>\]]+")
SOCIAL = ("facebook.com", "instagram.com", "linkedin.com", "tiktok.com", "x.com", "youtube.com")
SEEN = re.compile(r"\[(text|picture:\s*([^\]]+))\]\s*$", re.IGNORECASE)
SCENES = ("shop", "developer", "channel", "general")
LEAST_PICTURES = 3
PICTURES = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"RIFF", b"GIF8")


def sections(text: str) -> dict[str, str]:
    """Text under each `## heading`; template hints in <!-- --> are ignored."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.MULTILINE)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def read(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def bullets(text: str) -> list[str]:
    found = (re.match(r"\s*(?:[-*]|\d+[.)])\s+(.*\S)", line) for line in text.splitlines())
    return [line[1] for line in found if line]


def links(text: str) -> set[str]:
    return {link.rstrip(".,;:") for link in LINK.findall(text)}


# --- the brief ---------------------------------------------------------

def names(work: pathlib.Path) -> dict[str, str]:
    """{"Latin": "Naseem", "Arabic": "..."}: the first one leads."""
    found = re.findall(r"^(\w+):[ \t]*(\S.*)$", sections(read(work / "brief.md")).get("Letters", ""), re.MULTILINE)
    return {script.title(): name.strip() for script, name in found}


def avoid(work: pathlib.Path) -> list[str]:
    return bullets(sections(read(work / "brief.md")).get("Must avoid", ""))


def scene(work: pathlib.Path) -> str:
    """Where people will meet the logo first; it decides the pictures they are shown."""
    found = re.search(r"^Scene:[ \t]*(\w+)", sections(read(work / "brief.md")).get("Where it appears", ""), re.MULTILINE)
    return found[1].lower() if found and found[1].lower() in SCENES else ""


def brief_problems(work: pathlib.Path) -> list[str]:
    found, problems = names(work), []
    if not found:
        problems.append("brief.md: under `## Letters` write the name in every script it needs, the leading "
                        "one first: `Latin: ...`, `Arabic: ...`")
    if len(found) > 2:
        problems.append("brief.md: `## Letters` can hold two scripts; plan more as another logo job")
    for script, name in found.items():
        known = SCRIPTS.get(script)
        if known and not any(unicodedata.name(letter, "").startswith(known) for letter in name):
            problems.append(f"brief.md: `{script}: {name}` has no {script} letters")
    if not avoid(work):
        problems.append("brief.md: under `## Must avoid` write one `- ` line for each thing")
    if not scene(work):
        problems.append("brief.md: under `## Where it appears` write a line `Scene: ...` with one of "
                        f"{', '.join(SCENES)}: where people will meet the logo first")
    return problems


# --- the notes ---------------------------------------------------------

@dataclass
class Rival:
    """One line under Competitors."""
    name: str
    line: str

    @property
    def own(self) -> set[str]:
        """Links to the brand's own site or its own page on a social site."""
        return {link for link in links(self.line) if own_site(self.name, link)}


def _plain(text: str) -> str:
    split = unicodedata.normalize("NFKD", text.casefold().replace("&", "and"))
    return "".join(letter for letter in split if letter.isascii() and letter.isalnum())


def own_site(name: str, link: str) -> bool:
    """The brand's name is in the address itself, not in the title of an article."""
    parts = urlsplit(link)
    host = (parts.hostname or "").removeprefix("www.").removeprefix("m.")
    labels = host.split(".")[:-1]
    if host in SOCIAL:
        labels = parts.path.strip("/").split("/")[:1]
    brands = [brand for brand in map(_plain, re.split(r"[()/|]", name)) if len(brand) >= 2]
    return any(brand in label or (len(label) >= 4 and brand.startswith(label))
               for brand in brands for label in map(_plain, labels))


def rivals(text: str) -> list[Rival]:
    """`- Name: https://... shape, letters, colour [text]`"""
    found = []
    for line in bullets(sections(text).get("Competitors", "")):
        before = LINK.split(line)[0]
        found.append(Rival(re.split(r":|,| \(?$", before)[0].strip(" *("), line))
    return found


def seen_problems(root: pathlib.Path, found: list[Rival]) -> list[str]:
    problems = []
    for rival in found:
        how = SEEN.search(rival.line)
        if not how:
            problems.append(f"research.md: {rival.name}: say how its look is known: end the line with "
                            "`[text]` (read about it) or `[picture: logo/seen/name.png]` (you opened that picture)")
        elif how[2] and not _picture(root / how[2].strip()):
            problems.append(f"research.md: {how[2].strip()} is not a picture you can open here")
    return problems


def _picture(path: pathlib.Path) -> bool:
    """By its first bytes only: pictures from outside are never decoded here."""
    if not path.is_file():
        return False
    with path.open("rb") as file:
        return file.read(12).startswith(PICTURES)


def never_draw(work: pathlib.Path) -> list[str]:
    """`Never draw: hexagons, twin arcs` -> ["hexagon", "twin arc"]"""
    found = re.search(r"^Never draw:[ \t]*(\S.*)$", read(work / "research.md"), re.MULTILINE)
    things = (found[1] if found else "").casefold().split(",")
    return [" ".join(word.rstrip("s.") for word in thing.split()) for thing in things if thing.strip()]


def no_pictures(text: str) -> str:
    """The written reason why no logo of a competitor could be opened."""
    found = re.search(r"^Pictures:[ \t]*(\S.*)$", sections(text).get("Limits", ""), re.MULTILINE)
    return found[1].strip() if found else ""


def picture_problems(found: list[Rival], text: str) -> list[str]:
    seen = known_by(found)["pictures"]
    if seen >= LEAST_PICTURES or len(no_pictures(text).split()) >= 8:
        return []
    return [f"research.md: only {seen} seen as a picture. A description is not a logo: open {LEAST_PICTURES} logos of "
            "competitors as pictures (save them in logo/seen, or ask the user for screenshots). Not possible on this "
            "host? Write why under ## Limits in a line `Pictures: ...` of 8 words or more; the user will hear it"]


def loose_claims(text: str, known: tuple[str, ...]) -> list[str]:
    """Facts under any extra heading, such as brands with the same name, need a link."""
    return [f"research.md: `{head}`: a line has no link: {line[:60]}"
            for head, body in sections(text).items() if head not in known
            for line in bullets(body) if not links(line)]


def known_by(found: list[Rival]) -> dict[str, int]:
    pictures = sum(1 for rival in found if (how := SEEN.search(rival.line)) and how[2])
    return {"own": sum(1 for rival in found if rival.own), "pictures": pictures,
            "text": len(found) - pictures}
