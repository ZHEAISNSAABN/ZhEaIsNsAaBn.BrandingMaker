"""Similarity signals for collision retrieval. Signals, not judgment."""

import re
import unicodedata

_AR_FOLD = str.maketrans({"\u0629": "\u0647", "\u0649": "\u064a", "\u0640": None})


def normalize(s):
    """Letters and digits of any script, folded for comparison.

    NFKD plus dropping marks removes accents, tashkeel and hamza
    seats; ta marbuta, alef maksura and tatweel need the map."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "".join(c for c in s.lower().translate(_AR_FOLD) if c.isalnum())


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


def _nysiis_prefix(s):
    for old, new in (("MAC", "MCC"), ("KN", "NN"), ("K", "C"), ("PH", "FF"),
                     ("PF", "FF"), ("SCH", "SSS")):
        if s.startswith(old):
            return new + s[len(old):]
    return s


def _nysiis_suffix(s):
    if s.endswith(("EE", "IE")):
        return s[:-2] + "Y"
    if s.endswith(("DT", "RT", "RD", "NT", "ND")):
        return s[:-2] + "D"
    return s


def _nysiis_vowel_or_simple(s, i):
    if s.startswith("EV", i):
        return "AF"
    if s[i] in "AEIOU":
        return "A"
    return {"Q": "G", "Z": "S", "M": "N"}.get(s[i], "")


def _nysiis_step(s, i, prev):
    """Replacement for the text at i; same length as what it covers."""
    simple = _nysiis_vowel_or_simple(s, i)
    if simple:
        return simple
    for old, new in (("KN", "NN"), ("K", "C"), ("SCH", "SSS"), ("PH", "FF")):
        if s.startswith(old, i):
            return new
    vowels = "AEIOU"
    if s[i] == "H" and (prev not in vowels or s[i + 1:i + 2] not in tuple(vowels)):
        return prev
    if s[i] == "W" and prev in vowels:
        return prev
    return s[i]


def _nysiis_tail(key):
    if len(key) > 1 and key.endswith("S"):
        key = key[:-1]
    if key.endswith("AY"):
        key = key[:-2] + "Y"
    if len(key) > 1 and key.endswith("A"):
        key = key[:-1]
    return key


def nysiis(s):
    """NYSIIS code (Latin letters only; "" for any other script)."""
    s = re.sub(r"[^A-Z]", "", normalize(s).upper())
    if not s:
        return ""
    s = _nysiis_suffix(_nysiis_prefix(s))
    key, i = s[0], 1
    while i < len(s):
        step = _nysiis_step(s, i, s[i - 1])
        s = s[:i] + step + s[i + len(step):]
        for char in step:
            if char != key[-1]:
                key += char
        i += len(step)
    return _nysiis_tail(key)


def _same_code(encode, a, b):
    return bool(encode(a)) and encode(a) == encode(b)


def signals(candidate, other):
    a, b = normalize(candidate), normalize(other)
    return {
        "candidate": candidate,
        "other": other,
        "normalized_equal": bool(a) and a == b,
        "edit_distance": edit_distance(candidate, other),
        "bigram_overlap": round(ngram_overlap(candidate, other), 3),
        "soundex_equal": _same_code(soundex, candidate, other),
        "nysiis_equal": _same_code(nysiis, candidate, other),
        "substring": bool(a and b) and (a in b or b in a),
    }
