"""Verifica que los componentes esperados del plugin existen y contienen lo requerido.

Cada entrada de EXPECTED es (ruta relativa, claves de frontmatter requeridas, cadenas
requeridas). Cada cadena se verifica como subcadena del archivo; para .json solo se
verifica existencia.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_plugin import parse_frontmatter  # noqa: E402

AGENT_HEADINGS = ["## Rol", "## Entradas", "## Salidas", "## Compuertas", "## Detente cuando",
                  "invócala con la herramienta Skill"]
ROLE_SKILL_HEADINGS = ["## Cuándo usar", "## Procedimiento", "## Reglas", "## Conocimiento", "knowledge.md"]

ROOT = Path(__file__).resolve().parents[2]

EXPECTED: list[tuple[str, list[str], list[str]]] = [
    (".claude-plugin/plugin.json", [], []),
    (".claude-plugin/marketplace.json", [], []),
    ("README.md", [], ["## Instalación"]),
    # Tarea 6 — ejemplos
    ("examples/enterprise-gitlab-jira/agentic-flow.yaml", [], ["gitlab-mcp", "jira-mcp", "PROJECT_KNOWLEDGE.md", "primary:"]),
    ("examples/enterprise-gitlab-jira/rules/review-rules.md", [], ["R-J9", "R-A1", "R-B1", "bloqueante"]),
    ("examples/enterprise-gitlab-jira/rules/coding-rules.md", [], ["ESPv2", "catchError", "openapi.yaml", "spotlessApply"]),
    ("examples/enterprise-gitlab-jira/rules/testing.md", [], ["e2e/pages", "E2E_BASE_URL"]),
    ("examples/enterprise-gitlab-jira/rules/planning.md", [], ["GatewayRoutes", "unit test"]),
    ("examples/enterprise-gitlab-jira/README.md", [], [".claude/"]),
    ("examples/startup-github-trello/agentic-flow.yaml", [], ["trello", "id_prefix: APP", "key-token", "To Refine"]),
    ("examples/startup-github-trello/rules/story-template.md", [], ["Criterios de Aceptación", "dbmate"]),
    ("examples/startup-github-trello/README.md", [], ["TRELLO_TOKEN"]),
    # Tarea 9 — shared
    ("skills/shared/SKILL.md", ["name", "description", "user-invocable"], ["config.md", "gates.md", "artifacts.md", "knowledge.md"]),
    ("skills/shared/config.md", [], ["## Ubicación", "## Esquema", "## Validación", "## Secretos", "init check",
                                     "deployment", "mcp_tools", "auto_gate", "skip_uncloned", "key-token"]),
    ("skills/shared/gates.md", [], ["## Sesión principal", "## Subagente", "## NEEDS_INPUT", "gate:", "state_file:",
                                    "questions:", "## Cómo detectar el modo"]),
    ("skills/shared/artifacts.md", [], ["plan.md", "test-plan.md", "correction-plan.md", "refinement.md"]),
    ("skills/shared/knowledge.md", [], ["## Al iniciar", "## Registro selectivo", "bitácora", "pendiente de validar",
                                        "KNOWLEDGE_CANDIDATES", "## Contradicciones", "feedback: off", "## Concurrencia",
                                        "Conocimiento modular por subdirectorio", "Carga bajo demanda", "module_file"]),
    # Tarea 10 — vcs
    ("skills/vcs/SKILL.md", ["name", "description", "user-invocable"],
     ["## Operaciones", "## Resolución", "## Git local", "## Terminología", "get_pr_diff", "vuln_findings"]),
    ("skills/vcs/references/gitlab.md", [], ["## Self-hosted", "## Merge commit", "scripts/gitlab_vulns.py", "tars-gitlab", "| Operación"]),
    ("skills/vcs/references/github.md", [], ["## Self-hosted", "## Merge commit", "scripts/github_vulns.py", "| Operación"]),
    ("skills/vcs/references/bitbucket.md", [], ["## Self-hosted", "## Merge commit", "scripts/bitbucket.py", "| Operación"]),
    ("skills/vcs/references/custom.md", [], ["| Operación"]),
    # Tarea 11 — tracker
    ("skills/tracker/SKILL.md", ["name", "description", "user-invocable"],
     ["## Operaciones", "## Estados lógicos", "## Resolución", "## IDs", "to_refine", "in_progress", "next_id"]),
    ("skills/tracker/references/jira.md", [], ["scripts/jira.py", "## Self-hosted", "tars-jira", "| Operación"]),
    ("skills/tracker/references/trello.md", [], ["scripts/trello.py", "next-id", "| Operación"]),
    ("skills/tracker/references/github-issues.md", [], ["gh issue", "| Operación"]),
    ("skills/tracker/references/linear.md", [], ["| Operación"]),
    ("skills/tracker/references/custom.md", [], ["| Operación"]),
    # Tarea 12 — templates
    ("templates/agentic-flow.yaml", [], ["vcs:", "tracker:", "testing:", "security:", "auto_gate", "skip_uncloned",
                                         "mcp_tools", "deployment", "primary:", "knowledge:", "artifacts_dir",
                                         "modular:", "module_file:"]),
    ("templates/knowledge-base.md", [], ["Visión y dominio de negocio", "Arquitectura y stack", "Flujos end-to-end",
                                         "Modelo de datos", "Riesgos, deuda y trampas", "Mantención de este documento",
                                         "contexto global e índice"]),
    ("templates/knowledge-module.md", [], ["Responsabilidad y alcance", "Stack y comandos locales",
                                           "Estructura interna y flujos clave", "Mantención"]),
    ("templates/claude-md-block.md", [], ["agentic-flow:knowledge:start", "agentic-flow:knowledge:end",
                                          "{{knowledge_primary}}", "bitácora"]),
    ("templates/rules/story-template.md", [], ["## Dimensiones de análisis", "Criterios de aceptación"]),
    ("templates/rules/review-rules.md", [], ["bloqueante", "deuda", "estilo", "## Mapeo de capas"]),
    ("templates/rules/coding-rules.md", [], ["## "]),
    ("templates/rules/testing.md", [], ["## "]),
    ("templates/rules/planning.md", [], ["## "]),
    # Tarea 12b — knowledge
    ("skills/knowledge/SKILL.md", ["name", "description", "argument-hint"],
     ["## Cuándo usar", "## Procedimiento", "## Reglas", "### generate", "### split", "### refresh", "### audit",
      "### claude-md", "pendiente de validar", "Explore", "Preguntas iniciales", "Entrevista de enriquecimiento",
      "suficiente", "interview-guide.md", "analysis-checklist.md", "templates/knowledge-base.md",
      "templates/knowledge-module.md", "templates/claude-md-block.md"]),
    ("skills/knowledge/references/analysis-checklist.md", [], ["DDL", "CI"]),
    ("skills/knowledge/references/interview-guide.md", [], ["pendiente de validar", "suficiente", "no sé"]),
    # Tarea 13 — init y discovery
    ("skills/init/SKILL.md", ["name", "description", "argument-hint"],
     ["## Cuándo usar", "## Procedimiento", "## Validación", "## Reglas", "mcp_tools", "AskUserQuestion", "check",
      "knowledge generate", "knowledge claude-md", "knowledge.primary", "templates/agentic-flow.yaml",
      "detection.md", "validation.md", ".gitignore", "/agentic-flow:discovery", "directorio vacío"]),
    ("skills/init/references/detection.md", [],
     ["playwright.config", "selenium", "glab auth status", "gh auth status", "Proyecto desde cero"]),
    ("skills/init/references/validation.md", [], ["scripts/trello.py", "gh api user", "scripts/jira.py", "glab api user"]),
    ("skills/discovery/SKILL.md", ["name", "description", "argument-hint"],
     ["## Cuándo usar", "## Procedimiento", "## Reglas", "discovery-guide.md", "templates/knowledge-base.md",
      "Aspectos de Negocio", "Aspectos Técnicos", "Alineación y Gestión de Riesgos", "pendiente de validar"]),
    ("skills/discovery/references/discovery-guide.md", [],
     ["Problema y propuesta de valor", "Métricas de éxito (KPIs)", "Alcance y MVP",
      "Restricciones de tiempo y presupuesto", "Modelo de retorno", "Gobernanza y stakeholders",
      "Escala y rendimiento", "Construir vs. comprar (Build vs. Buy)", "Stack y capacidades del equipo",
      "Integraciones y datos", "Seguridad y cumplimiento legal", "Infraestructura y operación",
      "Mantenimiento y costos recurrentes", "Supuestos críticos", "Dependencias externas"]),
    # Tarea 14 — refiner
    ("agents/refiner.md", ["name", "description", "skills"], AGENT_HEADINGS + ["agentic-flow:refine"]),
    ("skills/refine/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["to_refine", "ready", "refinement.md", "story-template.md", "next_id", "refine-clarify"]),
    # Tarea 15 — planner
    ("agents/planner.md", ["name", "description", "skills"], AGENT_HEADINGS + ["agentic-flow:plan"]),
    ("skills/plan/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["Bounded", "Architectural", "plan-design", "plan-spec", "plan-format.md", "in_progress", "planning.md"]),
    ("skills/plan/references/plan-format.md", [], ["Estado: LISTO", "PRELIMINAR", "## Restricciones globales",
                                                   "## Tareas", "## Criterios de aceptación", "TBD"]),
    # Tarea 16 — implementor
    ("agents/implementor.md", ["name", "description", "skills"], AGENT_HEADINGS + ["agentic-flow:implement"]),
    ("skills/implement/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["Estado: LISTO", "PRELIMINAR", "implement-start", "commands.format", "commands.test", "open_pr", "nunca",
      "coding-rules.md", "test-plan-format.md", "pr-description.md"]),
    ("skills/implement/references/test-plan-format.md", [], ["TC-H01", "TC-B01", "TC-E01", "TC-R01",
                                                             "Fuera de alcance", "Valores especiales"]),
    ("skills/implement/references/pr-description.md", [], ["Cambios:", "Criterios de aceptacion:", "sin emojis"]),
    # Tarea 17 — reviewer
    ("agents/reviewer.md", ["name", "description", "skills", "disallowedTools"], AGENT_HEADINGS + ["agentic-flow:review"]),
    ("skills/review/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["get_pr_diff", "post_comments", "review-rules.md", "bloqueante", "líneas añadidas", "general-rules.md", "50 archivos"]),
    ("skills/review/references/general-rules.md", [], ["G-SEC", "G-TEST", "secretos"]),
    # Tarea 18 — tester
    ("agents/tester.md", ["name", "description", "skills"], AGENT_HEADINGS + ["agentic-flow:test", "nunca ejecuta"]),
    ("skills/test/SKILL.md", ["name", "description", "argument-hint"], ROLE_SKILL_HEADINGS +
     ["## Modo generar", "## Modo analizar", "nunca ejecutar", "suite_path", "base_url_env", "BLOQUEADO",
      "results-format.md", "testing.md"]),
    ("skills/test/references/playwright.md", [], ["login manual", "JUnit", "page.pause", "TC-H01"]),
    ("skills/test/references/selenium.md", [], ["login manual", "JUnit", "TC-H01"]),
    ("skills/test/references/cypress.md", [], ["login manual", "JUnit", "TC-H01"]),
    ("skills/test/references/webdriverio.md", [], ["login manual", "JUnit", "TC-H01"]),
    ("skills/test/references/custom.md", [], ["login manual", "JUnit"]),
    ("skills/test/references/results-format.md", [], ["APROBADO", "RECHAZADO", "BLOQUEADO", "correction-plan.md",
                                                      "Causa probable"]),
    # Tarea 19 — vuln-remediator
    ("agents/vuln-remediator.md", ["name", "description", "skills"],
     AGENT_HEADINGS + ["agentic-flow:remediate", "agentic-flow:vcs", "KNOWLEDGE_CANDIDATES"]),
    ("skills/remediate/SKILL.md", ["name", "description", "argument-hint"], ROLE_SKILL_HEADINGS +
     ["## Modo automático", "## Modo manual", "## Ciclo por repo", "remediate-start", "remediate-plan",
      "skip_uncloned", "SECRET", "gitlab_vulns.py", "github_vulns.py", "KNOWLEDGE_CANDIDATES"]),
    ("skills/remediate/references/sources.md", [], ["snapshot", "fix_version", "SECRET"]),
    ("skills/remediate/references/gradle.md", [], ["JAVA_HOME", "update-alternatives", "/usr/libexec/java_home",
                                                   "java_home", "registry_notes", "constraints"]),
    ("skills/remediate/references/maven.md", [], ["JAVA_HOME", "dependencyManagement", "registry_notes"]),
    ("skills/remediate/references/npm.md", [], ["overrides", "ERESOLVE", "npm audit", "package-lock.json"]),
    ("skills/remediate/references/known-cases.md", [], ["bcprov-jdk18on", "2.18.10", "@angular", "Mockito",
                                                        "legacy-peer-deps", ".1"]),
    # Tarea 20 — backport
    ("agents/backport.md", ["name", "description", "skills"],
     AGENT_HEADINGS + ["agentic-flow:backport", "agentic-flow:vcs"]),
    ("skills/backport/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["backport-conflicts", "--diff-filter=U", "Nunca uses `git add .`", "Merge commit", "{production}",
      "git diff --check", "git commit --no-edit"]),
    # Revisión final — correcciones
    ("skills/backport/SKILL.md", [], ["git rev-list --count"]),
    ("skills/test/references/playwright.md", [], ["--no-deps"]),
    *[(f"skills/{name}/SKILL.md", [], ["Raíz del plugin: `${CLAUDE_PLUGIN_ROOT}`"])
      for name in ["backport", "discovery", "implement", "init", "knowledge", "plan", "refine", "remediate", "review",
                   "shared", "test", "tracker", "vcs"]],
    ("skills/remediate/SKILL.md", [], ["`other`", "(id, paquete, archivo)"]),
    ("skills/remediate/references/sources.md", [], ['"other"', "(id, paquete, archivo)"]),
    ("skills/tracker/references/trello.md", [], ["comments", "list_name"]),
    ("skills/vcs/references/bitbucket.md", [], ["--limit"]),
    # Tarea 21 — README y guía
    ("README.md", [], ["## Requisitos", "## Instalación", "## Configuración", "## Primer uso",
                       "## Archivo de conocimiento", "## Comandos", "## Roles", "## Actualizar",
                       "## Desinstalar", "## Solución de problemas", "claude plugin marketplace add",
                       "claude plugin install agentic-flow@agentic-flow-local", "/agentic-flow:init",
                       "examples/", "TRELLO_API_KEY", "JIRA_API_TOKEN", "GITLAB_TOKEN", "GITHUB_TOKEN",
                       "BITBUCKET_TOKEN"]),
    ("docs/getting-started.md", [], ["/agentic-flow:init", "NEEDS_INPUT", "KNOWLEDGE_CANDIDATES"]),
]


class PluginStructureTest(unittest.TestCase):
    def test_expected_components(self):
        missing = []
        for rel, keys, needles in EXPECTED:
            path = ROOT / rel
            if not path.is_file():
                missing.append(f"{rel}: no existe")
                continue
            if path.suffix == ".json":
                continue
            text = path.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            for key in keys:
                if not fm.get(key):
                    missing.append(f"{rel}: falta frontmatter '{key}'")
            for needle in needles:
                if needle not in text:
                    missing.append(f"{rel}: falta '{needle}'")
        self.assertEqual(missing, [], "\n" + "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
