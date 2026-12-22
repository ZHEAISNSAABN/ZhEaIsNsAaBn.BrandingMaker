"""Similarity signals for collision retrieval. Signals, not judgment."""

import re
import unicodedata


def normalize(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def edit_distance(a, b):
    a, b = normalize(a), normalize(b)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ngram_overlap(a, b, n=2):
    def grams(s):
        s = normalize(s)
        return {s[i : i + n] for i in range(max(0, len(s) - n + 1))}

    ga, gb = grams(a), grams(b)
    return len(ga & gb) / len(ga | gb) if ga and gb else 0.0


def soundex(s):
    s = re.sub(r"[^A-Z]", "", (s or "").upper())
    if not s:
        return ""
    codes = {
        **dict.fromkeys("BFPV", "1"),
        **dict.fromkeys("CGJKQSXZ", "2"),
        **dict.fromkeys("DT", "3"),
        "L": "4",
        **dict.fromkeys("MN", "5"),
        "R": "6",
    }
    out, prev = [s[0]], codes.get(s[0], "")
    for c in s[1:]:
        code = codes.get(c, "")
        if code and code != prev:
            out.append(code)
        if c not in "HW":
            prev = code
    return ("".join(out) + "000")[:4]


def signals(candidate, other):
    return {
        "candidate": candidate,
        "other": other,
        "normalized_equal": normalize(candidate) == normalize(other),
        "edit_distance": edit_distance(candidate, other),
        "bigram_overlap": round(ngram_overlap(candidate, other), 3),
        "soundex_equal": bool(soundex(candidate))
        and soundex(candidate) == soundex(other),
        "substring": normalize(candidate) in normalize(other)
        or normalize(other) in normalize(candidate),
    }
