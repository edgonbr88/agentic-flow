"""Dobles de prueba para urllib (sin red)."""
from __future__ import annotations

import io
import json
import urllib.error
from email.message import Message
from unittest.mock import Mock


class FakeResponse:
    def __init__(self, body: bytes | str | dict | list = b"", status: int = 200, headers: dict | None = None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body)
        if isinstance(body, str):
            body = body.encode("utf-8")
        self._body = body
        self.status = status
        msg = Message()
        for k, v in (headers or {}).items():
            msg[k] = v
        self.headers = msg

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_urlopen(responses: list) -> Mock:
    """Devuelve las respuestas en orden; las excepciones se lanzan. Registra los Request en .requests."""
    queue = list(responses)
    mock = Mock()
    mock.requests = []

    def _call(request, timeout=None):
        mock.requests.append(request)
        if not queue:
            raise AssertionError("fake_urlopen: no quedan respuestas")
        item = queue.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item

    mock.side_effect = _call
    return mock


def http_error(status: int, body: str, url: str = "https://api.example.com/x") -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, status, "error", Message(), io.BytesIO(body.encode("utf-8")))


def request_json_body(request) -> object:
    return json.loads(request.data.decode("utf-8"))


def request_form(request) -> dict[str, str]:
    from urllib.parse import parse_qsl

    return dict(parse_qsl(request.data.decode("utf-8")))
