#!/usr/bin/env python3
"""Instala los siete roles de Codex sin modificar config.toml ni la configuración del flujo."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

AGENT_NAMES = (
    "agentic-flow-refiner", "agentic-flow-planner", "agentic-flow-implementor",
    "agentic-flow-reviewer", "agentic-flow-tester", "agentic-flow-vuln-remediator",
    "agentic-flow-backport",
)


def install_agents(source: Path, destination: Path, *, overwrite: bool = False,
                   dry_run: bool = False) -> list[str]:
    """Prepara todo el lote antes de escribir; los conflictos no dejan copias parciales."""
    pending = []
    messages = []
    for name in AGENT_NAMES:
        origin = source / f"{name}.toml"
        content = origin.read_bytes()
        target = destination / origin.name
        if target.is_symlink():
            raise ValueError(f"No se reemplaza un enlace simbólico: {target}")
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

    if pending and not dry_run:
        destination.mkdir(parents=True, exist_ok=True)
    for target, content in pending:
        if not dry_run:
            mode = "wb" if overwrite else "xb"
            with target.open(mode) as handle:
                handle.write(content)
        messages.append(f"{'Copiaría' if dry_run else 'Instalado'}: {target}")
    return messages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, help="Raíz del proyecto destino")
    scope.add_argument("--global", dest="global_scope", action="store_true",
                       help="Instala en CODEX_HOME/agents o ~/.codex/agents")
    parser.add_argument("--dry-run", action="store_true", help="Muestra cambios sin escribir")
    parser.add_argument("--overwrite", action="store_true", help="Reemplaza roles distintos tras revisarlos")
    args = parser.parse_args(argv)
    if args.project is not None:
        project = args.project.expanduser().resolve()
        if not project.is_dir():
            parser.error(f"No existe el directorio del proyecto: {project}")
        destination = project / ".codex" / "agents"
    else:
        destination = Path(os.environ.get("CODEX_HOME", "~/.codex")).expanduser() / "agents"
    source = Path(__file__).resolve().parents[1] / "agents"
    try:
        for message in install_agents(source, destination, overwrite=args.overwrite,
                                      dry_run=args.dry_run):
            print(message)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
