#!/usr/bin/env python3
"""Adaptador de Bitbucket para agentic-flow (API REST, librería estándar).

Soporta Bitbucket Cloud (api.bitbucket.org/2.0) y Bitbucket Data Center/Server
(<host>/rest/api/1.0). --owner es el workspace (cloud) o la project key (datacenter).

Ejemplos:
  python3 bitbucket.py --deployment cloud --auth-type bearer --token-env BITBUCKET_TOKEN \
      --owner <workspace> --repo <repo> open-pr --source feature/X --target dev --title "..." --desc-file pr.md
  python3 bitbucket.py --deployment datacenter --host https://bitbucket.empresa.local --auth-type bearer \
      --token-env BITBUCKET_TOKEN --owner PRJ --repo <repo> pipelines --ref <sha-del-commit>

Nota: en Data Center no hay pipelines nativos; `pipelines --ref` consulta el build status
del commit indicado (debe ser un SHA).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import ConfigError, auth_headers, read_text_arg, request_json, run_cli  # noqa: E402

CLOUD_API = "https://api.bitbucket.org/2.0"


class Client:
    def __init__(self, args: argparse.Namespace):
        self.cloud = args.deployment == "cloud"
        self.owner, self.repo = args.owner, args.repo
        if self.cloud:
            self.host = None
            self.base = f"{CLOUD_API}/repositories/{args.owner}/{args.repo}"
        else:
            if not args.host:
                raise ConfigError("--host es obligatorio con --deployment datacenter")
            self.host = args.host.rstrip("/")
            self.base = f"{self.host}/rest/api/1.0/projects/{args.owner}/repos/{args.repo}"
        self.headers = auth_headers(args.auth_type, args.token_env, args.user_env)

    def call(self, method: str, url: str, **kwargs):
        headers = dict(self.headers)
        headers.update(kwargs.pop("extra_headers", {}))
        data, _ = request_json(method, url, headers=headers, **kwargs)
        return data

    def paginate(self, first_url: str, params: dict | None = None, limit: int | None = None) -> list:
        items: list = []
        if self.cloud:
            url, query = first_url, params
            while url and (limit is None or len(items) < limit):
                page = self.call("GET", url, params=query)
                items.extend(page.get("values", []))
                url, query = page.get("next"), None
        else:
            start = 0
            while True:
                query = dict(params or {})
                if start:
                    query["start"] = start
                page = self.call("GET", first_url, params=query or None)
                items.extend(page.get("values", []))
                if page.get("isLastPage", True) or (limit is not None and len(items) >= limit):
                    break
                start = page.get("nextPageStart", 0)
        return items[:limit] if limit is not None else items


def pr_url(pr: dict) -> str | None:
    links = pr.get("links", {})
    if "html" in links:
        return links["html"].get("href")
    selfs = links.get("self") or []
    return selfs[0].get("href") if selfs else None


def summarize_pr(client: Client, pr: dict) -> dict:
    if client.cloud:
        return {
            "id": pr.get("id"),
            "title": pr.get("title"),
            "state": pr.get("state"),
            "source": ((pr.get("source") or {}).get("branch") or {}).get("name"),
            "target": ((pr.get("destination") or {}).get("branch") or {}).get("name"),
            "author": (pr.get("author") or {}).get("display_name"),
            "url": pr_url(pr),
        }
    return {
        "id": pr.get("id"),
        "title": pr.get("title"),
        "state": pr.get("state"),
        "source": (pr.get("fromRef") or {}).get("displayId"),
        "target": (pr.get("toRef") or {}).get("displayId"),
        "author": ((pr.get("author") or {}).get("user") or {}).get("displayName"),
        "url": pr_url(pr),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Adaptador de Bitbucket (agentic-flow)")
    parser.add_argument("--deployment", required=True, choices=["cloud", "datacenter"])
    parser.add_argument("--host", help="URL de Bitbucket Data Center (obligatorio en datacenter)")
    parser.add_argument("--auth-type", required=True, choices=["basic", "bearer"])
    parser.add_argument("--token-env", required=True)
    parser.add_argument("--user-env", help="variable con el usuario (solo basic)")
    parser.add_argument("--owner", required=True, help="workspace (cloud) o project key (datacenter)")
    parser.add_argument("--repo", required=True)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("branch", help="crear rama")
    p.add_argument("--name", required=True)
    p.add_argument("--from", dest="ref", required=True, help="cloud: hash del commit; datacenter: rama o commit")

    p = sub.add_parser("open-pr", help="abrir pull request")
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--desc")
    p.add_argument("--desc-file")

    p = sub.add_parser("get-pr", help="detalle de un pull request")
    p.add_argument("--id", required=True)

    p = sub.add_parser("diff", help="diff de un pull request")
    p.add_argument("--id", required=True)

    p = sub.add_parser("pipelines", help="estado de CI")
    p.add_argument("--ref", required=True, help="cloud: rama; datacenter: SHA del commit")
    p.add_argument("--limit", type=int, default=5, help="cantidad máxima de ejecuciones (las más recientes)")
    return parser


def execute(args: argparse.Namespace):
    client = Client(args)
    if args.cmd == "branch":
        if client.cloud:
            return client.call("POST", f"{client.base}/refs/branches",
                               body={"name": args.name, "target": {"hash": args.ref}})
        url = f"{client.host}/rest/branch-utils/1.0/projects/{client.owner}/repos/{client.repo}/branches"
        return client.call("POST", url, body={"name": args.name, "startPoint": args.ref})
    if args.cmd == "open-pr":
        desc = read_text_arg(args.desc, args.desc_file) or ""
        if client.cloud:
            body = {"title": args.title, "description": desc,
                    "source": {"branch": {"name": args.source}},
                    "destination": {"branch": {"name": args.target}}}
            pr = client.call("POST", f"{client.base}/pullrequests", body=body)
        else:
            body = {"title": args.title, "description": desc,
                    "fromRef": {"id": f"refs/heads/{args.source}"},
                    "toRef": {"id": f"refs/heads/{args.target}"}}
            pr = client.call("POST", f"{client.base}/pull-requests", body=body)
        return {"id": pr.get("id"), "url": pr_url(pr), "state": pr.get("state")}
    if args.cmd == "get-pr":
        path = "pullrequests" if client.cloud else "pull-requests"
        return summarize_pr(client, client.call("GET", f"{client.base}/{path}/{args.id}"))
    if args.cmd == "diff":
        url = f"{client.base}/pullrequests/{args.id}/diff" if client.cloud else f"{client.base}/pull-requests/{args.id}.diff"
        diff = client.call("GET", url, extra_headers={"Accept": "text/plain"})
        return {"diff": diff if isinstance(diff, str) else ""}
    if args.cmd == "pipelines":
        if client.cloud:
            runs = client.paginate(f"{client.base}/pipelines/",
                                   {"target.branch": args.ref, "sort": "-created_on", "pagelen": args.limit},
                                   limit=args.limit)
            result = []
            for run in runs:
                state = run.get("state") or {}
                number = run.get("build_number")
                result.append({
                    "id": run.get("uuid"),
                    "state": state.get("name"),
                    "result": (state.get("result") or {}).get("name"),
                    "url": f"https://bitbucket.org/{client.owner}/{client.repo}/pipelines/results/{number}" if number else None,
                })
            return result
        statuses = client.paginate(f"{client.host}/rest/build-status/1.0/commits/{args.ref}", limit=args.limit)
        return [{"key": s.get("key"), "state": s.get("state"), "url": s.get("url")} for s in statuses]
    raise ConfigError(f"Comando desconocido: {args.cmd}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return run_cli(lambda: execute(args))


if __name__ == "__main__":
    sys.exit(main())
