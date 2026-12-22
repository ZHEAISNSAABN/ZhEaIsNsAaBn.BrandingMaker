"""Meaning-orbit: from morpheme glosses build translation/concept search list.
Input glosses supplied by homework pack; search decides conflicts."""


def meaning_orbit(morphemes):
    """morphemes: list dict form/gloss/equivalents(list)."""
    queries = []
    for m in morphemes:
        for eq in m.get("equivalents", []):
            queries.append(f"{eq} brand")
            queries.append(f"{eq} trademark")
        queries.append(f"{m['gloss']} brand name")
    return {"queries": sorted(set(queries)),
            "rule": "meaning equivalents searched legal conflicts, not only crowding",
            "status": "search-required-not-clearance"}
