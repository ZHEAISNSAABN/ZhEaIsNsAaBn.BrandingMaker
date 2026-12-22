"""Dirty-list checker. Boundary-aware: whole-name and morpheme-boundary
substring hits; innocent embedding (Scunthorpe class) flagged lower.
Seed: words/cuss MIT (en, ar-latn), sureness 0-2, not severity.
List never clears; native-speaker finalist check decides.
"""
import json
import pathlib
import re

_DIR = pathlib.Path(__file__).resolve().parents[1] / "knowledge" / "dirty"


def load_cells():
    cells = {}
    for path in sorted(_DIR.glob("*.json")):
        cells[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return cells


def normalize(name):
    return re.sub(r"[^a-z]", "", name.lower())


def check(name, cells=None):
    cells = cells if cells is not None else load_cells()
    norm = normalize(name)
    hits = []
    for cell, words in cells.items():
        for word, sureness in words.items():
            w = normalize(word)
            if not w or sureness == 0:
                continue
            if norm == w:
                hits.append({"cell": cell, "word": word, "sureness": sureness, "kind": "exact"})
            elif len(w) >= 4 and (norm.startswith(w) or norm.endswith(w)):
                hits.append({"cell": cell, "word": word, "sureness": sureness, "kind": "boundary"})
            elif len(w) >= 5 and w in norm:
                hits.append({"cell": cell, "word": word, "sureness": sureness, "kind": "embedded"})
    return {"name": name, "hits": hits,
            "verdict": "kill-review" if any(h["kind"] in ("exact", "boundary") and h["sureness"] == 2
                                            for h in hits) else ("flag" if hits else "no-hit")}
