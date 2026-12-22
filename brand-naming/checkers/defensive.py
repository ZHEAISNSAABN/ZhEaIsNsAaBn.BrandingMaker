"""Defensive claim list: typo + phonetic + model-hallucinated plausible forms.
Generation only; availability checker/search decides each form."""


def claim_list(name, hallucinated=None):
    base = name.lower()
    forms = {base}
    for i in range(len(base) - 1):  # transpositions
        forms.add(base[:i] + base[i + 1] + base[i] + base[i + 2:])
    for a, b in [("ph", "f"), ("c", "k"), ("z", "s"), ("i", "y"), ("ee", "e")]:
        if a in base:
            forms.add(base.replace(a, b))
    for suffix in ("app", "hq", "io", "dev", "labs", "ai"):
        forms.add(base + suffix)
        forms.add(base + "-" + suffix)
    for form in hallucinated or []:
        forms.add(form.lower())
    return {"name": name, "forms": sorted(forms),
            "note": "check each form registries/domains; slopsquat forms included",
            "hallucinated_included": sorted(hallucinated or [])}
