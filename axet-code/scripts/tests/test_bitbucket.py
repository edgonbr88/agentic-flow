import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bitbucket  # noqa: E402
from fakes import FakeResponse, fake_urlopen, request_json_body  # noqa: E402

ENV = {"BITBUCKET_TOKEN": "TOKB"}
CLOUD = ["--deployment", "cloud", "--auth-type", "bearer", "--token-env", "BITBUCKET_TOKEN",
         "--owner", "ws", "--repo", "r"]
DC = ["--deployment", "datacenter", "--host", "https://bb.acme.local", "--auth-type", "bearer",
      "--token-env", "BITBUCKET_TOKEN", "--owner", "PRJ", "--repo", "r"]


def run(argv, responses, env=ENV):
    fake = fake_urlopen(responses)
    out, err = io.StringIO(), io.StringIO()
    with patch("urllib.request.urlopen", fake), patch.dict(os.environ, env, clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = bitbucket.main(argv)
    return code, out.getvalue(), err.getvalue(), fake


class OpenPrTest(unittest.TestCase):
    def test_cloud_open_pr_body(self):
        pr = {"id": 7, "state": "OPEN", "links": {"html": {"href": "https://bitbucket.org/ws/r/pull-requests/7"}}}
        code, out, _, fake = run(CLOUD + ["open-pr", "--source", "feature/X", "--target", "dev", "--title", "T",
                                          "--desc", "D"], [FakeResponse(pr)])
        self.assertEqual(code, 0)
        req = fake.requests[0]
        self.assertEqual(req.full_url, "https://api.bitbucket.org/2.0/repositories/ws/r/pullrequests")
        body = request_json_body(req)
        self.assertEqual(body["source"]["branch"]["name"], "feature/X")
        self.assertEqual(body["destination"]["branch"]["name"], "dev")
        self.assertIn("pull-requests/7", out)

    def test_dc_open_pr_body(self):
        pr = {"id": 3, "state": "OPEN", "links": {"self": [{"href": "https://bb.acme.local/x/3"}]}}
        code, out, _, fake = run(DC + ["open-pr", "--source", "feature/X", "--target", "dev", "--title", "T",
                                       "--desc", "D"], [FakeResponse(pr)])
        self.assertEqual(code, 0)
        req = fake.requests[0]
        self.assertIn("/rest/api/1.0/projects/PRJ/repos/r/pull-requests", req.full_url)
        body = request_json_body(req)
        self.assertEqual(body["fromRef"]["id"], "refs/heads/feature/X")
        self.assertEqual(body["toRef"]["id"], "refs/heads/dev")
        self.assertIn("https://bb.acme.local/x/3", out)

    def test_dc_requires_host(self):
        argv = [a for a in DC if a not in ("--host", "https://bb.acme.local")]
        code, _, err, _ = run(argv + ["get-pr", "--id", "1"], [])
        self.assertEqual(code, 2)
        self.assertIn("--host", err)


class BranchAndPrTest(unittest.TestCase):
    def test_cloud_branch(self):
        code, _, _, fake = run(CLOUD + ["branch", "--name", "feature/X", "--from", "abc123"],
                               [FakeResponse({"name": "feature/X"})])
        self.assertEqual(code, 0)
        self.assertEqual(request_json_body(fake.requests[0]), {"name": "feature/X", "target": {"hash": "abc123"}})

    def test_dc_branch(self):
        code, _, _, fake = run(DC + ["branch", "--name", "feature/X", "--from", "dev"],
                               [FakeResponse({"id": "refs/heads/feature/X"})])
        self.assertEqual(code, 0)
        self.assertIn("/rest/branch-utils/1.0/projects/PRJ/repos/r/branches", fake.requests[0].full_url)
        self.assertEqual(request_json_body(fake.requests[0]), {"name": "feature/X", "startPoint": "dev"})

    def test_get_pr_cloud(self):
        pr = {"id": 7, "title": "T", "state": "OPEN", "source": {"branch": {"name": "a"}},
              "destination": {"branch": {"name": "b"}}, "author": {"display_name": "Ana"},
              "links": {"html": {"href": "u"}}}
        code, out, _, _ = run(CLOUD + ["get-pr", "--id", "7"], [FakeResponse(pr)])
        self.assertEqual(code, 0)
        self.assertIn('"source": "a"', out)
        self.assertIn('"target": "b"', out)

    def test_diff_returns_text_cloud(self):
        code, out, _, fake = run(CLOUD + ["diff", "--id", "7"], [FakeResponse("diff --git a/x b/x\n+ñ")])
        self.assertEqual(code, 0)
        self.assertIn("/pullrequests/7/diff", fake.requests[0].full_url)
        self.assertIn("diff --git", out)

    def test_diff_dc(self):
        _, _, _, fake = run(DC + ["diff", "--id", "3"], [FakeResponse("diff")])
        self.assertIn("/pull-requests/3.diff", fake.requests[0].full_url)


class PaginationTest(unittest.TestCase):
    def test_cloud_pagination_follows_next(self):
        p1 = {"values": [{"uuid": "1", "state": {"name": "COMPLETED", "result": {"name": "SUCCESSFUL"}}}],
              "next": "https://api.bitbucket.org/2.0/repositories/ws/r/pipelines/?page=2"}
        p2 = {"values": [{"uuid": "2", "state": {"name": "IN_PROGRESS"}}]}
        code, out, _, fake = run(CLOUD + ["pipelines", "--ref", "dev"], [FakeResponse(p1), FakeResponse(p2)])
        self.assertEqual(code, 0)
        self.assertIn("target.branch=dev", fake.requests[0].full_url)
        self.assertTrue(fake.requests[1].full_url.endswith("page=2"))
        self.assertIn('"SUCCESSFUL"', out)
        self.assertIn('"IN_PROGRESS"', out)

    def test_cloud_pipelines_respects_limit(self):
        runs = [{"uuid": str(i), "state": {"name": "COMPLETED"}} for i in range(3)]
        p1 = {"values": runs, "next": "https://api.bitbucket.org/2.0/repositories/ws/r/pipelines/?page=2"}
        code, out, _, fake = run(CLOUD + ["pipelines", "--ref", "dev", "--limit", "2"], [FakeResponse(p1)])
        self.assertEqual(code, 0)
        self.assertEqual(len(fake.requests), 1)
        self.assertIn("pagelen=2", fake.requests[0].full_url)
        self.assertNotIn('"2"', out)

    def test_dc_pagination_next_page_start(self):
        p1 = {"values": [{"key": "a", "state": "SUCCESSFUL", "url": "u1"}], "isLastPage": False, "nextPageStart": 25}
        p2 = {"values": [{"key": "b", "state": "FAILED", "url": "u2"}], "isLastPage": True}
        code, out, _, fake = run(DC + ["pipelines", "--ref", "abc123"], [FakeResponse(p1), FakeResponse(p2)])
        self.assertEqual(code, 0)
        self.assertIn("/rest/build-status/1.0/commits/abc123", fake.requests[0].full_url)
        self.assertIn("start=25", fake.requests[1].full_url)
        self.assertIn('"FAILED"', out)

    def test_basic_auth_cloud(self):
        argv = ["--deployment", "cloud", "--auth-type", "basic", "--token-env", "BITBUCKET_TOKEN",
                "--user-env", "BITBUCKET_USER", "--owner", "ws", "--repo", "r", "get-pr", "--id", "1"]
        _, _, _, fake = run(argv, [FakeResponse({"id": 1})], env={"BITBUCKET_TOKEN": "t", "BITBUCKET_USER": "u"})
        self.assertTrue(fake.requests[0].get_header("Authorization").startswith("Basic "))


if __name__ == "__main__":
    unittest.main()
