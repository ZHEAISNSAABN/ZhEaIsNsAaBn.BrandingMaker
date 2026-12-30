"""One file that tells how a job really went, for the user or a judge."""
from __future__ import annotations

import datetime

from .looking import shapes_drawn
from .papers import sections
from .record import Record, digest, now


def _pace(record: Record) -> list[str]:
    """Many looks are not many drawings, and a look of ten seconds is not a look."""
    rows = []
    for name in [name for name in record.looked_at() if len(name) == 1]:
        times = [datetime.datetime.fromisoformat(entry["at"]) for entry in record.looks(name)]
        gaps = sorted((b - a).total_seconds() for a, b in zip(times, times[1:]))
        middle = f", usually {gaps[len(gaps) // 2]:.0f} seconds apart" if gaps else ""
        rows.append(f"- **{name}**: {len(times)} looks, {shapes_drawn(record, name)} different shapes{middle}")
    return rows


def _looks(record: Record) -> list[str]:
    rows = _pace(record)
    for name in record.looked_at():
        for number, entry in enumerate(record.looks(name), 1):
            rows.append(f"- **{name}, look {number}** ({entry['at']}): "
                        f"{len(entry['faults'])} fault(s). {entry.get('fixed') or ('first look' if number == 1 else 'drawn again')}")
            rows += [f"  - {fault}" for fault in entry["faults"]]
            rows += [f"  - {note}" for note in entry.get("notes", []) if "on purpose:" in note]
    return rows or ["- none yet"]


def _research(record: Record) -> list[str]:
    proof = record.data.get("research")
    if not proof:
        return ["- not proven yet"]
    rivals = proof.get("rivals") or {}
    return [f"- SearchUnsearchable {proof['skill']}: {proof['searches']} searches, "
            f"{proof['pages']} pages opened",
            f"- Goal depth {proof['depth']}, reached {proof['reached']} ({proof['result']})",
            f"- Log {proof['log'][:16]}, {proof['seen_by']}",
            *([f"- Competitors: own sites opened: {rivals['own']}, seen as a picture: {rivals['pictures']}, "
               f"known from page text only: {rivals['text']}"] if rivals else [])]


def _shown(record: Record) -> list[str]:
    """Every set the user was asked about, the refused ones too."""
    rows = []
    for entry in record.data.get("shown", []):
        name = f"{entry['stage']}-{entry['number']}"
        folder = record.work / "shown" / name
        changed = [file for file, seal in entry["files"].items() if digest(folder / file) != seal]
        rows.append(f"- {entry['stage']} {entry['number']}: {', '.join(entry['options'])} -> "
                    f"{entry['answer'] or 'not answered'} (`logo/shown/{name}`)"
                    + (f"; changed since: {', '.join(changed)}" if changed else ""))
    return rows or ["- nothing yet"]


def _papers(record: Record) -> list[str]:
    """What was written: by heading for the long papers, line by line for the short ones."""
    rows = []
    for name in ("brief.md", "research.md", "words.md"):
        path = record.work / name
        if path.is_file():
            rows += [f"### {name}", ""]
            for head, body in sections(path.read_text(encoding="utf-8")).items():
                rows += [f"**{head}**", "", body, ""]
    for path in [*sorted((record.work / "rooms").glob("*/notes.md")), record.work / "choice.md"]:
        if path.is_file():
            rows += [f"### {path.relative_to(record.work).as_posix()}", "",
                     *(f"- {line}" for line in path.read_text(encoding="utf-8").splitlines() if line.strip()), ""]
    return rows


def write(record: Record) -> str:
    data = record.data
    answers = [f"- **{a['stage']}**: {a['question']} -> {', '.join(a['chosen'])} ({a['source']})"
               for a in data["answers"]] or ["- none yet"]
    files = [f"- `{p.relative_to(record.root).as_posix()}` {digest(p)[:16]}"
             for p in sorted(record.work.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    return "\n".join([
        f"# Logo job: {data['name']}", "",
        f"Written by code from the record on {now()}. Stage: **{data['stage']}**.", "",
        "Real taps witnessed by the hook: " + ("yes" if record.hook_seen() else "no hook on this host"),
        "", "## Answers from the user", "", *answers, "", "## Shown to the user", "", *_shown(record), "", "## Research", "", *_research(record), "", "## Looks and fixes", "", *_looks(record), "",
        "## Papers", "", *_papers(record), "## History", "",
        *(f"- {h['at']} [{h['stage']}] {h['event']}: {h['detail']}" for h in data["history"]), "",
        "## Files", "", *files, ""])
