#!/usr/bin/env python3
"""Obtiene alertas de Dependabot (y opcionalmente secret scanning) de GitHub para agentic-flow.

Salida con la misma forma que gitlab_vulns.py: {"total", "projects": {repo: [finding]}, "secrets"}.

Ejemplos:
  python3 github_vulns.py --token-env GITHUB_TOKEN --org <org>
  python3 github_vulns.py --host https://<ghes>/api/v3 --token-env GITHUB_TOKEN --repo <owner>/<repo> --include-secrets
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import auth_headers, next_link, request_json, run_cli  # noqa: E402

SEVERITY_RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def normalize_alert(alert: dict, repo: str | None) -> tuple[str, dict]:
    project = (alert.get("repository") or {}).get("full_name") or repo or "desconocido"
    dependency = alert.get("dependency") or {}
    package = dependency.get("package") or {}
    advisory = alert.get("security_advisory") or {}
    vulnerability = alert.get("security_vulnerability") or {}
    patched = vulnerability.get("first_patched_version") or {}
    severity = (vulnerability.get("severity") or advisory.get("severity") or "").upper()
    return project, {
        "id": advisory.get("cve_id") or advisory.get("ghsa_id") or advisory.get("summary") or "sin-id",
        "title": advisory.get("summary"),
        "severity": severity,
        "report_type": "DEPENDENCY_SCANNING",
        "package": package.get("name"),
        "version": None,
        "file": dependency.get("manifest_path"),
        "ecosystem": package.get("ecosystem"),
        "fix_version": patched.get("identifier"),
    }


def paginate(url: str, headers: dict, params: dict) -> list:
    items: list = []
    query: dict | None = params
    while url:
        data, response_headers = request_json("GET", url, headers=headers, params=query)
        items.extend(data or [])
        url, query = next_link(response_headers), None
    return items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Alertas de Dependabot de GitHub (agentic-flow)")
    parser.add_argument("--host", default="https://api.github.com", help="GHES: https://<host>/api/v3")
    parser.add_argument("--token-env", required=True)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--org")
    scope.add_argument("--repo", help="owner/name")
    parser.add_argument("--severity", nargs="+", default=["critical", "high"])
    parser.add_argument("--include-secrets", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    def execute():
        headers = auth_headers("bearer", args.token_env)
        headers.update({"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
        base = args.host.rstrip("/") + (f"/orgs/{args.org}" if args.org else f"/repos/{args.repo}")
        alerts = paginate(f"{base}/dependabot/alerts", headers,
                          {"state": "open", "severity": ",".join(s.lower() for s in args.severity), "per_page": 100})
        projects: dict[str, dict[tuple, dict]] = {}
        for alert in alerts:
            project, finding = normalize_alert(alert, args.repo)
            bucket = projects.setdefault(project, {})
            key = (finding["id"], finding["package"], finding["file"])
            current = bucket.get(key)
            if current is None or SEVERITY_RANK.get(finding["severity"], 0) > SEVERITY_RANK.get(current["severity"], 0):
                bucket[key] = finding
        secrets = []
        if args.include_secrets:
            for item in paginate(f"{base}/secret-scanning/alerts", headers, {"state": "open", "per_page": 100}):
                secrets.append({
                    "project": (item.get("repository") or {}).get("full_name") or args.repo,
                    "title": item.get("secret_type_display_name") or item.get("secret_type"),
                    "file": None,
                })
        grouped = {p: list(f.values()) for p, f in sorted(projects.items())}
        return {"total": sum(len(f) for f in grouped.values()), "projects": grouped, "secrets": secrets}

    return run_cli(execute)


if __name__ == "__main__":
    sys.exit(main())
