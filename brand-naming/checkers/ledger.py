"""Attractor ledger: count roots/coinages across runs; repeat = obviousness."""
import collections
import json
import pathlib


def record(path, run_id, candidates):
    """candidates: list of dicts name/root. Append run, return counts."""
    p = pathlib.Path(path)
    raw = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"runs": []}
    if not isinstance(raw, dict) or not isinstance(raw.get("runs"), list):
        raise ValueError("invalid ledger schema")
    data = {"runs": [r for r in raw["runs"] if isinstance(r, dict)
                      and isinstance(r.get("run_id"), str)
                      and isinstance(r.get("candidates"), list)]}
    if any(r["run_id"] == run_id for r in data["runs"]):
        raise ValueError("duplicate run_id")
    data["runs"].append({"run_id": run_id, "candidates": candidates})
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return counts(data)


def counts(data):
    roots = collections.Counter()
    names = collections.Counter()
    for run in data["runs"]:
        for c in run["candidates"]:
            roots[c["root"].lower()] += 1
            names[c["name"].lower()] += 1
    return {"roots": dict(roots), "names": dict(names),
            "attractors": sorted(r for r, n in roots.items() if n >= 2),
            "repeat_coinages": sorted(n for n, c in names.items() if c >= 2)}


def penalty(root, data):
    n = counts(data)["roots"].get(root.lower(), 0)
    return {"root": root, "seen": n, "obviousness": "high" if n >= 3 else "medium" if n == 2 else "low",
            "deep_search_required": n >= 2}
