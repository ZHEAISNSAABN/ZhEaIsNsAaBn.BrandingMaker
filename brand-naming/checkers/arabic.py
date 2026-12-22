"""Arabic Unicode normalization + paradigm sheet skeleton. Normalization is
search equivalence, merge-risk per rule; native check still decides."""
import re
import unicodedata

_MAP = {"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ؤ": "و", "ئ": "ي"}


def normalize_ar(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\u064b-\u0652\u0640]", "", text)  # tashkeel, tatweel
    return "".join(_MAP.get(ch, ch) for ch in text).strip()


def paradigm_sheet(name_ar, name_latn):
    return {"name_ar": name_ar, "name_latn": name_latn,
            "normalized_ar": normalize_ar(name_ar),
            "required_native_fields": ["definiteness_agreement", "gender", "plural",
                                       "dual", "diminutive", "nisba", "acronym_type",
                                       "head_noun", "imperative_gendering",
                                       "euphemism_check", "white_dialect_read"],
            "status": "incomplete-until-native-filled"}


def definiteness_flag(words_ar):
    """Two-word name, second word definite generic risk flag only."""
    if len(words_ar) != 2:
        return {"flag": False, "reason": "not-two-word"}
    second_definite = words_ar[1].startswith("ال")
    return {"flag": second_definite, "reason": "verify-generic-vs-unique-reference",
            "status": "flag-only-native-decides"}
