"""Utilidades HTTP compartidas por los scripts de agentic-flow (solo librería estándar).

Reglas: los secretos se leen de variables de entorno cuyo nombre se recibe por argumento,
y nunca se imprimen ni aparecen en mensajes de error.
"""
from __future__ import annotations

import base64
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable


class ConfigError(Exception):
    """Error de configuración o de argumentos (exit 2)."""


class ApiError(Exception):
    """Error devuelto por la API remota (exit 3)."""

    def __init__(self, status: int, message: str):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message


def env_secret(name: str) -> str:
    value = os.environ.get(name, "") if name else ""
    if not value:
        raise ConfigError(f"La variable de entorno {name} no está definida")
    return value


def auth_headers(auth_type: str, token_env: str | None, user_env: str | None = None) -> dict[str, str]:
    if auth_type == "none":
        return {}
    if auth_type == "bearer":
        return {"Authorization": f"Bearer {env_secret(token_env or '')}"}
    if auth_type == "basic":
        if not user_env:
            raise ConfigError("auth basic requiere --user-env con el nombre de la variable del usuario/email")
        raw = f"{env_secret(user_env)}:{env_secret(token_env or '')}".encode("utf-8")
        return {"Authorization": "Basic " + base64.b64encode(raw).decode("ascii")}
    raise ConfigError(f"Tipo de autenticación desconocido: {auth_type} (usa bearer, basic o none)")


def redact(text: str, secrets: list[str]) -> str:
    for secret in secrets:
        if secret:
            text = text.replace(secret, "***")
            quoted = urllib.parse.quote(secret, safe="")
            if quoted != secret:
                text = text.replace(quoted, "***")
    return text


def _secrets_from_headers(headers: dict[str, str]) -> list[str]:
    found = []
    for key, value in headers.items():
        if key.lower() == "authorization" and " " in value:
            found.append(value.split(" ", 1)[1])
    return found


def request_json(
    method: str,
    url: str,
    *,
    headers: dict | None = None,
    params: dict | None = None,
    body: dict | list | None = None,
    form: dict | None = None,
    secrets: list[str] | None = None,
    timeout: int = 30,
) -> tuple[object, dict[str, str]]:
    headers = dict(headers or {})
    all_secrets = list(secrets or []) + _secrets_from_headers(headers)
    if params:
        query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None}, doseq=True)
        url = f"{url}{'&' if '?' in url else '?'}{query}"
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    elif form is not None:
        data = urllib.parse.urlencode(form).encode("utf-8")
        headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
    headers.setdefault("Accept", "application/json")
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            response_headers = {k: v for k, v in response.headers.items()}
    except urllib.error.HTTPError as exc:
        try:
            detail = exc.read().decode("utf-8", errors="replace")
        except Exception:
            detail = ""
        raise ApiError(exc.code, redact(detail or str(exc.reason), all_secrets)) from None
    except urllib.error.URLError as exc:
        raise ApiError(0, redact(f"{redact(url, all_secrets)}: {exc.reason}", all_secrets)) from None
    except (TimeoutError, OSError, http.client.HTTPException) as exc:
        raise ApiError(0, redact(f"{redact(url, all_secrets)}: {type(exc).__name__}: {exc}", all_secrets)) from None
    if not raw:
        return None, response_headers
    try:
        return json.loads(raw), response_headers
    except json.JSONDecodeError:
        return raw, response_headers


_LINK_NEXT = re.compile(r'<([^>]+)>\s*;\s*rel="next"')


def next_link(headers: dict[str, str]) -> str | None:
    for key, value in headers.items():
        if key.lower() == "link":
            match = _LINK_NEXT.search(value)
            return match.group(1) if match else None
    return None


def read_text_arg(text: str | None, path: str | None) -> str | None:
    """Devuelve el texto de --desc o el contenido de --desc-file (UTF-8)."""
    if path:
        try:
            with open(path, encoding="utf-8") as handle:
                return handle.read()
        except OSError as exc:
            raise ConfigError(f"No se pudo leer {path}: {exc.strerror}") from None
    return text


def run_cli(fn: Callable[[], object]) -> int:
    try:
        result = fn()
    except ConfigError as exc:
        print(f"Error de configuración: {exc}", file=sys.stderr)
        return 2
    except ApiError as exc:
        print(f"Error de API ({exc.status}): {exc.message}", file=sys.stderr)
        return 3
    except Exception as exc:  # respuesta con forma inesperada (p. ej. HTML de un proxy o SSO)
        print(f"Error inesperado ({type(exc).__name__}): la API devolvió una respuesta con formato no esperado. "
              f"Revisa host, deployment y que no haya un proxy o login intermedio.", file=sys.stderr)
        return 3
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
