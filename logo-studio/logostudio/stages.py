"""The stages of a logo job, and what each must really contain."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from . import kit, papers, search
from .art import HEX, Art, channels, contrast
from .measure import check_art, twins
from .papers import links, read, sections
from .record import Record, digest
from .sheets import contact, in_use, look
from .structure import check_structure, guides, measures, sort_out
from .workshop import Mark, ScriptError, ideas, mark, sketches

LEAST_IDEAS = 12
TYPES = ("wordmark", "initials", "single letter", "symbol", "name + symbol", "emblem", "mascot")
LAYOUTS = ("side by side", "stacked", "built in", "inside", "alone")
LETTERS = ("A", "B", "C")
BRIEF = (("Name", 1), ("What it does", 5), ("Who it is for", 3), ("Should feel", 3),
         ("Must avoid", 3), ("Where it appears", 3))
RESEARCH = (("Competitors", 3), ("Repeated ideas to avoid", 6), ("What we learned", 12))
LEAST_COMPETITORS = 3
LIMITS = "Limits"


def _filled(path: pathlib.Path, wanted: tuple[tuple[str, int], ...]) -> list[str]:
    found = sections(read(path))
    return [f"{path.name}: write `## {name}` (at least {least} words)" for name, least in wanted
            if len(found.get(name, "").split()) < least]


def two_scripts(record: Record) -> bool:
    """The brief names the brand in two scripts, so every logo needs both."""
    return len(papers.names(record.work)) == 2


# --- building and looking ----------------------------------------------

def built(record: Record, name: str) -> tuple[Mark, str]:
    """(the logo, digest of what it draws) for a mark or the final."""
    script = record.work / ("final.py" if name == "final" else f"marks/{name}.py")
    drawing = mark(script, record.root, two_scripts(record))
    logo = drawing.logo
    folder = record.work / "build" / name
    folder.mkdir(parents=True, exist_ok=True)
    seal = hashlib.sha256()
    for role in sorted(logo):
        svg = logo[role].svg(0.1, str(record.data["name"]))
        (folder / f"{role}.svg").write_text(svg, encoding="utf-8")
        seal.update(role.encode() + svg.encode())
    seal.update(f"{drawing.unit}{sorted(drawing.meant.items())}".encode())
    return drawing, seal.hexdigest()


def faults(drawing: Mark) -> tuple[list[str], list[str]]:
    """(must fix, worth a look) over all versions of one logo."""
    fix: list[str] = []
    notes: list[str] = []
    for role, art in drawing.logo.items():
        for finding in check_art(art, small=role == "small").findings:
            line = f"{role}: {finding.code}: {finding.text}"
            (notes if finding.level == "note" else fix).append(line)
        if role in ("primary", "second", "stacked"):
            broken, kept = sort_out(check_structure(art, drawing.unit), drawing.meant)
            fix += [f"{role}: {line}" for line in broken]
            notes += [f"{role}: {line}" for line in kept]
    return fix, notes


def look_mark(record: Record, name: str, fixed: str) -> tuple[pathlib.Path, list[str], list[str]]:
    """Draw the look sheet of one logo and record that it was looked at."""
    drawing, seal = built(record, name)
    logo = drawing.logo
    before = record.looks(name)
    if before and before[-1]["seal"] != seal and len(fixed.split()) < 4:
        raise ScriptError(f'say what you saw last time and changed: look {name} --fixed "..."')
    fix, notes = faults(drawing)
    again = bool(before) and before[-1]["seal"] == seal
    number = len(before) + (0 if again else 1)
    sheet = record.work / "sheets" / f"{name}-{number}.png"
    sheet.parent.mkdir(parents=True, exist_ok=True)
    look(logo["primary"].svg(0.1), logo["small"].svg(), f"{name}, look {number}",
         logo["symbol"].svg(), logo["stacked"].svg(0.1) if "stacked" in logo else None,
         (guides(logo["primary"], drawing.unit), measures(logo["primary"], drawing.unit)),
         logo["second"].svg(0.1) if "second" in logo else None).save(sheet)
    entry = {"seal": seal, "faults": fix, "notes": notes, "fixed": fixed.strip()}
    if again:
        entry["fixed"] = entry["fixed"] or before[-1]["fixed"]
        before[-1].update(entry)
        record.save()
    else:
        record.add_look(name, entry)
    return sheet, fix, notes


PLAIN_DARK = "#181818"


def main_colour(art: Art) -> str:
    """First colour that still shows a white logo on it; else a plain dark."""
    return next((colour for colour in art.colours if contrast(colour, "#ffffff") >= 3), PLAIN_DARK)


def _in_use(path: pathlib.Path, logos: dict[str, dict[str, Art]], title: str) -> pathlib.Path:
    """The same logos on a phone, a shop and a bag, then with the name in the second script."""
    path.parent.mkdir(parents=True, exist_ok=True)
    in_use({name: {role: art.svg() for role, art in logo.items()} for name, logo in logos.items()},
           {name: channels(main_colour(logo["symbol"])) for name, logo in logos.items()}, title).save(path)
    return path


def _for_use(logo: dict[str, Art]) -> dict[str, Art]:
    return {"logo": logo["primary"], "symbol": logo["small"],
            **({"second": logo["second"]} if "second" in logo else {})}


def _directions_seal(record: Record) -> str:
    """The words and the sketches together: a change in either makes the look old."""
    return digest(record.work / "directions.py") + digest(record.work / "directions.md")


def alike(logos: dict[str, dict[str, Art]], *roles: str) -> list[tuple[str, str]]:
    """Same in every role: one name beside two different symbols is two logos."""
    found = [set(twins({name: logo[role].svg(0.1) for name, logo in logos.items()})) for role in roles]
    return sorted(set.intersection(*found))


def _drawing(pair: dict[str, Art]) -> str:
    return hashlib.sha256("".join(pair[role].svg(0.1) for role in ("logo", "symbol")).encode()).hexdigest()


def look_directions(record: Record) -> tuple[pathlib.Path, list[str], list[str]]:
    """Rough sketches of the directions, so the user sees what the words mean."""
    drawn = sketches(record.work / "directions.py", record.root, two_scripts(record))
    broken = [f"{name}, {role}: {f.text}" for name, pair in drawn.items() for role, art in pair.items()
              for f in check_art(art).findings if f.level == "stop"]
    same = [f"{a} and {b} look the same" for a, b in alike(drawn, "logo", "symbol")]
    sheet = _in_use(record.work / "sheets" / "directions.png",
                    drawn,
                    "Rough sketches: choose the idea, not the finish")
    record.add_look("directions", {"seal": _directions_seal(record), "names": list(drawn),
                                   "drawings": {name: _drawing(pair) for name, pair in drawn.items()},
                                   "faults": broken + same, "notes": []})
    return sheet, broken + same, []


def look_ideas(record: Record) -> tuple[pathlib.Path, list[str], list[str]]:
    drawn = ideas(record.work / "ideas.py", record.root)
    svgs = {name: art.svg(0.1) for name, art in drawn.items()}
    empty = [f"{name}: {f.text}" for name, art in drawn.items()
             for f in check_art(art).findings if f.level == "stop"]
    same = [f"{a} and {b} are the same idea" for a, b in twins(svgs)]
    sheet = record.work / "sheets" / "ideas.png"
    sheet.parent.mkdir(parents=True, exist_ok=True)
    contact(svgs, columns=4, title="Rough ideas: judge the idea, not the finish").save(sheet)
    record.add_look("ideas", {"seal": digest(record.work / "ideas.py"), "names": list(svgs),
                              "faults": empty, "notes": same})
    return sheet, empty, same


def _look_problems(record: Record, name: str) -> list[str]:
    """Two different versions seen, the last one current and without faults."""
    try:
        _, seal = built(record, name)
    except ScriptError as error:
        return [str(error)]
    looks = record.looks(name)
    if len({entry["seal"] for entry in looks}) < 2:
        return [f"{name}: look at it, improve it, and look again (`look {name}`)"]
    if looks[-1]["seal"] != seal:
        return [f"{name}: changed since the last look; look {name} again"]
    return [f"{name}: {fault}" for fault in looks[-1]["faults"]]


# --- what each stage needs ---------------------------------------------

def need_brief(record: Record) -> list[str]:
    return _filled(record.work / "brief.md", BRIEF) or papers.brief_problems(record.work)


def need_research(record: Record) -> list[str]:
    """A finished SearchUnsearchable round, and notes that come from it."""
    verdict, problems = search.round_problems(record)
    path = record.work / "research.md"
    problems += _filled(path, RESEARCH)
    if digest(path) == record.data.get("notes_before"):
        problems.append("research.md: add what the deeper search found")
    if problems:
        return problems
    text = read(path)
    rivals = papers.rivals(text)
    problems = _too_few(record, rivals, sections(text).get(LIMITS, "")) or [
        *(f"research.md: {link} was never opened in the search"
          for link in search.not_opened(record, links(text))),
        *papers.loose_claims(text, (*(name for name, _ in RESEARCH), LIMITS)),
        *papers.seen_problems(record.root, rivals)]
    if not problems:
        search.keep_proof(record, verdict, papers.known_by(rivals))
    return problems


def _too_few(record: Record, rivals: list[papers.Rival], limits: str) -> list[str]:
    """Real competitors are known from their own pages, not from articles about them."""
    others = [rival.name for rival in rivals if not rival.own]
    own = len(rivals) - len(others)
    if own >= LEAST_COMPETITORS:
        return []
    last = search.depth(record) == search.LAST_DEPTH
    if last and rivals and len(limits.split()) >= 8:
        return []
    more = f"Nothing more to find at the last depth? Say so in 8 words or more, under the heading ## {LIMITS}" if last \
        else "Not enough data at this depth? Run deeper and say why"
    names = ", ".join(others) or "the others"
    return [f"research.md: only {own} link to the competitor's own site: {names} do not. "
            f"At least {LEAST_COMPETITORS} are needed. {more}"]


def directions(record: Record) -> dict[str, str]:
    return sections(read(record.work / "directions.md"))


def need_directions(record: Record) -> list[str]:
    found = directions(record)
    if len(found) != 3:
        return [f"directions.md: write exactly 3 directions as `## name` (found {len(found)})"]
    problems = [f"directions.md: `{name}` needs at least 25 words" for name, text in found.items()
                if len(text.split()) < 25]
    for name, text in found.items():
        for label, known in (("Type", TYPES), ("Layout", LAYOUTS)):
            line = re.search(rf"^{label}:\s*(.+)$", text, re.MULTILINE)
            if not line or not line[1].lower().startswith(known) or len(line[1].split()) < 5:
                problems.append(f"directions.md: `{name}` needs a line `{label}: ...` that starts with "
                                f"one of {', '.join(known)}, then says why")
        problems += _against_brief(record, name, text)
    return problems or _sketch_problems(record, list(found))


def _against_brief(record: Record, name: str, text: str) -> list[str]:
    """Every direction answers each thing the brief wants to avoid."""
    problems = []
    for number, thing in enumerate(papers.avoid(record.work), 1):
        line = re.search(rf"^Avoid {number}:\s*(.+)$", text, re.MULTILINE)
        if not line or len(line[1].split()) < 3:
            problems.append(f"directions.md: `{name}` needs a line `Avoid {number}: ...` that says how it "
                            f"stays away from: {thing}")
        elif line[1].lower().startswith("breaks"):
            problems.append(f"directions.md: `{name}` breaks the brief ({thing}); change the direction, "
                            "or go `back brief` and let the user change that line")
    return problems


def _refused_before(record: Record, look: dict[str, Any]) -> list[str]:
    """Directions the user already said no to, by name or by drawing."""
    refused = record.data.get("refused_directions") or {}
    names = {name.casefold() for name in refused}
    return sorted(name for name, drawing in (look.get("drawings") or {}).items()
                  if name.casefold() in names or drawing in refused.values())


def refuse(record: Record) -> None:
    """Remember what the user said no to, so it is not offered again."""
    if record.stage == "ideas":
        record.data["refused_ideas"] = digest(record.work / "ideas.py")
    else:
        record.data.setdefault("refused_directions", {}).update(
            record.looks("directions")[-1].get("drawings") or {})
    record.save()


def _sketch_problems(record: Record, names: list[str]) -> list[str]:
    looks = record.looks("directions")
    if looks and looks[-1]["seal"] != _directions_seal(record):
        return ["directions.md or directions.py changed since the sketches were seen; "
                "make them agree, then run `look directions`"]
    if not looks:
        return ["the user cannot choose from words: sketch the 3 directions in logo/directions.py, "
                "then run `look directions`"]
    if sorted(looks[-1]["names"]) != sorted(names):
        return [f"directions.py must sketch exactly these: {', '.join(names)}"]
    again = _refused_before(record, looks[-1])
    if again:
        return [f"the user already refused: {', '.join(again)}; make new directions with new sketches"]
    return list(looks[-1]["faults"])


def need_ideas(record: Record) -> list[str]:
    looks = record.looks("ideas")
    if not looks or looks[-1]["seal"] != digest(record.work / "ideas.py"):
        return ["draw the ideas in logo/ideas.py, then run `look ideas`"]
    if looks[-1]["seal"] == record.data.get("refused_ideas"):
        return ["the user refused these ideas; draw new ones, then run `look ideas`"]
    last = looks[-1]
    different = len(last["names"]) - len(last["notes"]) - len(last["faults"])
    if different < LEAST_IDEAS:
        return [f"{different} different ideas; at least {LEAST_IDEAS} are needed",
                *last["faults"], *last["notes"]]
    return []


def drawn(record: Record) -> list[str]:
    """Letters of the logos to draw: one per idea the user kept."""
    return list(LETTERS[:len(record.data["shortlist"])])


def need_draw(record: Record) -> list[str]:
    problems = [p for name in drawn(record) for p in _look_problems(record, name)]
    if problems:
        return problems
    logos = {name: built(record, name)[0].logo for name in drawn(record)}
    return [f"{a} and {b} look the same; make them really different"
            for a, b in alike(logos, "primary", "symbol")]


def need_refine(record: Record) -> list[str]:
    problems = _look_problems(record, "final")
    if not problems and built(record, "final")[1] == built(record, record.data["picked"])[1]:
        return ["final: nothing was refined since the pick"]
    return problems


def _complete(rows: Any, fields: tuple[str, ...], least: int) -> bool:
    return isinstance(rows, list) and len(rows) >= least and all(
        isinstance(row, dict) and all(str(row.get(f) or "").strip() for f in fields) for row in rows)


def _system_shape(system: Any) -> list[str]:
    found = system if isinstance(system, dict) else {}
    problems = [f"system.json: `{key}` needs {least}+ entries with {', '.join(fields)}"
                for key, fields, least in (("colours", ("name", "hex", "role"), 2),
                                           ("fonts", ("name", "role", "licence"), 1))
                if not _complete(found.get(key), fields, least)]
    rules = found.get("rules")
    if not isinstance(rules, list) or len(rules) < 3:
        problems.append("system.json: `rules` needs at least 3 short rules")
    return problems


def need_system(record: Record) -> list[str]:
    path = record.work / "system.json"
    try:
        system = json.loads(read(path) or "{}")
    except ValueError as error:
        return [f"system.json is not valid JSON: {error}"]
    problems = _system_shape(system)
    if problems:
        return problems
    codes = {str(c["hex"]).lower() for c in system["colours"]}
    problems = [f"system.json: {code} is not a #rrggbb colour" for code in codes if not HEX.match(code)]
    if problems:
        return problems
    used = {colour for art in built(record, "final")[0].logo.values() for colour in art.colours}
    problems = [f"system.json: the logo uses {c}, which is not listed" for c in sorted(used - codes)]
    if not any(ratio >= 4.5 for _, _, ratio in kit.pairs(system)):
        problems.append("system.json: no two colours are readable together (4.5:1); add one")
    return problems


def deliver(record: Record) -> list[str]:
    final, _ = built(record, "final")
    system = json.loads(read(record.work / "system.json"))
    folder = record.work / "kit"
    if folder.exists():
        shutil.rmtree(folder)
    return kit.build(str(record.data["name"]), final.idea, final.logo, system, folder)


# --- questions ---------------------------------------------------------

@dataclass
class Question:
    text: str
    options: list[str]
    shown: list[pathlib.Path]
    several: bool = False
    made_by: list[pathlib.Path] = field(default_factory=list)


def ask_brief(record: Record, keep: list[str]) -> Question:
    del keep
    return Question("Is this logo brief right?", ["Yes, start", "Change it"],
                    [record.work / "brief.md"])


def ask_directions(record: Record, keep: list[str]) -> Question:
    del keep
    names = record.looks("directions")[-1]["names"]
    return Question("Which direction should the logo follow?",
                    [*(name if name.isascii() else f"{i}. {name}" for i, name in enumerate(names, 1)),
                     "None, try again"],
                    [record.work / "sheets" / "directions.png", record.work / "directions.md"],
                    made_by=[record.work / "directions.py"])


def ask_ideas(record: Record, keep: list[str]) -> Question:
    names = record.looks("ideas")[-1]["names"]
    chosen = [name for key in keep for name in names if name == key or name.split(" ")[0] == key]
    if not 1 <= len(chosen) <= 3 or len(chosen) != len(keep):
        raise ScriptError('name your 1 to 3 strongest ideas: ask --keep "03,07,11"')
    return Question("Which ideas should I draw properly?", [*chosen, "None, try again"],
                    [record.work / "sheets" / "ideas.png"], True, [record.work / "ideas.py"])


def ask_pick(record: Record, keep: list[str]) -> Question:
    del keep
    logos = {name: built(record, name)[0].logo for name in drawn(record)}
    sheet = record.work / "sheets" / "pick.png"
    contact({n: logo["primary"].svg(0.1) for n, logo in logos.items()}, columns=3,
            title="Which logo should I finish?", size=(460, 380),
            tiny={n: logo["small"].svg() for n, logo in logos.items()}).save(sheet)
    return Question("Which logo should I finish?", [*logos, "None, try again"],
                    [sheet, _in_use(record.work / "sheets" / "pick-in-use.png",
                                    {n: _for_use(logo) for n, logo in logos.items()},
                                    "The same logos in use"),
                     *(record.work / f"build/{n}/primary.svg" for n in logos)])


def ask_refine(record: Record, keep: list[str]) -> Question:
    del keep
    logo = built(record, "final")[0].logo
    used = _in_use(record.work / "sheets" / "final-in-use.png",
                   {"Final": _for_use(logo)}, "In use")
    sheet = record.work / "sheets" / f"final-{len(record.looks('final'))}.png"
    return Question("Is this the final logo?", ["Yes, final", "Change it"],
                    [used, sheet, record.work / "build/final/primary.svg"])


@dataclass
class Stage:
    name: str
    lesson: str
    make: str
    need: Callable[[Record], list[str]]
    ask: Callable[[Record, list[str]], Question] | None = None


def nothing(record: Record) -> list[str]:
    del record
    return []


STAGES = (
    Stage("brief", "1-brief.md", "logo/brief.md", need_brief, ask_brief),
    Stage("research", "2-research.md", "logo/research.md", need_research),
    Stage("directions", "3-directions.md", "logo/directions.md and logo/directions.py, then look directions",
          need_directions, ask_directions),
    Stage("ideas", "4-ideas.md", "logo/ideas.py, then look ideas", need_ideas, ask_ideas),
    Stage("draw", "5-draw.md", "logo/marks/A.py (B.py, C.py), with look A after each change",
          need_draw),
    Stage("pick", "6-review.md", "nothing new: review, then ask the user", need_draw, ask_pick),
    Stage("refine", "7-refine.md", "logo/final.py, with look final after each change",
          need_refine, ask_refine),
    Stage("system", "8-system.md", "logo/system.json", need_system),
    Stage("deliver", "9-deliver.md", "nothing: code builds the kit", nothing),
    Stage("done", "9-deliver.md", "nothing", nothing),
)
NAMES = [stage.name for stage in STAGES]


def current(record: Record) -> Stage:
    return STAGES[NAMES.index(record.stage)]


def accept(record: Record, chosen: list[str]) -> None:
    """Carry the user's answer into the job."""
    if record.stage == "directions":
        record.data["direction"] = chosen[0]
    elif record.stage == "ideas":
        record.data["shortlist"] = chosen
    elif record.stage == "pick":
        record.data["picked"] = chosen[0]
        shutil.copyfile(record.work / f"marks/{chosen[0]}.py", record.work / "final.py")
        record.data["looks"].pop("final", None)
