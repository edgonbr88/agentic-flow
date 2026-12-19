#!/usr/bin/env python3
"""Instala agentic-flow en aXet.code: skills, agentes y recursos del flujo.

aXet.code no tiene plugins ni una variable con la raíz del paquete, así que este
instalador copia cada pieza a su carpeta nativa y sustituye los marcadores de ruta
(<PLUGIN_ROOT> y <SKILLS_DIR>) por la ruta real. No modifica axet-code.json,
AGENTS.md ni la configuración del flujo del proyecto.
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path

AGENT_NAMES = (
    "agentic-flow-refiner", "agentic-flow-planner", "agentic-flow-implementor",
    "agentic-flow-reviewer", "agentic-flow-tester", "agentic-flow-vuln-remediator",
    "agentic-flow-backport",
)
SKILL_NAMES = tuple(f"agentic-flow-{name}" for name in (
    "init", "discovery", "knowledge", "refine", "plan", "implement", "review", "test", "remediate", "backport",
))
PLUGIN_DIRS = ("core", "templates", "examples")
SCRIPT_FILES = ("_http.py", "bitbucket.py", "github_vulns.py", "gitlab_vulns.py", "jira.py", "trello.py")
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".txt"}
PLUGIN_DIR_NAME = "agentic-flow"
PACKAGE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Layout:
    skills: Path
    agents: Path
    plugin: Path
    root_prefix: str


def project_layout(project: Path) -> Layout:
    base = project / ".axet-code"
    return Layout(base / "skills", base / "agents", base / PLUGIN_DIR_NAME, ".axet-code")


def global_layout(env: dict[str, str] | None = None) -> Layout:
    env = os.environ if env is None else env
    config = Path(env.get("AXET_CONFIG_DIR") or "~/.config/axet-code").expanduser()
    skills = Path(env["AXET_SKILLS_DIR"]).expanduser() if env.get("AXET_SKILLS_DIR") else config / "skills"
    agents = Path(env["AXET_AGENTS_DIR"]).expanduser() if env.get("AXET_AGENTS_DIR") else config / "agents"
    return Layout(skills, agents, config / PLUGIN_DIR_NAME, str(config))


def substitution(layout: Layout, project: Path | None) -> dict[str, str]:
    """Proyecto: rutas relativas a la raíz (versionables). Global: rutas absolutas."""
    if project is not None:
        return {
            "<PLUGIN_ROOT>": layout.plugin.relative_to(project).as_posix(),
            "<SKILLS_DIR>": layout.skills.relative_to(project).as_posix(),
        }
    return {"<PLUGIN_ROOT>": layout.plugin.as_posix(), "<SKILLS_DIR>": layout.skills.as_posix()}


def render(path: Path, data: bytes, replacements: dict[str, str]) -> bytes:
    if path.suffix not in TEXT_SUFFIXES:
        return data
    text = data.decode("utf-8")
    for marker, value in replacements.items():
        text = text.replace(marker, value)
    return text.encode("utf-8")


def iter_files(directory: Path):
    for path in sorted(directory.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            yield path


def collect(source: Path, layout: Layout, replacements: dict[str, str]) -> list[tuple[Path, bytes]]:
    items: list[tuple[Path, bytes]] = []

    def add(origin: Path, target: Path) -> None:
        items.append((target, render(origin, origin.read_bytes(), replacements)))

    for name in SKILL_NAMES:
        base = source / "skills" / name
        if not (base / "SKILL.md").is_file():
            raise ValueError(f"Falta la skill {name} en {source}")
        for origin in iter_files(base):
            add(origin, layout.skills / name / origin.relative_to(base))
    for name in AGENT_NAMES:
        origin = source / "agents" / f"{name}.md"
        if not origin.is_file():
            raise ValueError(f"Falta el agente {name} en {source}")
        add(origin, layout.agents / origin.name)
    for directory in PLUGIN_DIRS:
        base = source / directory
        for origin in iter_files(base):
            add(origin, layout.plugin / directory / origin.relative_to(base))
    for name in SCRIPT_FILES:
        add(source / "scripts" / name, layout.plugin / "scripts" / name)
    return items


def guard_path(target: Path, stop: Path) -> None:
    """Rechaza enlaces simbólicos en el archivo y en los directorios creados bajo `stop`."""
    current = target
    while current != stop and current != current.parent:
        if current.is_symlink():
            raise ValueError(f"No se reemplaza un enlace simbólico: {current}")
        current = current.parent


def install(source: Path, layout: Layout, replacements: dict[str, str], *, overwrite: bool = False,
            dry_run: bool = False) -> list[str]:
    """Prepara todo el lote antes de escribir; los conflictos no dejan copias parciales."""
    pending: list[tuple[Path, bytes]] = []
    messages: list[str] = []
    roots = {layout.skills: layout.skills, layout.agents: layout.agents, layout.plugin: layout.plugin}
    for target, content in collect(source, layout, replacements):
        root = next(r for r in roots if r == target or r in target.parents)
        guard_path(target, root.parent)
        if target.exists():
            if not target.is_file():
                raise ValueError(f"El destino no es un archivo: {target}")
            if target.read_bytes() == content:
                messages.append(f"Sin cambios: {target}")
                continue
            if not overwrite:
                raise ValueError(f"Ya existe con otro contenido: {target}. "
                                 "Revisa el diff y usa --overwrite para reemplazarlo.")
        pending.append((target, content))
    for target, content in pending:
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        messages.append(f"{'Copiaría' if dry_run else 'Instalado'}: {target}")
    return messages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, help="Raíz del proyecto destino (.axet-code/)")
    scope.add_argument("--global", dest="global_scope", action="store_true",
                       help="Instala para todos tus proyectos (AXET_CONFIG_DIR o ~/.config/axet-code)")
    parser.add_argument("--dry-run", action="store_true", help="Muestra cambios sin escribir")
    parser.add_argument("--overwrite", action="store_true", help="Reemplaza archivos distintos tras revisarlos")
    args = parser.parse_args(argv)
    project = None
    if args.project is not None:
        project = args.project.expanduser().resolve()
        if not project.is_dir():
            parser.error(f"No existe el directorio del proyecto: {project}")
        layout = project_layout(project)
    else:
        layout = global_layout()
    try:
        for message in install(PACKAGE, layout, substitution(layout, project),
                               overwrite=args.overwrite, dry_run=args.dry_run):
            print(message)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    if not args.dry_run:
        print("Abre una sesión nueva de aXet.code para cargar skills y agentes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
