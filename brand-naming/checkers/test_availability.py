import unittest

from availability import (
    check_domain_rdap,
    check_github,
    check_registry,
    domain_pricing,
    normalize_registry,
    surface_checklist,
)


def fake(code, body="{}"):
    return lambda url: (code, body)


def rdap_404(url):
    """404 for the domain; a bootstrap list that knows only .com."""
    if url.endswith("dns.json"):
        return 200, '{"services": [[["com"], ["https://rdap.example/"]]]}'
    return 404, ""


class T(unittest.TestCase):
    def test_github_taken(self):
        self.assertEqual(check_github("torvalds", fake(200))["status"], "taken-active")

    def test_github_free_is_probably(self):
        self.assertEqual(
            check_github("zz-nope-zz", fake(404))["status"],
            "not-found-probably-available",
        )

    def test_timeout_unknown(self):
        self.assertEqual(check_github("x", fake(None))["status"], "unknown")

    def test_invalid(self):
        self.assertEqual(check_github("-bad-", fake(404))["status"], "invalid-format")

    def test_registry(self):
        self.assertEqual(
            check_registry("npm", "react", fake(200))["status"], "taken-active"
        )

    def test_domain_hold(self):
        self.assertEqual(
            check_domain_rdap(
                "example.com", fake(200, '{"status":["redemption period"] }')
            )["status"],
            "held-cooldown",
        )

    def test_domain_404_unlisted_tld_unknown(self):
        self.assertEqual(
            check_domain_rdap("zz-nope-zz.eg", rdap_404)["status"], "unknown")

    def test_domain_404_without_bootstrap_unknown(self):
        self.assertEqual(
            check_domain_rdap("zz-nope-zz.com", fake(404))["status"], "unknown")

    def test_arabic_and_spaced_names_do_not_crash(self):
        rows = surface_checklist("نور", fetch=rdap_404)["rows"]
        by_surface = {row["surface"]: row for row in rows}
        self.assertEqual(by_surface["npm"]["status"], "invalid-format")
        self.assertIn("xn--", by_surface["domain-rdap"]["url"])
        rows = surface_checklist("my brand", fetch=rdap_404)["rows"]
        self.assertEqual({r["status"] for r in rows if r["surface"] == "domain-rdap"},
                         {"invalid-format"})

    def test_domain_404_probably(self):
        self.assertEqual(
            check_domain_rdap("zz-nope-zz.com", rdap_404)["status"],
            "not-found-probably-available",
        )


if __name__ == "__main__":
    unittest.main()


class UpgradeTest(unittest.TestCase):
    def test_normalize_collisions(self):
        self.assertEqual(normalize_registry("pypi", "Foo_Bar.Baz"), "foo-bar-baz")
        self.assertEqual(normalize_registry("crates", "Foo_Bar"), "foo-bar")

    def test_pricing_reference_premium_unknown(self):
        body = '{"pricing": {"com": {"registration": "10.37", "renewal": "10.37"}}}'
        row = domain_pricing("com", fetch=lambda url: (200, body))
        self.assertEqual(row["registration"], "10.37")
        self.assertEqual(row["premium"], "unknown-needs-registrar-check")

    def test_checklist_every_surface_cell(self):
        result = surface_checklist("example", fetch=lambda url: (404, ""))
        surfaces = {r["surface"] for r in result["rows"]}
        self.assertIn("x-handle", surfaces)
        self.assertTrue(all(r["status"] for r in result["rows"]))
