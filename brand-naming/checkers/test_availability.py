import unittest

from availability import check_domain_rdap, check_github, check_registry


def fake(code, body="{}"):
    return lambda url: (code, body)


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

    def test_domain_404_probably(self):
        self.assertEqual(
            check_domain_rdap("zz-nope-zz.com", fake(404))["status"],
            "not-found-probably-available",
        )


if __name__ == "__main__":
    unittest.main()
