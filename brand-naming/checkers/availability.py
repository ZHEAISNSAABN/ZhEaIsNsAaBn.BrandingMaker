"""Deterministic availability checkers. Twelve statuses only; unknown honest.
Network fetch injectable for tests. No status is a clearance claim."""

import json
import re
import urllib.error
import urllib.request

STATUSES = {
    "invalid-format",
    "available-verified",
    "not-found-probably-available",
    "taken-active",
    "taken-inactive",
    "reserved/blocked",
    "similar-refused",
    "premium",
    "held-cooldown",
    "unknown",
    "manual-only",
    "not-applicable",
}


def _fetch(url, fetch=None):
    if fetch:
        return fetch(url)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ZhEaIsNsAaBn.BrandingMaker-checker/0.1",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, TimeoutError, OSError):
        return None, ""


def _row(surface, string, status, signal, url):
    assert status in STATUSES
    return {
        "surface": surface,
        "string": string,
        "status": status,
        "raw_signal": signal,
        "url": url,
        "method": "deterministic-checker v0.1",
    }


def check_github(name, fetch=None):
    url = f"https://api.github.com/users/{name}"
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", name or ""):
        return _row("github-user", name, "invalid-format", "format", url)
    code, _ = _fetch(url, fetch)
    if code == 200:
        return _row("github-user", name, "taken-active", "http 200", url)
    if code == 404:
        return _row(
            "github-user",
            name,
            "not-found-probably-available",
            "http 404; claimability unproven",
            url,
        )
    return _row("github-user", name, "unknown", f"http {code}", url)


def check_registry(surface, name, fetch=None):
    urls = {
        "npm": f"https://registry.npmjs.org/{name}",
        "pypi": f"https://pypi.org/pypi/{name}/json",
        "nuget": f"https://api.nuget.org/v3-flatcontainer/{name.lower()}/index.json",
        "crates": f"https://crates.io/api/v1/crates/{name}",
    }
    if surface not in urls:
        return _row(surface, name, "not-applicable", "unknown surface", "")
    url = urls[surface]
    code, _ = _fetch(url, fetch)
    if code == 200:
        return _row(surface, name, "taken-active", "http 200", url)
    if code == 404:
        return _row(
            surface,
            name,
            "not-found-probably-available",
            "http 404; claimability unproven",
            url,
        )
    return _row(surface, name, "unknown", f"http {code}", url)


def check_domain_rdap(domain, fetch=None):
    url = f"https://rdap.org/domain/{domain}"
    if not re.fullmatch(
        r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z]{2,})+", (domain or "").lower()
    ):
        return _row("domain-rdap", domain, "invalid-format", "format", url)
    code, body = _fetch(url, fetch)
    if code == 200:
        st = "taken-active"
        try:
            statuses = json.loads(body).get("status", [])
            if any("hold" in s or "redemption" in s for s in statuses):
                st = "held-cooldown"
            elif any("inactive" in s for s in statuses):
                st = "taken-inactive"
        except (ValueError, AttributeError, TypeError):
            statuses = []
        return _row("domain-rdap", domain, st, "rdap 200", url)
    if code == 404:
        return _row(
            "domain-rdap",
            domain,
            "not-found-probably-available",
            "rdap 404; premium/reserved unproven",
            url,
        )
    return _row("domain-rdap", domain, "unknown", f"http {code}", url)
