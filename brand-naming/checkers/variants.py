"""Collision variant expander: generates search variants for knockout.
Retrieval only; guards judge. Arabic romanization variants included."""

import re
import unicodedata

_ARABIC = {0x0629: 0x0647, 0x0649: 0x064A, 0x0640: None}


def normalize(s):
    # Keep in sync with similarity.normalize (sibling import is not
    # recognised as local by the deps gate; a test compares the two).
    marks_split = unicodedata.normalize("NFKD", s or "").lower()
    kept = [c for c in marks_split.translate(_ARABIC) if c.isalnum()]
    return "".join(c for c in kept if not unicodedata.combining(c))


HOMOPHONES = {
    "ph": ["f"],
    "f": ["ph"],
    "c": ["k", "s"],
    "k": ["c"],
    "y": ["i"],
    "i": ["y"],
    "z": ["s"],
    "s": ["z"],
    "v": ["f"],
    "b": ["p"],
    "p": ["b"],
    "g": ["j"],
    "j": ["g"],
}


def respellings(name):
    n = normalize(name)
    out = set()
    for i, ch in enumerate(n):
        for rep in HOMOPHONES.get(ch, []):
            out.add(n[:i] + rep + n[i + 1 :])
    out.add(n.replace("ph", "f"))
    out.add(re.sub(r"(.)\1", r"\1", n))
    return sorted(v for v in out if v and v != n)


def substrings(name):
    parts = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z][a-z]+|[a-z]+|[0-9]+", name or "")
    out = {normalize(p) for p in parts if len(p) > 2}
    if len(parts) > 1:
        out.add("".join(p[0].lower() for p in parts))
    return sorted(out)


def affix_variants(name):
    n = normalize(name)
    return sorted(
        {
            n + s
            for s in ("s", "es", "app", "hq", "labs", "io", "ai", "pro", "get", "try")
        }
        | {p + n for p in ("get", "try", "use", "my")}
    )


def arabic_romanizations(name):
    """Latin name as Arabic speakers may write/search it: p->b, v->f,
    th->t/s/z, ch->sh, g/j swap, vowel length variants."""
    n = normalize(name)
    out = set()
    subs = [
        ("p", "b"),
        ("v", "f"),
        ("th", "t"),
        ("th", "s"),
        ("ch", "sh"),
        ("g", "j"),
        ("j", "g"),
        ("q", "k"),
        ("x", "ks"),
    ]
    for a, b in subs:
        if a in n:
            out.add(n.replace(a, b))
    for v in "aeiou":
        out.add(n.replace(v, v * 2, 1))
    return sorted(v for v in out if v != n)


def expand(name):
    return {
        "exact": normalize(name),
        "respellings": respellings(name),
        "substrings_initials": substrings(name),
        "affix": affix_variants(name),
        "arabic_romanizations": arabic_romanizations(name),
    }
