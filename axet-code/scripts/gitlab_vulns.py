#!/usr/bin/env python3
"""Obtiene el Vulnerability Report de GitLab (GraphQL) para agentic-flow.

Filtra en el servidor por severidad y estado, pagina, agrupa por proyecto, deduplica por
CVE y separa los hallazgos de SECRET_DETECTION (credenciales filtradas: no se remedian
con un bump de versión).

Ejemplo:
  python3 gitlab_vulns.py --token-env GITLAB_VULN_API_TOKEN --group <grupo/subgrupo>
  python3 gitlab_vulns.py --host https://gitlab.empresa.local --token-env GITLAB_TOKEN --project <grupo/repo>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _http import ApiError, auth_headers, request_json, run_cli  # noqa: E402

SEVERITY_RANK = {"CRITICAL": 5, "HIGH": 4, "MEDIUM": 3, "LOW": 2, "INFO": 1, "UNKNOWN": 0}

QUERY = """
query($fullPath: ID!, $severity: [VulnerabilitySeverity!], $state: [VulnerabilityState!], $after: String) {
  %s(fullPath: $fullPath) {
    vulnerabilities(severity: $severity, state: $state, first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes {
        title
        severity
        reportType
        identifiers { externalId }
        location {
          ... on VulnerabilityLocationDependencyScanning {
            file
            dependency { package { name } version }
          }
          ... on VulnerabilityLocationSecretDetection { file }
          ... on VulnerabilityLocationSast { file }
          ... on VulnerabilityLocationContainerScanning {
            image
            dependency { package { name } version }
          }
        }
        project { fullPath }
      }
    }
  }
}
"""


def _finding_id(node: dict) -> str:
    for identifier in node.get("identifiers") or []:
        external = identifier.get("externalId") or ""
        if external.startswith("CVE-"):
            return external
    return node.get("title") or "sin-id"


REMEDIABLE_TYPES = {"DEPENDENCY_SCANNING", "CONTAINER_SCANNING"}


def group_findings(nodes: list[dict]) -> dict:
    """Agrupa por proyecto. Secretos y hallazgos no remediables con un bump (SAST, DAST…) van aparte."""
    projects: dict[str, dict[tuple, dict]] = {}
    secrets = []
    other = []
    for node in nodes:
        project = (node.get("project") or {}).get("fullPath") or "desconocido"
        location = node.get("location") or {}
        report_type = node.get("reportType")
        if report_type == "SECRET_DETECTION":
            secrets.append({"project": project, "title": node.get("title"), "file": location.get("file")})
            continue
        if report_type not in REMEDIABLE_TYPES:
            other.append({"project": project, "title": node.get("title"), "report_type": report_type,
                          "severity": node.get("severity"), "file": location.get("file")})
            continue
        dependency = location.get("dependency") or {}
        finding = {
            "id": _finding_id(node),
            "title": node.get("title"),
            "severity": node.get("severity"),
            "report_type": node.get("reportType"),
            "package": (dependency.get("package") or {}).get("name"),
            "version": dependency.get("version"),
            "file": location.get("file"),
        }
        bucket = projects.setdefault(project, {})
        key = (finding["id"], finding["package"], finding["file"])
        current = bucket.get(key)
        if current is None or SEVERITY_RANK.get(finding["severity"], 0) > SEVERITY_RANK.get(current["severity"], 0):
            bucket[key] = finding
    grouped = {project: list(findings.values()) for project, findings in sorted(projects.items())}
    return {"total": sum(len(f) for f in grouped.values()), "projects": grouped, "secrets": secrets,
            "other": other}


def fetch(host: str, headers: dict, scope: str, full_path: str, severity: list[str], state: list[str]) -> list[dict]:
    url = f"{host.rstrip('/')}/api/graphql"
    query = QUERY % scope
    nodes: list[dict] = []
    after = None
    while True:
        variables = {"fullPath": full_path, "severity": severity, "state": state, "after": after}
        data, _ = request_json("POST", url, headers=headers, body={"query": query, "variables": variables})
        if not isinstance(data, dict):
            raise ApiError(0, "Respuesta inesperada de GraphQL")
        if data.get("errors"):
            raise ApiError(200, "; ".join(e.get("message", "") for e in data["errors"]))
        entity = (data.get("data") or {}).get(scope)
        if entity is None:
            raise ApiError(404, f"No se encontró el {scope} '{full_path}' o el token no tiene acceso")
        vulns = entity.get("vulnerabilities")
        if not isinstance(vulns, dict):
            raise ApiError(200, f"El {scope} '{full_path}' no devolvió vulnerabilidades (¿licencia Ultimate o permisos?)")
        nodes.extend(vulns.get("nodes", []))
        info = vulns.get("pageInfo") or {}
        if not info.get("hasNextPage"):
            return nodes
        after = info.get("endCursor")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Vulnerability Report de GitLab (agentic-flow)")
    parser.add_argument("--host", default="https://gitlab.com")
    parser.add_argument("--token-env", required=True)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--group", help="full path del grupo")
    scope.add_argument("--project", help="full path del proyecto")
    parser.add_argument("--severity", nargs="+", default=["CRITICAL", "HIGH"])
    parser.add_argument("--state", nargs="+", default=["DETECTED", "CONFIRMED"])
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    def execute():
        headers = auth_headers("bearer", args.token_env)
        scope, path = ("group", args.group) if args.group else ("project", args.project)
        severity = [s.upper() for s in args.severity]
        state = [s.upper() for s in args.state]
        return group_findings(fetch(args.host, headers, scope, path, severity, state))

    return run_cli(execute)


if __name__ == "__main__":
    sys.exit(main())
