#!/usr/bin/env python3
"""Valida el paquete Codex, sus agentes, skills y referencias locales.

Uso: python3 scripts/validate_plugin.py .
Dependencias de desarrollo: scripts/requirements-dev.txt.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import yaml
    try:
        import tomllib
    except ImportError:
        import tomli as tomllib
except ImportError:
    raise SystemExit("Instala las dependencias de validación: "
                     "python3 -m pip install -r scripts/requirements-dev.txt")

from install_agents import AGENT_NAMES

SKILL_NAMES = set((
    "init", "discovery", "knowledge", "refine", "plan", "implement", "review", "test", "remediate", "backport",
))
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
RUNTIME_DIRS = ("agents", "core", "skills", "templates", "examples")
FORBIDDEN = (
    (r"\.agents/(?:agentic-flow\.yaml|rules)", "configuración de Antigravity"),
    (r"\.claude/(?:agentic-flow\.yaml|rules)", "configuración de Claude Code"),
    (r"\$\{CLAUDE_PLUGIN_ROOT\}", "variable de Claude Code"),
    (r"\b(?:ask_question|invoke_subagent|AskUserQuestion|conversationId)\b", "herramienta de otro cliente"),
    (r"\.gemini/|mcp_config\.json", "configuración MCP de Antigravity"),
    (r"(?:/Users|/home)/[\w.-]+", "ruta personal absoluta"),
    (r"glpat-[\w-]{10,}|gh[pousr]_[A-Za-z0-9]{20,}|ATTA[0-9a-fA-F]{20,}", "posible token"),
    (r"(?<![\w/])/agentic-flow-", "invocación slash de otro cliente"),
)


def parse_frontmatter(text: str) -> dict:
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not match:
        raise ValueError("falta frontmatter YAML")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter debe ser un objeto")
    return data


def package_path(root: Path, value: object) -> Path:
    if not isinstance(value, str) or not value.startswith("./"):
        raise ValueError("la ruta debe comenzar con ./")
    target = (root / value).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("la ruta sale del paquete")
    if not target.exists():
        raise ValueError(f"recurso inexistente: {value}")
    return target


def check_manifest(root: Path) -> list[str]:
    errors = []
    try:
        manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("debe ser un objeto")
        if manifest.get("$schema") != SCHEMA:
            errors.append("plugin.json: falta el esquema Agent Plugins 1.0.0")
        if manifest.get("name") != "agentic-flow":
            errors.append("plugin.json: name debe ser agentic-flow")
        for field in ("version", "description"):
            if not isinstance(manifest.get(field), str) or not manifest[field].strip():
                errors.append(f"plugin.json: falta {field}")
        extension = manifest.get("extensions", {}).get("com.openai", {})
        if not isinstance(extension, dict):
            raise ValueError("extensions.com.openai debe ser un objeto")
        for field in ("onboardingSkill", "apps"):
            if field in extension:
                package_path(root, extension[field])
        interface = extension.get("interface", {})
        if not isinstance(interface, dict):
            raise ValueError("interface debe ser un objeto")
        for field in ("composerIcon", "logo"):
            if field in interface:
                package_path(root, interface[field])
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        errors.append(f"plugin.json: {exc}")
    try:
        market = json.loads((root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        if not isinstance(market, dict) or market.get("name") != "agentic-flow-codex-local":
            raise ValueError("nombre de marketplace incorrecto")
        entries = market.get("plugins")
        if not isinstance(entries, list) or len(entries) != 1:
            raise ValueError("debe declarar exactamente un plugin")
        entry = entries[0]
        if entry.get("name") != "agentic-flow" or entry.get("source", {}).get("source") != "local":
            raise ValueError("se esperaba el plugin agentic-flow con fuente local")
        if package_path(root, entry["source"].get("path")) != root.resolve():
            raise ValueError("la fuente local debe apuntar a la raíz de codex/")
        if entry.get("policy") != {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}:
            raise ValueError("política de instalación incorrecta")
        if entry.get("category") != "Productivity":
            raise ValueError("category debe ser Productivity")
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as exc:
        errors.append(f".agents/plugins/marketplace.json: {exc}")
    return errors


def check_skills(root: Path) -> list[str]:
    errors = []
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    found = {p.parent.name for p in skills}
    if found != SKILL_NAMES:
        errors.append(f"skills: faltan {sorted(SKILL_NAMES - found)}; sobran {sorted(found - SKILL_NAMES)}")
    for path in skills:
        try:
            data = parse_frontmatter(path.read_text(encoding="utf-8"))
            if data.get("name") != path.parent.name:
                raise ValueError("name no coincide con el directorio")
            desc = data.get("description")
            if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
                raise ValueError("description debe ser texto de 1 a 1024 caracteres")
            if "<" in desc or ">" in desc:
                raise ValueError("description no debe contener placeholders angulares")
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return errors


def check_agents(root: Path) -> list[str]:
    errors = []
    agents = sorted((root / "agents").glob("*.toml"))
    if {p.stem for p in agents} != set(AGENT_NAMES):
        errors.append("agents/: deben existir los siete roles TOML")
    for path in agents:
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            for key in ("name", "description", "developer_instructions"):
                if not isinstance(data.get(key), str) or not data[key].strip():
                    raise ValueError(f"falta {key}")
            if data["name"] != path.stem:
                raise ValueError("name no coincide con el archivo")
            # Estos roles deben heredar la sesión, sin imponer configuración personal.
            if set(data) != {"name", "description", "developer_instructions"}:
                raise ValueError("el rol debe heredar modelo, permisos y MCP de la sesión")
            refs = re.findall(r"skill\s+`agentic-flow:([a-z-]+)`", data["developer_instructions"])
            if not refs:
                raise ValueError("el agente no referencia su skill")
            for name in refs:
                if not (root / "skills" / name / "SKILL.md").is_file():
                    raise ValueError(f"skill inexistente: {name}")
        except (ValueError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return errors


def check_references(root: Path) -> list[str]:
    errors = []
    for path in sorted(root.rglob("*.md")):
        if "scripts" in path.relative_to(root).parts:
            continue
        content = path.read_text(encoding="utf-8")
        refs = re.findall(r"<PLUGIN_ROOT>/([A-Za-z0-9_./-]+)", content)
        for value in refs:
            try:
                package_path(root, "./" + value.rstrip("."))
            except ValueError as exc:
                errors.append(f"{path.relative_to(root)}: {exc}")
        for value in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
            if "://" in value or value.startswith("#") or (value.startswith("<") and value.endswith(">")):
                continue
            value = value.split("#", 1)[0]
            target = (path.parent / value).resolve()
            if not target.is_relative_to(root.resolve()) or not target.exists():
                errors.append(f"{path.relative_to(root)}: enlace local inválido {value}")
    return errors


def check_forbidden(root: Path) -> list[str]:
    errors = []
    for directory in RUNTIME_DIRS:
        for path in sorted((root / directory).rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".yaml", ".toml"):
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for pattern, label in FORBIDDEN:
                    if re.search(pattern, line):
                        errors.append(f"{path.relative_to(root)}:{number}: {label}")
    return errors


def validate(root: Path) -> list[str]:
    root = root.resolve()
    errors = []
    for check in (check_manifest, check_skills, check_agents, check_references, check_forbidden):
        errors.extend(check(root))
    for relative in ("README.md", "docs/getting-started.md", "templates/agentic-flow.yaml",
                     "templates/agents-md-block.md", "core/shared/runtime.md",
                     "scripts/install_agents.py"):
        if not (root / relative).is_file():
            errors.append(f"{relative}: falta un recurso requerido")
    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0] if args else ".")
    errors = validate(root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("OK: paquete de Codex válido (10 skills y 7 agentes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
