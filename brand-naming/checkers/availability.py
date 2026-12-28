"""Deterministic availability checkers. Twelve statuses only; unknown honest.
Network fetch injectable for tests. No status is a clearance claim."""

import functools
import http.client
import json
import re
import urllib.error
import urllib.parse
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
    except (OSError, http.client.HTTPException, ValueError):
        return None, ""


RDAP_BOOTSTRAP = "https://data.iana.org/rdap/dns.json"


def _parse_rdap_tlds(code, body):
    if code != 200:
        return None
    try:
        services = json.loads(body)["services"]
        return frozenset(tld.lower() for entry in services for tld in entry[0])
    except (ValueError, KeyError, TypeError, IndexError):
        return None


@functools.lru_cache(maxsize=1)
def _live_rdap_tlds():
    return _parse_rdap_tlds(*_fetch(RDAP_BOOTSTRAP))


def _rdap_tlds(fetch=None):
    """TLDs with a known RDAP server, or None when the list is unavailable."""
    return _parse_rdap_tlds(*fetch(RDAP_BOOTSTRAP)) if fetch else _live_rdap_tlds()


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
    url = f"https://api.github.com/users/{urllib.parse.quote(name or '', safe='')}"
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
    quoted = urllib.parse.quote(name or "", safe="")
    urls = {
        "npm": f"https://registry.npmjs.org/{quoted}",
        "pypi": f"https://pypi.org/pypi/{quoted}/json",
        "nuget": f"https://api.nuget.org/v3-flatcontainer/{quoted.lower()}/index.json",
        "crates": f"https://crates.io/api/v1/crates/{quoted}",
    }
    if surface not in urls:
        return _row(surface, name, "not-applicable", "unknown surface", "")
    url = urls[surface]
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?", name or ""):
        return _row(surface, name, "invalid-format", "format", "")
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


def _ascii_domain(domain):
    """Lower-case ASCII (punycode) form, or "" when not a domain name."""
    try:
        text = (domain or "").strip().encode("idna").decode("ascii").lower()
    except UnicodeError:
        return ""
    label = r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?"
    tld = r"(?:[a-z]{2,}|xn--[a-z0-9-]+)"
    return text if re.fullmatch(rf"(?:{label}\.)+{tld}", text) else ""


def _domain_row_200(domain, body, url):
    status = "taken-active"
    try:
        flags = json.loads(body).get("status", [])
    except (ValueError, AttributeError):
        flags = []
    if any("hold" in flag or "redemption" in flag for flag in flags):
        status = "held-cooldown"
    elif any("inactive" in flag for flag in flags):
        status = "taken-inactive"
    return _row("domain-rdap", domain, status, "rdap 200", url)


def check_domain_rdap(domain, fetch=None):
    ascii_domain = _ascii_domain(domain)
    if not ascii_domain:
        return _row("domain-rdap", domain, "invalid-format", "format", "")
    url = f"https://rdap.org/domain/{ascii_domain}"
    code, body = _fetch(url, fetch)
    if code == 200:
        return _domain_row_200(domain, body, url)
    if code == 404:
        # rdap.org also answers 404 for TLDs it has no server for.
        tlds = _rdap_tlds(fetch)
        if tlds is None or ascii_domain.rsplit(".", 1)[1] not in tlds:
            return _row("domain-rdap", domain, "unknown",
                        "rdap 404; TLD not confirmed in the RDAP registry", url)
        return _row(
            "domain-rdap",
            domain,
            "not-found-probably-available",
            "rdap 404; premium/reserved unproven",
            url,
        )
    return _row("domain-rdap", domain, "unknown", f"http {code}", url)


def normalize_registry(surface, name):
    """Per-registry normalization collisions: PyPI ._- + case collapse,
    crates -/_ + case, npm lowercase, NuGet case-insensitive."""
    n = (name or "").lower()
    if surface == "pypi":
        return re.sub(r"[-_.]+", "-", n)
    if surface == "crates":
        return n.replace("_", "-")
    return n


def domain_pricing(tld, fetch=None):
    """Porkbun keyless TLD list pricing (reference, not a quote).
    Premium status per-domain needs account key: stays unknown here."""
    url = "https://api.porkbun.com/api/json/v3/pricing/get"
    code, body = _fetch(url, fetch)
    if code != 200:
        return {"tld": tld, "status": "unknown", "signal": f"http {code}", "url": url}
    try:
        pricing = json.loads(body).get("pricing", {}).get(tld.lstrip("."), {})
    except (ValueError, AttributeError):
        pricing = {}
    if not pricing:
        return {
            "tld": tld,
            "status": "unknown",
            "signal": "tld not in pricing list",
            "url": url,
        }
    return {
        "tld": tld,
        "status": "priced-reference",
        "registration": pricing.get("registration"),
        "renewal": pricing.get("renewal"),
        "premium": "unknown-needs-registrar-check",
        "url": url,
    }


def surface_checklist(name, tlds=("com", "dev"), fetch=None):
    """Every brief surface gets a cell: checked status or explicit
    not-checked/manual-only. Handles/stores have no official checker:
    public-search evidence + confirm-at-signup, never guarantee."""
    rows = [check_github(name, fetch)]
    for surface in ("npm", "pypi", "nuget", "crates"):
        rows.append(check_registry(surface, normalize_registry(surface, name), fetch))
    for tld in tlds:
        rows.append(check_domain_rdap(f"{name.lower()}.{tld}", fetch))
    for surface in (
        "x-handle",
        "instagram-handle",
        "youtube-handle",
        "apple-store-title",
        "play-store-title",
    ):
        rows.append(
            _row(
                surface,
                name,
                "manual-only",
                "no official checker; public search + confirm-at-signup",
                "",
            )
        )
    return {
        "name": name,
        "rows": rows,
        "pricing": [domain_pricing(t, fetch) for t in tlds],
    }
