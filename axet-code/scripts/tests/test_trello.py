import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import trello  # noqa: E402
from fakes import FakeResponse, fake_urlopen, http_error, request_form  # noqa: E402

ENV = {"TRELLO_API_KEY": "KEYX", "TRELLO_TOKEN": "SECRETX"}
LISTS = [{"id": "L1", "name": "to refine"}, {"id": "L2", "name": "To Do"}]


def run(argv, responses, env=ENV):
    fake = fake_urlopen(responses)
    out, err = io.StringIO(), io.StringIO()
    with patch("urllib.request.urlopen", fake), patch.dict(os.environ, env, clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = trello.main(argv)
    return code, out.getvalue(), err.getvalue(), fake


class NextIdTest(unittest.TestCase):
    def test_next_id_pure(self):
        self.assertEqual(trello.next_id(["[TS-09] a", "[TS-19] b", "otra"], "TS", 2), {"next": "TS-20", "max": 19})
        self.assertEqual(trello.next_id([], "TS", 2), {"next": "TS-01", "max": 0})

    def test_next_id_ignores_other_prefixes(self):
        self.assertEqual(trello.next_id(["XTS-50", "TS-3"], "TS", 2)["max"], 3)

    def test_next_id_cli(self):
        cards = [{"id": "c1", "name": "[TS-07] x"}, {"id": "c2", "name": "[TS-12] y"}]
        code, out, _, fake = run(["next-id", "--board", "B1", "--prefix", "TS"], [FakeResponse(cards)])
        self.assertEqual(code, 0)
        self.assertIn('"next": "TS-13"', out)
        self.assertIn("/boards/B1/cards/all", fake.requests[0].full_url)


class CommandsTest(unittest.TestCase):
    def test_lists(self):
        code, out, _, fake = run(["lists", "--board", "B1"], [FakeResponse(LISTS)])
        self.assertEqual(code, 0)
        self.assertIn('"To Do"', out)
        url = fake.requests[0].full_url
        self.assertIn("key=KEYX", url)
        self.assertIn("token=SECRETX", url)

    def test_list_by_name(self):
        cards = [{"id": "c1", "name": "Login", "desc": "", "shortUrl": "https://trello.com/c/1", "idList": "L1"}]
        code, out, _, fake = run(["list", "--board", "B1", "--list-name", "TO REFINE"],
                                 [FakeResponse(LISTS), FakeResponse(cards)])
        self.assertEqual(code, 0)
        self.assertIn("/lists/L1/cards", fake.requests[1].full_url)
        self.assertIn("https://trello.com/c/1", out)

    def test_move_resolves_list_by_name_case_insensitive(self):
        code, _, _, fake = run(["move", "--card", "C9", "--board", "B1", "--list-name", "to do"],
                               [FakeResponse(LISTS), FakeResponse({"id": "C9", "name": "x", "idList": "L2"})])
        self.assertEqual(code, 0)
        put = fake.requests[1]
        self.assertEqual(put.get_method(), "PUT")
        self.assertEqual(request_form(put)["idList"], "L2")

    def test_list_not_found_lists_available(self):
        code, _, err, _ = run(["move", "--card", "C9", "--board", "B1", "--list-name", "Doing"], [FakeResponse(LISTS)])
        self.assertEqual(code, 2)
        self.assertIn("To Do", err)
        self.assertIn("to refine", err)

    def test_update_preserves_utf8(self):
        title = "[TS-20] Autenticación con Google — señal"
        code, out, _, fake = run(["update", "--card", "C9", "--title", title],
                                 [FakeResponse({"id": "C9", "name": title, "idList": "L2"})])
        self.assertEqual(code, 0)
        self.assertEqual(request_form(fake.requests[0])["name"], title)
        self.assertIn(title, out)

    def test_desc_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write("**Contexto**: niño")
        try:
            code, _, _, fake = run(["update", "--card", "C9", "--desc-file", fh.name],
                                   [FakeResponse({"id": "C9", "name": "x"})])
        finally:
            os.unlink(fh.name)
        self.assertEqual(code, 0)
        self.assertEqual(request_form(fake.requests[0])["desc"], "**Contexto**: niño")

    def test_create(self):
        code, _, _, fake = run(["create", "--board", "B1", "--list-name", "To Do", "--title", "Nueva", "--desc", "d"],
                               [FakeResponse(LISTS), FakeResponse({"id": "C1", "name": "Nueva", "idList": "L2"})])
        self.assertEqual(code, 0)
        form = request_form(fake.requests[1])
        self.assertEqual((form["idList"], form["name"], form["desc"]), ("L2", "Nueva", "d"))

    def test_comment(self):
        code, _, _, fake = run(["comment", "--card", "C9", "--text", "Refinada"], [FakeResponse({"id": "a1"})])
        self.assertEqual(code, 0)
        self.assertIn("/cards/C9/actions/comments", fake.requests[0].full_url)
        self.assertEqual(request_form(fake.requests[0])["text"], "Refinada")

    def test_get(self):
        card = {"id": "C9", "name": "x", "desc": "d", "shortUrl": "u", "idList": "L2", "labels": [{"name": "Backend"}],
                "list": {"id": "L2", "name": "To Do"}}
        code, out, _, fake = run(["get", "--card", "C9"], [FakeResponse(card), FakeResponse([])])
        self.assertEqual(code, 0)
        self.assertIn('"Backend"', out)
        self.assertIn('"list_id": "L2"', out)
        self.assertIn('"list_name": "To Do"', out)
        self.assertIn("list=true", fake.requests[0].full_url)

    def test_get_comments_paginated(self):
        card = {"id": "C9", "name": "x", "desc": "", "idList": "L2", "labels": []}

        def comment(i, text):
            return {"id": f"A{i}", "date": f"2026-01-0{i}", "memberCreator": {"fullName": "Ana"},
                    "data": {"text": text}}

        page1 = [comment(3, "tercero"), comment(2, "segundo")]
        page2 = [comment(1, "primero ñ")]
        with patch.object(trello, "COMMENTS_PAGE", 2):
            code, out, _, fake = run(["get", "--card", "C9"],
                                     [FakeResponse(card), FakeResponse(page1), FakeResponse(page2)])
        self.assertEqual(code, 0)
        self.assertIn("/cards/C9/actions", fake.requests[1].full_url)
        self.assertIn("filter=commentCard", fake.requests[1].full_url)
        self.assertIn("before=A2", fake.requests[2].full_url)
        for text in ("tercero", "segundo", "primero ñ"):
            self.assertIn(text, out)


class ErrorsTest(unittest.TestCase):
    def test_token_never_in_output_on_401(self):
        code, out, err, _ = run(["lists", "--board", "B1"],
                                [http_error(401, "invalid token SECRETX", "https://api.trello.com/1/x?token=SECRETX")])
        self.assertEqual(code, 3)
        self.assertNotIn("SECRETX", out + err)
        self.assertNotIn("KEYX", out + err)

    def test_missing_env_exit_2(self):
        code, _, err, _ = run(["lists", "--board", "B1"], [], env={"TRELLO_API_KEY": "k"})
        self.assertEqual(code, 2)
        self.assertIn("TRELLO_TOKEN", err)

    def test_custom_env_names(self):
        code, _, _, fake = run(["--key-env", "K2", "--token-env", "T2", "lists", "--board", "B1"],
                               [FakeResponse(LISTS)], env={"K2": "kk", "T2": "tt"})
        self.assertEqual(code, 0)
        self.assertIn("token=tt", fake.requests[0].full_url)


if __name__ == "__main__":
    unittest.main()
