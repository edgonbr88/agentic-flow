import base64
import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import (  # noqa: E402
    ApiError,
    ConfigError,
    auth_headers,
    env_secret,
    next_link,
    redact,
    request_json,
    run_cli,
)
from fakes import FakeResponse, fake_urlopen, http_error, request_form, request_json_body  # noqa: E402


def capture(fn):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = run_cli(fn)
    return code, out.getvalue(), err.getvalue()


class EnvAndAuthTest(unittest.TestCase):
    def test_env_secret_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError) as cm:
                env_secret("TRELLO_TOKEN")
        self.assertIn("TRELLO_TOKEN", str(cm.exception))

    def test_env_secret_empty_is_missing(self):
        with patch.dict(os.environ, {"X": ""}, clear=True):
            with self.assertRaises(ConfigError):
                env_secret("X")

    def test_bearer_header(self):
        with patch.dict(os.environ, {"TOK": "t1"}, clear=True):
            self.assertEqual(auth_headers("bearer", "TOK"), {"Authorization": "Bearer t1"})

    def test_basic_auth_header(self):
        with patch.dict(os.environ, {"USER": "a@example.com", "TOK": "t"}, clear=True):
            h = auth_headers("basic", "TOK", "USER")
        self.assertEqual(h["Authorization"], "Basic " + base64.b64encode(b"a@example.com:t").decode())

    def test_basic_without_user_env_is_config_error(self):
        with patch.dict(os.environ, {"TOK": "t"}, clear=True):
            with self.assertRaises(ConfigError):
                auth_headers("basic", "TOK", None)

    def test_none_auth(self):
        self.assertEqual(auth_headers("none", None), {})

    def test_unknown_auth_type(self):
        with self.assertRaises(ConfigError):
            auth_headers("oauth", "TOK")

    def test_redact(self):
        self.assertEqual(redact("a SECRET b SECRET", ["SECRET", ""]), "a *** b ***")


class RequestTest(unittest.TestCase):
    def test_json_body_encoding_and_response(self):
        fake = fake_urlopen([FakeResponse({"ok": "sí"}, headers={"X-A": "1"})])
        with patch("urllib.request.urlopen", fake):
            data, headers = request_json("POST", "https://x/a", body={"t": "Campaña"}, params={"q": "1"})
        req = fake.requests[0]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://x/a?q=1")
        self.assertEqual(req.get_header("Content-type"), "application/json")
        self.assertEqual(request_json_body(req), {"t": "Campaña"})
        self.assertEqual(data, {"ok": "sí"})
        self.assertEqual(headers["X-A"], "1")

    def test_form_encoding(self):
        fake = fake_urlopen([FakeResponse({})])
        with patch("urllib.request.urlopen", fake):
            request_json("PUT", "https://x/a", form={"name": "Ñandú"})
        req = fake.requests[0]
        self.assertEqual(req.get_header("Content-type"), "application/x-www-form-urlencoded")
        self.assertEqual(request_form(req), {"name": "Ñandú"})

    def test_non_json_response_returns_text(self):
        fake = fake_urlopen([FakeResponse("diff --git a b")])
        with patch("urllib.request.urlopen", fake):
            data, _ = request_json("GET", "https://x/d")
        self.assertEqual(data, "diff --git a b")

    def test_http_error_is_redacted(self):
        fake = fake_urlopen([http_error(401, "invalid token SECRET123", "https://x/a?token=SECRET123")])
        with patch("urllib.request.urlopen", fake):
            with self.assertRaises(ApiError) as cm:
                request_json("GET", "https://x/a", params={"token": "SECRET123"}, secrets=["SECRET123"])
        self.assertEqual(cm.exception.status, 401)
        self.assertNotIn("SECRET123", cm.exception.message)
        self.assertIn("invalid token", cm.exception.message)

    def test_url_error(self):
        import urllib.error

        fake = fake_urlopen([urllib.error.URLError("conexión rechazada TOKX")])
        with patch("urllib.request.urlopen", fake):
            with self.assertRaises(ApiError) as cm:
                request_json("GET", "https://x/a", secrets=["TOKX"])
        self.assertEqual(cm.exception.status, 0)
        self.assertNotIn("TOKX", cm.exception.message)

    def test_timeout_is_api_error(self):
        fake = fake_urlopen([TimeoutError("timed out")])
        with patch("urllib.request.urlopen", fake):
            with self.assertRaises(ApiError) as cm:
                request_json("GET", "https://x/a?token=TOKT", secrets=["TOKT"])
        self.assertEqual(cm.exception.status, 0)
        self.assertNotIn("TOKT", cm.exception.message)

    def test_next_link(self):
        h = {"Link": '<https://x/a?page=2>; rel="next", <https://x/a?page=5>; rel="last"'}
        self.assertEqual(next_link(h), "https://x/a?page=2")
        self.assertIsNone(next_link({"Link": '<https://x/a?page=5>; rel="last"'}))
        self.assertIsNone(next_link({}))


class RunCliTest(unittest.TestCase):
    def test_prints_utf8(self):
        code, out, _ = capture(lambda: {"t": "Campaña ñandú"})
        self.assertEqual(code, 0)
        self.assertIn("Campaña ñandú", out)

    def test_config_error_exit_2(self):
        def fn():
            raise ConfigError("La variable de entorno X no está definida")

        code, out, err = capture(fn)
        self.assertEqual(code, 2)
        self.assertIn("X no está definida", err)
        self.assertNotIn("Traceback", err)

    def test_api_error_exit_3(self):
        def fn():
            raise ApiError(404, "no encontrado")

        code, _, err = capture(fn)
        self.assertEqual(code, 3)
        self.assertIn("Error de API (404): no encontrado", err)


class RunCliUnexpectedTest(unittest.TestCase):
    def test_unexpected_exception_exit_3_without_traceback(self):
        def fn():
            return "<html>login</html>".get("x")  # AttributeError, como una respuesta HTML inesperada

        code, _, err = capture(fn)
        self.assertEqual(code, 3)
        self.assertNotIn("Traceback", err)
        self.assertIn("Error inesperado", err)


if __name__ == "__main__":
    unittest.main()
