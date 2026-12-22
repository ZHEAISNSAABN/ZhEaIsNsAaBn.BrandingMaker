"""Priority, docketing, watch-acquiescence clocks. Dates ISO; computation only,
legal rules labelled provisional until primary source per market."""
import datetime


def _d(s):
    return datetime.date.fromisoformat(s)


def paris_priority(first_filing, today):
    deadline = _d(first_filing) + datetime.timedelta(days=182)
    return {"first_filing": first_filing, "priority_deadline_approx": deadline.isoformat(),
            "days_left": (deadline - _d(today)).days,
            "status": "provisional-approx-6-months-verify-office"}


def docket(anchor_kind, anchor_date, months, today, grace_months=0):
    """Anchor kind must be explicit: filing/registration/receipt/issuance."""
    if anchor_kind not in ("filing", "registration", "receipt", "issuance", "awareness"):
        raise ValueError("anchor_kind required explicit")
    a = _d(anchor_date)
    month = a.month - 1 + months
    due = a.replace(year=a.year + month // 12, month=month % 12 + 1)
    return {"anchor_kind": anchor_kind, "anchor_date": anchor_date, "due": due.isoformat(),
            "grace_months_separate": grace_months, "days_left": (due - _d(today)).days,
            "grace_is_not_deadline": True}


def watch_escalation(awareness_date, today, acted=False):
    days = (_d(today) - _d(awareness_date)).days
    return {"awareness_date": awareness_date, "days_known": days, "acted": acted,
            "acquiescence_risk": "high" if days >= 1460 and not acted else
            "medium" if days >= 730 and not acted else "low",
            "rule": "report-only forbidden; escalate to proceedings decision",
            "status": "provisional-per-jurisdiction"}
