#!/usr/bin/env python3
"""Valida el paquete de aXet.code: skills, agentes, referencias y recursos.

Uso: python3 scripts/validate_plugin.py .
Dependencias de desarrollo: scripts/requirements-dev.txt.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    raise SystemExit("Instala las dependencias de validación: "
                     "python3 -m pip install -r scripts/requirements-dev.txt")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from install import AGENT_NAMES, SKILL_NAMES  # noqa: E402

NAME_RE = re.compile(r"^[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*$")
RUNTIME_DIRS = ("agents", "core", "skills", "templates", "examples")
BUILTIN_TOOLS = {
    "agent", "switch_agent", "ask_user", "bash", "job_output", "job_kill", "view", "write",
    "edit", "multiedit", "ls", "glob", "grep", "download", "fetch", "agentic_fetch",
    "sourcegraph", "lsp_diagnostics", "lsp_references", "lsp_restart", "todos", "read_docx",
    "read_pdf", "read_xlsx", "write_docx", "write_pdf", "write_xlsx", "send_message",
    "check_messages", "wait_for_message", "blackboard_write", "blackboard_read",
    "blackboard_list", "memory_write", "list_mcp_resources", "read_mcp_resource",
    "search_mcp_tools", "call_mcp_tool", "code_graph",
}
FORBIDDEN = (
    (r"\.agents/(?:agentic-flow\.yaml|rules)", "configuración de Antigravity"),
    (r"\.claude/(?:agentic-flow\.yaml|rules)", "configuración de Claude Code"),
    (r"\.codex/", "configuración de Codex"),
    (r"$\{CLAUDE_PLUGIN_ROOT\}", "variable de Claude Code"),
    (r"\b(?:ask_question|invoke_subagent|AskUserQuestion|request_user_input\w*|spawn_agent|conversationId)\b",
     "herramienta de otro cliente"),
    (r"\.gemini/|mcp_config\.json|codex mcp", "configuración MCP de otro cliente"),
    (r"(?:/Users|/home)/[\w.-]+", "ruta personal absoluta"),
    (r"glpat-[\w-]{10,}|gh[pousr]_[A-Za-z0-9]{20,}|ATTA[0-9a-fA-F]{20,}", "posible token"),
    (r"(?<![\w/>])/agentic-flow-", "invocación slash de otro cliente"),
    (r"$agentic-flow:|(?<![\w-])agentic-flow:(?!axet-code:)[a-z]", "invocación con espacio de nombres de otro cliente"),
)

def parse_frontmatter(text: str) -> dict:
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not match:
        raise ValueError("falta frontmatter YAML")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter debe ser un objeto")
    return data

def check_skills(root: Path) -> list[str]:
    errors = []
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    found = {p.parent.name for p in skills}
    if found != set(SKILL_NAMES):
        errors.append(f"skills: faltan {sorted(set(SKILL_NAMES) - found)}; sobran {sorted(found - set(SKILL_NAMES))}")
    for path in skills:
        try:
            data = parse_frontmatter(path.read_text(encoding="utf-8"))
            name = data.get("name")
            if name != path.parent.name:
                raise ValueError("name no coincide con el directorio")
            if not NAME_RE.match(name) or len(name) > 64:
                raise ValueError("name inválido (alfanumérico con guiones, máximo 64)")
            desc = data.get("description")
            if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
                raise ValueError("description debe ser texto de 1 a 1024 caracteres")
            if "<" in desc or ">" in desc:
                raise ValueError("description no debe contener placeholders angulares")
            text = path.read_text(encoding="utf-8")
            if "<PLUGIN_ROOT>" not in text or "<SKILLS_DIR>" not in text:
                raise ValueError("faltan los marcadores <PLUGIN_ROOT> y <SKILLS_DIR> que sustituye install.py")
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return errors

def check_agents(root: Path) -> list[str]:
    errors = []
    agents = sorted((root / "agents").glob("*.md"))
    if {p.stem for p in agents} != set(AGENT_NAMES):
        errors.append("agents/: deben existir los siete roles en Markdown")
    for path in agents:
        try:
            text = path.read_text(encoding="utf-8")
            data = parse_frontmatter(text)
            if "name" in data:
                raise ValueError("aXet.code toma el nombre del archivo; elimina `name`")
            if not NAME_RE.match(path.stem) or len(path.stem) > 64:
                raise ValueError("nombre de archivo inválido")
            if not isinstance(data.get("description"), str) or not data["description"].strip():
                raise ValueError("falta description")
            if "permissions" in data:
                raise ValueError("el campo se llama `permission` (singular)")
            if data.get("mode") not in ("all", "subagent", "primary"):
                raise ValueError("mode debe ser all, subagent o primary")
            tools = data.get("tools")
            if not isinstance(tools, list) or not tools:
                raise ValueError("tools debe ser una lista no vacía")
            unknown = sorted(set(tools) - BUILTIN_TOOLS)
            if unknown:
                raise ValueError(f"tools desconocidas: {unknown}")
            if "agent" in tools or "switch_agent" in tools:
                raise ValueError("los roles no deben delegar: quita agent/switch_agent")
            if "ask_user" not in tools:
                raise ValueError("falta ask_user en tools")
            skills = data.get("skills")
            if not isinstance(skills, list) or not skills:
                raise ValueError("falta skills")
            for name in skills:
                if not (root / "skills" / name / "SKILL.md").is_file():
                    raise ValueError(f"skill inexistente: {name}")
                if f"`{name}`" not in text:
                    raise ValueError(f"el cuerpo no referencia la skill {name}")
            if path.stem == "agentic-flow-reviewer" and {"write", "edit", "multiedit"} & set(tools):
                raise ValueError("el revisor es de solo lectura: quita write/edit/multiedit")
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return errors

def check_references(root: Path) -> list[str]:
    errors = []
    root = root.resolve()
    for path in sorted(root.rglob("*.md")):
        if "scripts" in path.relative_to(root).parts:
            continue
        content = path.read_text(encoding="utf-8")
        for value in re.findall(r"<PLUGIN_ROOT>/([A-Za-z0-9_./-]+)", content):
            value = value.rstrip(".")
            if value.split("/", 1)[0] == "skills":
                errors.append(f"{path.relative_to(root)}: usa <SKILLS_DIR> en lugar de <PLUGIN_ROOT>/{value}")
                continue
            target = (root / value).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{path.relative_to(root)}: recurso inexistente <PLUGIN_ROOT>/{value}")
        for value in re.findall(r"<SKILLS_DIR>/([A-Za-z0-9_./-]+)", content):
            value = value.rstrip(".")
            target = (root / "skills" / value).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{path.relative_to(root)}: recurso inexistente <SKILLS_DIR>/{value}")
        for value in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
            if "://" in value or value.startswith("#") or (value.startswith("<") and value.endswith(">")):
                continue
            value = value.split("#", 1)[0]
            target = (path.parent / value).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{path.relative_to(root)}: enlace local inválido {value}")
    return errors

def check_forbidden(root: Path) -> list[str]:
    errors = []
    for directory in RUNTIME_DIRS:
        for path in sorted((root / directory).rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".yaml"):
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for pattern, label in FORBIDDEN:
                    if re.search(pattern, line):
                        errors.append(f"{path.relative_to(root)}:{number}: {label}")
    return errors

def validate(root: Path) -> list[str]:
    root = root.resolve()
    errors = []
    for check in (check_skills, check_agents, check_references, check_forbidden):
        errors.extend(check(root))
    for relative in ("README.md", "docs/getting-started.md", "templates/agentic-flow.yaml",
                     "templates/agents-md-block.md", "core/shared/runtime.md", "install.py"):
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
    print("OK: paquete de aXet.code válido (10 skills y 7 agentes)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
