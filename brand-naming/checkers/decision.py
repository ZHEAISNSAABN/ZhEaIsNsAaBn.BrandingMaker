"""Winner's curse shrinkage + Condorcet cycle detection."""


def shrink(winner_score, pool_mean, noise, candidates):
    """Authored heuristic: more candidates/noise, more shrinkage."""
    factor = min(0.5, noise * candidates / 20)
    return {"reported": winner_score, "shrunk": round(winner_score - factor * (winner_score - pool_mean), 3),
            "factor": round(factor, 3), "label": "authored-heuristic-holdout-remeasure-required"}


def condorcet(pairwise):
    """pairwise: dict (a,b)->winner. Return cycle list or empty."""
    wins = {}
    for (a, b), winner in pairwise.items():
        wins.setdefault(winner, set()).add(b if winner == a else a)
    names = list(wins)
    for a in names:
        for b in wins.get(a, ()):
            for c in wins.get(b, ()):
                if a in wins.get(c, ()):
                    return {"cycle": [a, b, c], "majority_winner": None}
    return {"cycle": [], "majority_winner": max(names, key=lambda x: len(wins[x])) if names else None}
