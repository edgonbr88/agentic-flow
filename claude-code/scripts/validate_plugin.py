#!/usr/bin/env python3
"""Valida la estructura del plugin agentic-flow.

Uso: python3 scripts/validate_plugin.py <raiz-del-plugin>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SCANNED_DIRS = ("agents", "skills", "templates")
SCANNED_SUFFIXES = {".md", ".yaml", ".yml", ".py"}

FORBIDDEN = [
    (re.compile(r"/home/[A-Za-z0-9_.-]+"), "ruta absoluta /home/<usuario>"),
    (re.compile(r"/Users/[A-Za-z0-9_.-]+"), "ruta absoluta /Users/<usuario>"),
    (
        re.compile(r"(?<![A-Za-z0-9._%+-])(?!git@)[A-Za-z0-9._%+-]+@(?!example\.com\b)[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"),
        "email real (usa @example.com)",
    ),
    (re.compile(r"ATTA[0-9a-fA-F]{20,}"), "token de Trello"),
    (re.compile(r"glpat-[A-Za-z0-9_-]{10,}"), "token de GitLab"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "token de GitHub"),
]

PLUGIN_ROOT_REF = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)")


def parse_frontmatter(text: str) -> dict[str, object]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    result: dict[str, object] = {}
    key: str | None = None
    mode: str | None = None
    buffer: list[str] = []

    def flush() -> None:
        nonlocal key, mode, buffer
        if key is not None and mode == "folded":
            result[key] = " ".join(s.strip() for s in buffer if s.strip())
        elif key is not None and mode == "list":
            result[key] = [s.strip()[2:].strip() for s in buffer if s.strip().startswith("- ")]
        key, mode, buffer = None, None, []

    for line in lines[1:]:
        if line.strip() == "---":
            flush()
            return result
        if line[:1] in (" ", "\t") or line.strip().startswith("- "):
            if key is not None:
                if mode is None:
                    mode = "list" if line.strip().startswith("- ") else "folded"
                buffer.append(line)
            continue
        flush()
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if v in (">", "|", ">-", "|-"):
            key, mode = k, "folded"
        elif v == "":
            key = k
        elif v.startswith("[") and v.endswith("]"):
            result[k] = [item.strip().strip("'\"") for item in v[1:-1].split(",") if item.strip()]
        else:
            result[k] = v.strip("'\"")
    return {}


def _component_files(root: Path) -> list[Path]:
    files = sorted((root / "agents").glob("*.md")) if (root / "agents").is_dir() else []
    if (root / "skills").is_dir():
        files += sorted((root / "skills").glob("*/SKILL.md"))
    return files


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def check_frontmatter(root: Path) -> list[str]:
    errors = []
    for path in _component_files(root):
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        for field in ("name", "description"):
            if not fm.get(field):
                errors.append(f"{_rel(root, path)}: falta '{field}' en el frontmatter")
    return errors


def _scanned_files(root: Path):
    for d in SCANNED_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.suffix in SCANNED_SUFFIXES:
                yield path


def check_forbidden(root: Path) -> list[str]:
    errors = []
    for path in _scanned_files(root):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for pattern, label in FORBIDDEN:
                if pattern.search(line):
                    errors.append(f"{_rel(root, path)}:{lineno}: patrón prohibido '{label}'")
    return errors


def check_references(root: Path) -> list[str]:
    errors = []
    for path in _scanned_files(root):
        if path.suffix != ".md":
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for match in PLUGIN_ROOT_REF.finditer(line):
                target = match.group(1).rstrip(".")
                if not (root / target).exists():
                    errors.append(f"{_rel(root, path)}:{lineno}: referencia inexistente '{target}'")
    return errors


def check_agent_skills(root: Path) -> list[str]:
    errors = []
    agents_dir = root / "agents"
    if not agents_dir.is_dir():
        return errors
    for path in sorted(agents_dir.glob("*.md")):
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        skills = fm.get("skills") or []
        if isinstance(skills, str):
            skills = [skills]
        for entry in skills:
            name = entry.split(":", 1)[1] if ":" in entry else entry
            if not (root / "skills" / name / "SKILL.md").is_file():
                errors.append(f"{_rel(root, path)}: la skill '{entry}' no existe en skills/{name}/SKILL.md")
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Uso: validate_plugin.py <raiz-del-plugin>", file=sys.stderr)
        return 2
    root = Path(argv[0]).resolve()
    errors = check_frontmatter(root) + check_forbidden(root) + check_references(root) + check_agent_skills(root)
    for error in errors:
        print(error)
    if errors:
        print(f"\n{len(errors)} error(es)")
        return 1
    print("OK: plugin válido")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
