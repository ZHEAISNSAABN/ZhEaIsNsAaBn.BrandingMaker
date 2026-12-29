"""One file that tells how a job really went, for the user or a judge."""
from __future__ import annotations

from .record import Record, digest, now
from .stages import sections


def _looks(record: Record) -> list[str]:
    rows = []
    for name, looks in record.data["looks"].items():
        for number, entry in enumerate(looks, 1):
            rows.append(f"- **{name}, look {number}** ({entry['at']}): "
                        f"{len(entry['faults'])} fault(s). {entry.get('fixed') or ('first look' if number == 1 else 'drawn again')}")
            rows += [f"  - {fault}" for fault in entry["faults"]]
    return rows or ["- none yet"]


def write(record: Record) -> str:
    data = record.data
    answers = [f"- **{a['stage']}**: {a['question']} -> {', '.join(a['chosen'])} ({a['source']})"
               for a in data["answers"]] or ["- none yet"]
    papers = []
    for name in ("brief.md", "research.md", "directions.md"):
        path = record.work / name
        if path.is_file():
            papers += [f"### {name}", ""]
            for head, body in sections(path.read_text(encoding="utf-8")).items():
                papers += [f"**{head}**", "", body, ""]
    files = [f"- `{p.relative_to(record.root).as_posix()}` {digest(p)[:16]}"
             for p in sorted(record.work.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    return "\n".join([
        f"# Logo job: {data['name']}", "",
        f"Written by code from the record on {now()}. Stage: **{data['stage']}**.", "",
        "Real taps witnessed by the hook: " + ("yes" if record.hook_seen() else "no hook on this host"),
        "", "## Answers from the user", "", *answers, "", "## Looks and fixes", "", *_looks(record), "",
        "## Papers", "", *papers, "## History", "",
        *(f"- {h['at']} [{h['stage']}] {h['event']}: {h['detail']}" for h in data["history"]), "",
        "## Files", "", *files, ""])
