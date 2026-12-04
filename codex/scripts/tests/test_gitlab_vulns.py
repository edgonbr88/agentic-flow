import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gitlab_vulns  # noqa: E402
from fakes import FakeResponse, fake_urlopen, request_json_body  # noqa: E402

ENV = {"GITLAB_VULN_API_TOKEN": "TOKG"}


def node(project, title, severity="HIGH", cve=None, report="DEPENDENCY_SCANNING", pkg="lib", version="1.0",
         file="build.gradle"):
    ids = [{"externalId": cve}] if cve else [{"externalId": "GHSA-x"}]
    return {"title": title, "severity": severity, "reportType": report, "identifiers": ids,
            "location": {"file": file, "dependency": {"package": {"name": pkg}, "version": version}},
            "project": {"fullPath": project}}


def page(nodes, scope="group", next_cursor=None):
    return {"data": {scope: {"vulnerabilities": {
        "pageInfo": {"hasNextPage": bool(next_cursor), "endCursor": next_cursor}, "nodes": nodes}}}}


def run(argv, responses, env=ENV):
    fake = fake_urlopen(responses)
    out, err = io.StringIO(), io.StringIO()
    with patch("urllib.request.urlopen", fake), patch.dict(os.environ, env, clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = gitlab_vulns.main(argv)
    return code, out.getvalue(), err.getvalue(), fake


class GroupFindingsTest(unittest.TestCase):
    def test_group_findings_dedupes_by_cve(self):
        result = gitlab_vulns.group_findings([
            node("g/a", "t1", "HIGH", "CVE-1"),
            node("g/a", "t1 bis", "CRITICAL", "CVE-1"),
            node("g/a", "t2", "HIGH", "CVE-2"),
            node("g/b", "t3", "HIGH", None),
        ])
        a = {f["id"]: f for f in result["projects"]["g/a"]}
        self.assertEqual(set(a), {"CVE-1", "CVE-2"})
        self.assertEqual(a["CVE-1"]["severity"], "CRITICAL")
        self.assertEqual(result["projects"]["g/b"][0]["id"], "t3")
        self.assertEqual(result["total"], 3)

    def test_non_dependency_findings_go_to_other(self):
        result = gitlab_vulns.group_findings([
            node("g/a", "Cleartext transmission", report="SAST", file="src/A.java"),
            node("g/a", "t1", cve="CVE-1"),
            node("g/a", "img", cve="CVE-9", report="CONTAINER_SCANNING"),
        ])
        self.assertEqual({f["id"] for f in result["projects"]["g/a"]}, {"CVE-1", "CVE-9"})
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["other"], [{"project": "g/a", "title": "Cleartext transmission",
                                            "report_type": "SAST", "severity": "HIGH", "file": "src/A.java"}])

    def test_same_cve_distinct_packages_kept(self):
        result = gitlab_vulns.group_findings([
            node("g/a", "t", cve="CVE-1", pkg="netty-codec-http"),
            node("g/a", "t", cve="CVE-1", pkg="netty-handler"),
            node("g/a", "t", cve="CVE-1", pkg="netty-handler", file="mod/build.gradle"),
        ])
        self.assertEqual(result["total"], 3)

    def test_null_vulnerabilities_is_api_error(self):
        code, _, err, _ = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--group", "g"],
                              [FakeResponse({"data": {"group": {"vulnerabilities": None}}})])
        self.assertEqual(code, 3)
        self.assertNotIn("Traceback", err)

    def test_secret_detection_separated(self):
        result = gitlab_vulns.group_findings([
            node("g/a", "AWS key", report="SECRET_DETECTION", file=".env"),
            node("g/a", "t1", cve="CVE-1"),
        ])
        self.assertEqual(result["secrets"], [{"project": "g/a", "title": "AWS key", "file": ".env"}])
        self.assertEqual(len(result["projects"]["g/a"]), 1)
        self.assertEqual(result["total"], 1)

    def test_finding_fields(self):
        f = gitlab_vulns.group_findings([node("g/a", "t", cve="CVE-9", pkg="jackson", version="2.18.1")])["projects"]["g/a"][0]
        self.assertEqual(f, {"id": "CVE-9", "title": "t", "severity": "HIGH", "report_type": "DEPENDENCY_SCANNING",
                             "package": "jackson", "version": "2.18.1", "file": "build.gradle"})


class CliTest(unittest.TestCase):
    def test_paginates_until_no_next_page(self):
        code, out, _, fake = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--group", "g"], [
            FakeResponse(page([node("g/a", "t1", cve="CVE-1")], next_cursor="c1")),
            FakeResponse(page([node("g/a", "t2", cve="CVE-2")])),
        ])
        self.assertEqual(code, 0, out)
        self.assertEqual(len(fake.requests), 2)
        self.assertEqual(request_json_body(fake.requests[1])["variables"]["after"], "c1")
        self.assertIn("CVE-2", out)
        self.assertEqual(fake.requests[0].full_url, "https://gitlab.com/api/graphql")
        self.assertEqual(fake.requests[0].get_header("Authorization"), "Bearer TOKG")

    def test_server_side_filters(self):
        _, _, _, fake = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--group", "g", "--severity", "CRITICAL"],
                            [FakeResponse(page([]))])
        variables = request_json_body(fake.requests[0])["variables"]
        self.assertEqual(variables["severity"], ["CRITICAL"])
        self.assertEqual(variables["state"], ["DETECTED", "CONFIRMED"])
        self.assertEqual(variables["fullPath"], "g")

    def test_graphql_errors_exit_3(self):
        code, _, err, _ = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--group", "g"],
                              [FakeResponse({"errors": [{"message": "Insufficient scope"}]})])
        self.assertEqual(code, 3)
        self.assertIn("Insufficient scope", err)

    def test_project_scope_uses_project_query(self):
        code, _, _, fake = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--project", "g/a",
                                "--host", "https://gitlab.acme.local/"], [FakeResponse(page([], scope="project"))])
        self.assertEqual(code, 0)
        self.assertIn("project(fullPath", request_json_body(fake.requests[0])["query"])
        self.assertEqual(fake.requests[0].full_url, "https://gitlab.acme.local/api/graphql")

    def test_missing_scope_entity_exit_3(self):
        code, _, err, _ = run(["--token-env", "GITLAB_VULN_API_TOKEN", "--group", "nope"],
                              [FakeResponse({"data": {"group": None}})])
        self.assertEqual(code, 3)
        self.assertIn("nope", err)


if __name__ == "__main__":
    unittest.main()
