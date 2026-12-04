#!/usr/bin/env python3
"""Adaptador de Jira para agentic-flow (API REST, librería estándar).

Soporta Jira Cloud (REST v3, basic email + API token, descripciones en ADF) y
Jira Server/Data Center (REST v2, bearer PAT, descripciones en texto).

Ejemplos:
  python3 jira.py --host https://<sitio>.atlassian.net --deployment cloud --auth-type basic \
      --token-env JIRA_API_TOKEN --user-env JIRA_EMAIL list --project ABC --status "In Progress" --assignee me
  python3 jira.py --host https://jira.empresa.local --deployment server --auth-type bearer \
      --token-env JIRA_PAT transition --key ABC-12 --to "Done"
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import ConfigError, auth_headers, read_text_arg, request_json, run_cli  # noqa: E402

LIST_FIELDS = ["summary", "status", "assignee"]
PAGE_SIZE = 50


def text_to_adf(text: str) -> dict:
    paragraphs = [p for p in (text or "").split("\n\n")]
    content = []
    for paragraph in paragraphs:
        nodes = []
        for i, line in enumerate(paragraph.split("\n")):
            if i:
                nodes.append({"type": "hardBreak"})
            if line:
                nodes.append({"type": "text", "text": line})
        content.append({"type": "paragraph", "content": nodes})
    return {"type": "doc", "version": 1, "content": content if text else []}


def adf_to_text(node: dict | None) -> str:
    if not node:
        return ""
    if isinstance(node, str):
        return node
    kind = node.get("type")
    children = node.get("content", []) or []
    if kind == "text":
        return node.get("text", "")
    if kind == "hardBreak":
        return "\n"
    if kind in ("paragraph", "heading", "listItem"):
        return "".join(adf_to_text(child) for child in children)
    if kind in ("bulletList", "orderedList"):
        return "\n".join(f"- {adf_to_text(child)}" for child in children)
    return "\n\n".join(text for text in (adf_to_text(child) for child in children) if text != "")


def build_jql(project: str | None, statuses: list[str] | None, assignee: str | None) -> str:
    clauses = []
    if project:
        clauses.append(f'project = "{project}"')
    if statuses:
        clauses.append("status in (" + ", ".join(f'"{s}"' for s in statuses) + ")")
    if assignee:
        clauses.append("assignee = currentUser()" if assignee == "me" else f'assignee = "{assignee}"')
    return " AND ".join(clauses)


class Client:
    def __init__(self, args: argparse.Namespace):
        if args.deployment not in ("cloud", "server"):
            raise ConfigError("--deployment debe ser cloud o server")
        self.cloud = args.deployment == "cloud"
        self.host = args.host.rstrip("/")
        self.api = f"{self.host}/rest/api/{'3' if self.cloud else '2'}"
        self.headers = auth_headers(args.auth_type, args.token_env, args.user_env)

    def call(self, method: str, path: str, **kwargs):
        data, _ = request_json(method, f"{self.api}{path}", headers=self.headers, **kwargs)
        return data

    def rich(self, text: str):
        return text_to_adf(text) if self.cloud else text

    def plain(self, value) -> str:
        return adf_to_text(value) if isinstance(value, dict) else (value or "")

    def summarize(self, issue: dict) -> dict:
        fields = issue.get("fields", {})
        return {
            "key": issue.get("key"),
            "summary": fields.get("summary"),
            "status": (fields.get("status") or {}).get("name"),
            "assignee": (fields.get("assignee") or {}).get("displayName"),
            "url": f"{self.host}/browse/{issue.get('key')}",
        }

    def search(self, jql: str, limit: int) -> list[dict]:
        found: list[dict] = []
        if self.cloud:
            token = None
            while len(found) < limit:
                body = {"jql": jql, "fields": LIST_FIELDS, "maxResults": PAGE_SIZE}
                if token:
                    body["nextPageToken"] = token
                page = self.call("POST", "/search/jql", body=body)
                found.extend(page.get("issues", []))
                token = page.get("nextPageToken")
                if not token:
                    break
        else:
            start = 0
            while len(found) < limit:
                page = self.call("GET", "/search", params={"jql": jql, "startAt": start, "maxResults": PAGE_SIZE,
                                                           "fields": ",".join(LIST_FIELDS)})
                issues = page.get("issues", [])
                found.extend(issues)
                start += len(issues)
                if not issues or start >= page.get("total", 0):
                    break
        return [self.summarize(issue) for issue in found[:limit]]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Adaptador de Jira (agentic-flow)")
    parser.add_argument("--host", required=True, help="https://<sitio>.atlassian.net o URL de Jira Server/DC")
    parser.add_argument("--deployment", required=True, choices=["cloud", "server"])
    parser.add_argument("--auth-type", required=True, choices=["basic", "bearer"])
    parser.add_argument("--token-env", required=True, help="variable con el API token (cloud) o PAT (server)")
    parser.add_argument("--user-env", help="variable con el email (solo basic)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="buscar issues")
    p.add_argument("--jql")
    p.add_argument("--project")
    p.add_argument("--status", nargs="*", default=[])
    p.add_argument("--assignee", help="'me' o id/nombre del usuario")
    p.add_argument("--max", type=int, default=500)

    p = sub.add_parser("get", help="detalle de un issue")
    p.add_argument("--key", required=True)

    p = sub.add_parser("update", help="actualizar título/descripción")
    p.add_argument("--key", required=True)
    p.add_argument("--title")
    p.add_argument("--desc")
    p.add_argument("--desc-file")

    p = sub.add_parser("transition", help="mover a un estado")
    p.add_argument("--key", required=True)
    p.add_argument("--to", required=True, help="nombre del estado destino o de la transición")

    p = sub.add_parser("comment", help="comentar")
    p.add_argument("--key", required=True)
    p.add_argument("--text", required=True)

    p = sub.add_parser("statuses", help="estados por tipo de issue de un proyecto")
    p.add_argument("--project", required=True)
    return parser


def execute(args: argparse.Namespace):
    client = Client(args)
    if args.cmd == "list":
        jql = args.jql or build_jql(args.project, args.status, args.assignee)
        if not jql:
            raise ConfigError("list requiere --jql o --project")
        return client.search(jql, args.max)
    if args.cmd == "get":
        issue = client.call("GET", f"/issue/{args.key}",
                            params={"fields": "summary,description,status,assignee,labels,comment"})
        fields = issue.get("fields", {})
        result = client.summarize(issue)
        result["description"] = client.plain(fields.get("description"))
        result["labels"] = fields.get("labels", [])
        result["comments"] = [
            {"author": (c.get("author") or {}).get("displayName"), "body": client.plain(c.get("body"))}
            for c in (fields.get("comment") or {}).get("comments", [])
        ]
        return result
    if args.cmd == "update":
        fields = {}
        if args.title:
            fields["summary"] = args.title
        desc = read_text_arg(args.desc, args.desc_file)
        if desc is not None:
            fields["description"] = client.rich(desc)
        if not fields:
            raise ConfigError("update requiere --title, --desc o --desc-file")
        client.call("PUT", f"/issue/{args.key}", body={"fields": fields})
        return {"key": args.key, "updated": sorted(fields)}
    if args.cmd == "transition":
        transitions = client.call("GET", f"/issue/{args.key}/transitions").get("transitions", [])
        target = args.to.strip().lower()
        for t in transitions:
            if target in ((t.get("to") or {}).get("name", "").lower(), t.get("name", "").lower()):
                client.call("POST", f"/issue/{args.key}/transitions", body={"transition": {"id": t["id"]}})
                return {"key": args.key, "transition": t.get("name"), "status": (t.get("to") or {}).get("name")}
        available = ", ".join(f'"{(t.get("to") or {}).get("name") or t.get("name")}"' for t in transitions)
        raise ConfigError(f'No hay transición hacia "{args.to}" para {args.key}. Disponibles: {available}')
    if args.cmd == "comment":
        result = client.call("POST", f"/issue/{args.key}/comment", body={"body": client.rich(args.text)})
        return {"key": args.key, "comment_id": (result or {}).get("id")}
    if args.cmd == "statuses":
        data = client.call("GET", f"/project/{args.project}/statuses")
        return [{"issue_type": t.get("name"), "statuses": [s.get("name") for s in t.get("statuses", [])]} for t in data]
    raise ConfigError(f"Comando desconocido: {args.cmd}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return run_cli(lambda: execute(args))


if __name__ == "__main__":
    sys.exit(main())
