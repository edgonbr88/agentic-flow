import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import jira  # noqa: E402
from fakes import FakeResponse, fake_urlopen, request_json_body  # noqa: E402

ENV = {"JIRA_API_TOKEN": "TOKJ", "JIRA_EMAIL": "dev@example.com"}
CLOUD = ["--host", "https://acme.atlassian.net", "--deployment", "cloud", "--auth-type", "basic",
         "--token-env", "JIRA_API_TOKEN", "--user-env", "JIRA_EMAIL"]
SERVER = ["--host", "https://jira.acme.local", "--deployment", "server", "--auth-type", "bearer",
          "--token-env", "JIRA_API_TOKEN"]


def issue(key, summary="s", status="To Do"):
    return {"key": key, "fields": {"summary": summary, "status": {"name": status},
                                   "assignee": {"displayName": "Ana"}}}


def run(argv, responses, env=ENV):
    fake = fake_urlopen(responses)
    out, err = io.StringIO(), io.StringIO()
    with patch("urllib.request.urlopen", fake), patch.dict(os.environ, env, clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = jira.main(argv)
    return code, out.getvalue(), err.getvalue(), fake


class PureTest(unittest.TestCase):
    def test_adf_roundtrip(self):
        self.assertEqual(jira.adf_to_text(jira.text_to_adf("Hola\n\nMundo ñ")), "Hola\n\nMundo ñ")

    def test_adf_hard_break(self):
        doc = jira.text_to_adf("línea 1\nlínea 2")
        self.assertEqual(doc["type"], "doc")
        self.assertEqual(jira.adf_to_text(doc), "línea 1\nlínea 2")

    def test_adf_none(self):
        self.assertEqual(jira.adf_to_text(None), "")

    def test_build_jql(self):
        self.assertEqual(
            jira.build_jql("ABC", ["En desarrollo", "In Progress"], "me"),
            'project = "ABC" AND status in ("En desarrollo", "In Progress") AND assignee = currentUser()',
        )

    def test_build_jql_minimal(self):
        self.assertEqual(jira.build_jql("ABC", [], None), 'project = "ABC"')


class ListTest(unittest.TestCase):
    def test_cloud_list_paginates_with_next_page_token(self):
        code, out, _, fake = run(CLOUD + ["list", "--project", "ABC"], [
            FakeResponse({"issues": [issue("ABC-1")], "nextPageToken": "p2"}),
            FakeResponse({"issues": [issue("ABC-2")]}),
        ])
        self.assertEqual(code, 0, out)
        self.assertIn("ABC-1", out)
        self.assertIn("ABC-2", out)
        first, second = fake.requests
        self.assertIn("/rest/api/3/search/jql", first.full_url)
        self.assertEqual(request_json_body(second)["nextPageToken"], "p2")
        self.assertIn("https://acme.atlassian.net/browse/ABC-1", out)

    def test_server_list_paginates_with_start_at(self):
        page1 = {"issues": [issue(f"ABC-{i}") for i in range(50)], "total": 51, "startAt": 0}
        page2 = {"issues": [issue("ABC-50")], "total": 51, "startAt": 50}
        code, out, _, fake = run(SERVER + ["list", "--jql", "project = ABC"], [FakeResponse(page1), FakeResponse(page2)])
        self.assertEqual(code, 0)
        self.assertIn("/rest/api/2/search", fake.requests[0].full_url)
        self.assertIn("startAt=50", fake.requests[1].full_url)
        self.assertEqual(out.count('"key"'), 51)

    def test_cloud_uses_basic_auth(self):
        _, _, _, fake = run(CLOUD + ["list", "--project", "ABC"], [FakeResponse({"issues": []})])
        self.assertTrue(fake.requests[0].get_header("Authorization").startswith("Basic "))

    def test_server_uses_bearer(self):
        _, _, _, fake = run(SERVER + ["list", "--project", "ABC"], [FakeResponse({"issues": [], "total": 0})])
        self.assertEqual(fake.requests[0].get_header("Authorization"), "Bearer TOKJ")

    def test_max_limits_results(self):
        code, out, _, fake = run(CLOUD + ["list", "--project", "ABC", "--max", "1"], [
            FakeResponse({"issues": [issue("ABC-1"), issue("ABC-2")], "nextPageToken": "p2"}),
        ])
        self.assertEqual(code, 0)
        self.assertEqual(out.count('"key"'), 1)
        self.assertEqual(len(fake.requests), 1)


class IssueTest(unittest.TestCase):
    def test_get_cloud_flattens_adf(self):
        data = {"key": "ABC-1", "fields": {
            "summary": "s", "status": {"name": "To Do"}, "assignee": None, "labels": ["x"],
            "description": jira.text_to_adf("Descripción ñ"),
            "comment": {"comments": [{"author": {"displayName": "Ana"}, "body": jira.text_to_adf("ok")}]}}}
        code, out, _, _ = run(CLOUD + ["get", "--key", "ABC-1"], [FakeResponse(data)])
        self.assertEqual(code, 0)
        self.assertIn('"description": "Descripción ñ"', out)
        self.assertIn('"body": "ok"', out)

    def test_update_cloud_sends_adf(self):
        code, _, _, fake = run(CLOUD + ["update", "--key", "ABC-1", "--title", "T", "--desc", "D"], [FakeResponse("")])
        self.assertEqual(code, 0)
        fields = request_json_body(fake.requests[0])["fields"]
        self.assertEqual(fields["summary"], "T")
        self.assertEqual(fields["description"]["type"], "doc")

    def test_update_server_sends_text(self):
        code, _, _, fake = run(SERVER + ["update", "--key", "ABC-1", "--desc", "D"], [FakeResponse("")])
        self.assertEqual(code, 0)
        self.assertEqual(request_json_body(fake.requests[0])["fields"]["description"], "D")

    def test_transition_by_target_status(self):
        transitions = {"transitions": [{"id": "11", "name": "Start", "to": {"name": "En desarrollo"}},
                                       {"id": "21", "name": "Finish", "to": {"name": "Done"}}]}
        code, _, _, fake = run(CLOUD + ["transition", "--key", "ABC-1", "--to", "en desarrollo"],
                               [FakeResponse(transitions), FakeResponse("")])
        self.assertEqual(code, 0)
        self.assertEqual(request_json_body(fake.requests[1]), {"transition": {"id": "11"}})

    def test_transition_not_found_lists_available(self):
        transitions = {"transitions": [{"id": "1", "name": "Done", "to": {"name": "Done"}},
                                       {"id": "2", "name": "QA", "to": {"name": "QA"}}]}
        code, _, err, _ = run(CLOUD + ["transition", "--key", "ABC-1", "--to", "Ready"], [FakeResponse(transitions)])
        self.assertEqual(code, 2)
        self.assertIn("Done", err)
        self.assertIn("QA", err)

    def test_comment_cloud_adf_server_text(self):
        _, _, _, fake = run(CLOUD + ["comment", "--key", "ABC-1", "--text", "hola"], [FakeResponse({"id": "1"})])
        self.assertEqual(request_json_body(fake.requests[0])["body"]["type"], "doc")
        _, _, _, fake = run(SERVER + ["comment", "--key", "ABC-1", "--text", "hola"], [FakeResponse({"id": "1"})])
        self.assertEqual(request_json_body(fake.requests[0])["body"], "hola")

    def test_statuses(self):
        data = [{"name": "Story", "statuses": [{"name": "To Do"}, {"name": "Done"}]}]
        code, out, _, fake = run(CLOUD + ["statuses", "--project", "ABC"], [FakeResponse(data)])
        self.assertEqual(code, 0)
        self.assertIn("/project/ABC/statuses", fake.requests[0].full_url)
        self.assertIn('"issue_type": "Story"', out)


if __name__ == "__main__":
    unittest.main()
