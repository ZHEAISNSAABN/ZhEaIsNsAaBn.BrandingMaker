"""Dirty-list checker. Boundary-aware: whole-name and morpheme-boundary
substring hits; innocent embedding (Scunthorpe class) flagged lower.
Seed: words/cuss MIT (en, ar-latn), sureness 0-2, not severity.
Flag terms (regulated, claim, sacred) are authored and only ever flag.
A name in a script no profanity list covers is "unknown", never "no-hit".
List never clears; native-speaker finalist check decides.
"""
import json
import pathlib
import re
import unicodedata

_KNOWLEDGE = pathlib.Path(__file__).resolve().parents[1] / "knowledge"
_DIR = _KNOWLEDGE / "dirty"
_AR_FOLD = str.maketrans({"\u0629": "\u0647", "\u0649": "\u064a", "\u0640": None})
_TOKENS = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[^\W\d_a-zA-Z]+")


def load_cells():
    cells = {}
    for path in sorted(_DIR.glob("*.json")):
        cells[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return cells


def load_flag_terms():
    return json.loads((_KNOWLEDGE / "flag-terms.json").read_text(encoding="utf-8"))


def normalize(name):
    """Digits stay: they are letters in Franco-Arabic (3, 7, 9)."""
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return "".join(c for c in text.lower().translate(_AR_FOLD) if c.isalnum())


def scripts(text):
    """First word of each letter's Unicode name: LATIN, ARABIC, ..."""
    return {unicodedata.name(c, "UNKNOWN").split()[0] for c in text if c.isalpha()}


def _kind(norm, word):
    if norm == word:
        return "exact"
    if len(word) >= 4 and (norm.startswith(word) or norm.endswith(word)):
        return "boundary"
    if len(word) >= 5 and word in norm:
        return "embedded"
    return None


def _profanity_hits(norm, cells):
    rows = [(cell, word, sureness, normalize(word))
            for cell, words in cells.items() for word, sureness in words.items()]
    hits = [{"cell": cell, "word": word, "sureness": sureness, "kind": _kind(norm, w)}
            for cell, word, sureness, w in rows if w and sureness]
    return [hit for hit in hits if hit["kind"]]


def _flag_hits(name, terms):
    """Whole tokens, or a longer term at the edge of the joined name."""
    norm = normalize(name)
    tokens = {normalize(t) for t in _TOKENS.findall(name)}
    pairs = [(cell, word, normalize(word)) for cell, words in terms.items() for word in words]
    return [{"cell": cell, "word": word, "kind": "flag-term"} for cell, word, w in pairs
            if w in tokens or (len(w) >= 5 and (norm.startswith(w) or norm.endswith(w)))]


def _verdict(hits, uncovered):
    if any(h["kind"] in ("exact", "boundary") and h["sureness"] == 2 for h in hits):
        return "kill-review"
    if hits:
        return "flag"
    return "unknown" if uncovered else "no-hit"


def check(name, cells=None, flag_terms=None):
    cells = cells if cells is not None else load_cells()
    terms = flag_terms if flag_terms is not None else load_flag_terms()
    covered = set().union(*(scripts("".join(words)) for words in cells.values()))
    uncovered = sorted(scripts(name) - covered)
    hits = _profanity_hits(normalize(name), cells) + _flag_hits(name, terms)
    return {"name": name, "hits": hits, "scripts_without_list": uncovered,
            "empty_cells": sorted(cell for cell, words in terms.items() if not words),
            "verdict": _verdict(hits, uncovered)}
