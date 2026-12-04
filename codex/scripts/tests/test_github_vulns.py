import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import github_vulns  # noqa: E402
from fakes import FakeResponse, fake_urlopen  # noqa: E402

ENV = {"GITHUB_TOKEN": "TOKH"}


def alert(repo="o/a", cve="CVE-1", ghsa="GHSA-1", pkg="lodash", eco="npm", sev="high", fix="4.17.21",
          manifest="package-lock.json"):
    return {
        "repository": {"full_name": repo},
        "dependency": {"package": {"name": pkg, "ecosystem": eco}, "manifest_path": manifest},
        "security_advisory": {"cve_id": cve, "ghsa_id": ghsa, "summary": f"vuln en {pkg}", "severity": sev},
        "security_vulnerability": {"severity": sev, "first_patched_version": {"identifier": fix} if fix else None},
    }


def run(argv, responses, env=ENV):
    fake = fake_urlopen(responses)
    out, err = io.StringIO(), io.StringIO()
    with patch("urllib.request.urlopen", fake), patch.dict(os.environ, env, clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = github_vulns.main(argv)
    return code, out.getvalue(), err.getvalue(), fake


class NormalizeTest(unittest.TestCase):
    def test_normalize_alert_fields(self):
        project, finding = github_vulns.normalize_alert(alert(), None)
        self.assertEqual(project, "o/a")
        self.assertEqual(finding, {"id": "CVE-1", "title": "vuln en lodash", "severity": "HIGH",
                                   "report_type": "DEPENDENCY_SCANNING", "package": "lodash", "version": None,
                                   "file": "package-lock.json", "ecosystem": "npm", "fix_version": "4.17.21"})

    def test_normalize_without_cve_uses_ghsa_and_repo_arg(self):
        a = alert(cve=None, fix=None)
        del a["repository"]
        project, finding = github_vulns.normalize_alert(a, "o/b")
        self.assertEqual(project, "o/b")
        self.assertEqual(finding["id"], "GHSA-1")
        self.assertIsNone(finding["fix_version"])


class CliTest(unittest.TestCase):
    def test_follows_link_header(self):
        nxt = '<https://api.github.com/orgs/o/dependabot/alerts?page=2>; rel="next"'
        code, out, _, fake = run(["--token-env", "GITHUB_TOKEN", "--org", "o"], [
            FakeResponse([alert(cve="CVE-1")], headers={"Link": nxt}),
            FakeResponse([alert(repo="o/b", cve="CVE-2")]),
        ])
        self.assertEqual(code, 0, out)
        self.assertEqual(fake.requests[1].full_url, "https://api.github.com/orgs/o/dependabot/alerts?page=2")
        self.assertIn('"o/b"', out)
        self.assertIn('"total": 2', out)

    def test_severity_and_headers(self):
        _, _, _, fake = run(["--token-env", "GITHUB_TOKEN", "--repo", "o/a"], [FakeResponse([])])
        req = fake.requests[0]
        self.assertTrue(req.full_url.startswith("https://api.github.com/repos/o/a/dependabot/alerts?"))
        self.assertTrue("severity=critical%2Chigh" in req.full_url or "severity=critical,high" in req.full_url)
        self.assertIn("state=open", req.full_url)
        self.assertEqual(req.get_header("Authorization"), "Bearer TOKH")
        self.assertEqual(req.get_header("X-github-api-version"), "2022-11-28")

    def test_ghes_host(self):
        _, _, _, fake = run(["--host", "https://ghe.acme.local/api/v3", "--token-env", "GITHUB_TOKEN", "--org", "o"],
                            [FakeResponse([])])
        self.assertTrue(fake.requests[0].full_url.startswith("https://ghe.acme.local/api/v3/orgs/o/dependabot/alerts"))

    def test_secrets_only_when_flag(self):
        _, out, _, fake = run(["--token-env", "GITHUB_TOKEN", "--org", "o"], [FakeResponse([])])
        self.assertEqual(len(fake.requests), 1)
        self.assertIn('"secrets": []', out)
        secret = {"repository": {"full_name": "o/a"}, "secret_type_display_name": "AWS Access Key"}
        _, out, _, fake = run(["--token-env", "GITHUB_TOKEN", "--org", "o", "--include-secrets"],
                              [FakeResponse([]), FakeResponse([secret])])
        self.assertIn("/orgs/o/secret-scanning/alerts", fake.requests[1].full_url)
        self.assertIn("AWS Access Key", out)

    def test_dedupes_same_cve_in_repo(self):
        code, out, _, _ = run(["--token-env", "GITHUB_TOKEN", "--repo", "o/a"],
                              [FakeResponse([alert(cve="CVE-1", sev="high"), alert(cve="CVE-1", sev="critical")])])
        self.assertEqual(code, 0)
        self.assertIn('"total": 1', out)
        self.assertIn('"CRITICAL"', out)

    def test_same_cve_distinct_manifests_kept(self):
        code, out, _, _ = run(["--token-env", "GITHUB_TOKEN", "--repo", "o/a"],
                              [FakeResponse([alert(cve="CVE-1", manifest="a/package-lock.json"),
                                             alert(cve="CVE-1", manifest="b/package-lock.json"),
                                             alert(cve="CVE-1", pkg="other", manifest="a/package-lock.json")])])
        self.assertEqual(code, 0)
        self.assertIn('"total": 3', out)


if __name__ == "__main__":
    unittest.main()
