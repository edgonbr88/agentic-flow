#!/usr/bin/env python3
"""Adaptador de Trello para agentic-flow (API REST, librería estándar).

Credenciales: variables de entorno cuyo nombre se pasa con --key-env y --token-env
(por defecto TRELLO_API_KEY y TRELLO_TOKEN). Nunca se imprimen.

Ejemplos:
  python3 trello.py lists --board <board_id>
  python3 trello.py list --board <board_id> --list-name "to refine"
  python3 trello.py move --card <card_id> --board <board_id> --list-name "To Do"
  python3 trello.py next-id --board <board_id> --prefix TS
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import ConfigError, env_secret, read_text_arg, request_json, run_cli  # noqa: E402

BASE = "https://api.trello.com/1"


class Creds:
    def __init__(self, key_env: str, token_env: str):
        self.key = env_secret(key_env)
        self.token = env_secret(token_env)

    def call(self, method: str, path: str, *, params: dict | None = None, form: dict | None = None):
        query = {"key": self.key, "token": self.token}
        query.update(params or {})
        data, _ = request_json(method, f"{BASE}{path}", params=query, form=form, secrets=[self.key, self.token])
        return data


COMMENTS_PAGE = 1000


def card_comments(card_id: str, creds: "Creds") -> list[dict]:
    """Comentarios de la tarjeta (más recientes primero), paginando con before=<último id>."""
    comments: list[dict] = []
    before = None
    while True:
        params = {"filter": "commentCard", "limit": COMMENTS_PAGE}
        if before:
            params["before"] = before
        page = creds.call("GET", f"/cards/{card_id}/actions", params=params) or []
        for action in page:
            comments.append({
                "id": action.get("id"),
                "date": action.get("date"),
                "author": (action.get("memberCreator") or {}).get("fullName"),
                "text": (action.get("data") or {}).get("text", ""),
            })
        if len(page) < COMMENTS_PAGE:
            return comments
        before = page[-1].get("id")


def card_summary(card: dict) -> dict:
    return {
        "id": card.get("id"),
        "name": card.get("name"),
        "desc": card.get("desc", ""),
        "url": card.get("shortUrl") or card.get("url"),
        "list_id": card.get("idList"),
    }


def next_id(names: list[str], prefix: str, pad: int) -> dict:
    pattern = re.compile(rf"(?<![A-Za-z0-9]){re.escape(prefix)}-(\d+)\b")
    numbers = [int(m.group(1)) for name in names for m in pattern.finditer(name or "")]
    highest = max(numbers, default=0)
    return {"next": f"{prefix}-{highest + 1:0{pad}d}", "max": highest}


def resolve_list_id(board: str, name: str, creds: Creds) -> str:
    lists = creds.call("GET", f"/boards/{board}/lists", params={"fields": "name"})
    for item in lists:
        if item.get("name", "").strip().lower() == name.strip().lower():
            return item["id"]
    available = ", ".join(f'"{item.get("name")}"' for item in lists)
    raise ConfigError(f'No existe la lista "{name}" en el tablero. Disponibles: {available}')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Adaptador de Trello (agentic-flow)")
    parser.add_argument("--key-env", default="TRELLO_API_KEY", help="variable de entorno con la API key")
    parser.add_argument("--token-env", default="TRELLO_TOKEN", help="variable de entorno con el token")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("lists", help="listas (columnas) del tablero")
    p.add_argument("--board", required=True)

    p = sub.add_parser("list", help="tarjetas de una lista")
    p.add_argument("--board", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--list-name")
    g.add_argument("--list-id")

    p = sub.add_parser("get", help="detalle de una tarjeta")
    p.add_argument("--card", required=True)

    p = sub.add_parser("create", help="crear tarjeta")
    p.add_argument("--board", required=True)
    p.add_argument("--list-name", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--desc")
    p.add_argument("--desc-file")

    p = sub.add_parser("update", help="actualizar título/descripción")
    p.add_argument("--card", required=True)
    p.add_argument("--title")
    p.add_argument("--desc")
    p.add_argument("--desc-file")

    p = sub.add_parser("move", help="mover tarjeta a otra lista")
    p.add_argument("--card", required=True)
    p.add_argument("--board", required=True)
    p.add_argument("--list-name", required=True)
    p.add_argument("--pos", default="bottom")

    p = sub.add_parser("comment", help="comentar una tarjeta")
    p.add_argument("--card", required=True)
    p.add_argument("--text", required=True)

    p = sub.add_parser("next-id", help="siguiente ID secuencial <PREFIJO>-NN")
    p.add_argument("--board", required=True)
    p.add_argument("--prefix", required=True)
    p.add_argument("--pad", type=int, default=2)
    return parser


def execute(args: argparse.Namespace):
    creds = Creds(args.key_env, args.token_env)
    if args.cmd == "lists":
        return [{"id": i["id"], "name": i.get("name")} for i in creds.call("GET", f"/boards/{args.board}/lists")]
    if args.cmd == "list":
        list_id = args.list_id or resolve_list_id(args.board, args.list_name, creds)
        return [card_summary(c) for c in creds.call("GET", f"/lists/{list_id}/cards")]
    if args.cmd == "get":
        card = creds.call("GET", f"/cards/{args.card}", params={"list": "true"})
        summary = card_summary(card)
        summary["list_name"] = (card.get("list") or {}).get("name")
        summary["labels"] = [label.get("name") for label in card.get("labels", [])]
        summary["comments"] = card_comments(card.get("id") or args.card, creds)
        return summary
    if args.cmd == "create":
        list_id = resolve_list_id(args.board, args.list_name, creds)
        form = {"idList": list_id, "name": args.title, "desc": read_text_arg(args.desc, args.desc_file) or "",
                "pos": "bottom"}
        return card_summary(creds.call("POST", "/cards", form=form))
    if args.cmd == "update":
        form = {}
        if args.title:
            form["name"] = args.title
        desc = read_text_arg(args.desc, args.desc_file)
        if desc is not None:
            form["desc"] = desc
        if not form:
            raise ConfigError("update requiere --title, --desc o --desc-file")
        return card_summary(creds.call("PUT", f"/cards/{args.card}", form=form))
    if args.cmd == "move":
        list_id = resolve_list_id(args.board, args.list_name, creds)
        return card_summary(creds.call("PUT", f"/cards/{args.card}", form={"idList": list_id, "pos": args.pos}))
    if args.cmd == "comment":
        result = creds.call("POST", f"/cards/{args.card}/actions/comments", form={"text": args.text})
        return {"id": (result or {}).get("id"), "card": args.card}
    if args.cmd == "next-id":
        cards = creds.call("GET", f"/boards/{args.board}/cards/all", params={"fields": "name"})
        return next_id([c.get("name", "") for c in cards], args.prefix, args.pad)
    raise ConfigError(f"Comando desconocido: {args.cmd}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return run_cli(lambda: execute(args))


if __name__ == "__main__":
    sys.exit(main())
