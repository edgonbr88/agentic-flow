"""Verifica que los componentes esperados del plugin de Antigravity existen y contienen lo requerido."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_plugin import parse_frontmatter  # noqa: E402

AGENT_HEADINGS = ["## Rol", "## Entradas", "## Salidas", "## Compuertas", "## Detente cuando"]
ROLE_SKILL_HEADINGS = ["## Cuándo usar", "## Procedimiento", "## Reglas", "## Conocimiento", "knowledge.md"]

ROOT = Path(__file__).resolve().parents[2]

EXPECTED: list[tuple[str, list[str], list[str]]] = [
    ("plugin.json", [], []),
    ("assets/logo.svg", [], []),
    ("README.md", [], ["## Instalación", "agy plugin validate", "/agentic-flow-init", ".agents/agentic-flow.yaml"]),
    ("docs/getting-started.md", [], ["/agentic-flow-init", "NEEDS_INPUT", "KNOWLEDGE_CANDIDATES", "invoke_subagent"]),
    # Ejemplos
    ("examples/enterprise-gitlab-jira/agentic-flow.yaml", [], ["gitlab-mcp", "jira-mcp", "PROJECT_KNOWLEDGE.md", ".agents/rules"]),
    ("examples/enterprise-gitlab-jira/rules/review-rules.md", [], ["R-J9", "R-A1", "R-B1", "bloqueante"]),
    ("examples/enterprise-gitlab-jira/rules/coding-rules.md", [], ["ESPv2", "catchError", "openapi.yaml", "spotlessApply"]),
    ("examples/enterprise-gitlab-jira/rules/testing.md", [], ["e2e/pages", "E2E_BASE_URL"]),
    ("examples/enterprise-gitlab-jira/rules/planning.md", [], ["GatewayRoutes", "unit test"]),
    ("examples/enterprise-gitlab-jira/README.md", [], [".agents/", "/agentic-flow-init check"]),
    ("examples/startup-github-trello/agentic-flow.yaml", [], ["trello", "id_prefix: APP", "key-token", ".agents/rules"]),
    ("examples/startup-github-trello/rules/story-template.md", [], ["Criterios de Aceptación", "dbmate"]),
    ("examples/startup-github-trello/README.md", [], [".agents/", "/agentic-flow-init check", "TRELLO_TOKEN"]),
    # Core compartido
    ("core/shared/overview.md", [], ["config.md", "gates.md", "artifacts.md", "knowledge.md"]),
    ("core/shared/config.md", [], [".agents/agentic-flow.yaml", ".agents/rules", "/agentic-flow-init check",
                                   "deployment", "mcp_tools", "auto_gate", "skip_uncloned", "key-token"]),
    ("core/shared/gates.md", [], ["ask_question", "invoke_subagent", "send_message", "## NEEDS_INPUT",
                                  "gate:", "state_file:", "questions:"]),
    ("core/shared/artifacts.md", [], ["plan.md", "test-plan.md", "correction-plan.md", "refinement.md"]),
    ("core/shared/knowledge.md", [], ["## Al iniciar", "## Registro selectivo", "bitácora", "pendiente de validar",
                                      "KNOWLEDGE_CANDIDATES", "## Contradicciones", "feedback: off",
                                      "Conocimiento modular por subdirectorio", "Carga bajo demanda", "module_file"]),
    # Core VCS
    ("core/vcs/overview.md", [], ["## Operaciones", "## Resolución", "## Git local", "## Terminología",
                                  "get_pr_diff", "vuln_findings"]),
    ("core/vcs/references/gitlab.md", [], ["## Self-hosted", "## Merge commit", "scripts/gitlab_vulns.py", "tars-gitlab"]),
    ("core/vcs/references/github.md", [], ["## Self-hosted", "## Merge commit", "scripts/github_vulns.py"]),
    ("core/vcs/references/bitbucket.md", [], ["## Self-hosted", "## Merge commit", "scripts/bitbucket.py"]),
    ("core/vcs/references/custom.md", [], ["/agentic-flow-init edit vcs"]),
    # Core Tracker
    ("core/tracker/overview.md", [], ["## Operaciones", "## Estados lógicos", "## Resolución", "## IDs",
                                      "to_refine", "in_progress", "next_id"]),
    ("core/tracker/references/jira.md", [], ["scripts/jira.py", "## Self-hosted", "tars-jira"]),
    ("core/tracker/references/trello.md", [], ["scripts/trello.py", "next-id", "comments", "list_name"]),
    ("core/tracker/references/github-issues.md", [], ["gh issue"]),
    ("core/tracker/references/linear.md", [], ["| Operación"]),
    ("core/tracker/references/custom.md", [], ["/agentic-flow-init edit tracker"]),
    # Plantillas
    ("templates/agentic-flow.yaml", [], ["vcs:", "tracker:", "testing:", "security:", ".agents/rules",
                                         "auto_gate", "skip_uncloned", "mcp_tools", "deployment", "artifacts_dir",
                                         "modular:", "module_file:"]),
    ("templates/knowledge-base.md", [], ["Visión y dominio de negocio", "Arquitectura y stack", "Flujos end-to-end",
                                         "Modelo de datos", "Riesgos, deuda y trampas", "Mantención de este documento",
                                         "contexto global e índice"]),
    ("templates/knowledge-module.md", [], ["Responsabilidad y alcance", "Stack y comandos locales",
                                           "Estructura interna y flujos clave", "Mantención"]),
    ("templates/agents-md-block.md", [], ["agentic-flow:knowledge:start", "agentic-flow:knowledge:end",
                                          "{{knowledge_primary}}", "bitácora"]),
    ("templates/rules/story-template.md", [], ["## Dimensiones de análisis", "Criterios de aceptación"]),
    ("templates/rules/review-rules.md", [], ["bloqueante", "deuda", "estilo", "## Mapeo de capas"]),
    ("templates/rules/coding-rules.md", [], ["## "]),
    ("templates/rules/testing.md", [], ["## "]),
    ("templates/rules/planning.md", [], ["## "]),
    # Skills invocables (10)
    ("skills/agentic-flow-init/SKILL.md", ["name", "description"],
     ["## Cuándo usar", "## Procedimiento", "## Validación", "## Reglas", "mcp_tools", "ask_question",
      ".agents/agentic-flow.yaml", "agentic-flow-knowledge agents-md", "templates/agentic-flow.yaml",
      "detection.md", "validation.md", ".gitignore", "agentic-flow-discovery", "directorio vacío"]),
    ("skills/agentic-flow-init/references/detection.md", [],
     ["mcp_config.json", "playwright.config", "glab auth status", "gh auth status", "Proyecto desde cero"]),
    ("skills/agentic-flow-init/references/validation.md", [], ["scripts/trello.py", "gh api user", "scripts/jira.py", "glab api user"]),
    ("skills/agentic-flow-discovery/SKILL.md", ["name", "description"],
     ["## Cuándo usar", "## Procedimiento", "## Reglas", "discovery-guide.md", "templates/knowledge-base.md",
      "Aspectos de Negocio", "Aspectos Técnicos", "Alineación y Gestión de Riesgos", "pendiente de validar"]),
    ("skills/agentic-flow-discovery/references/discovery-guide.md", [],
     ["Problema y propuesta de valor", "Métricas de éxito (KPIs)", "Alcance y MVP",
      "Restricciones de tiempo y presupuesto", "Modelo de retorno", "Gobernanza y stakeholders",
      "Escala y rendimiento", "Construir vs. comprar (Build vs. Buy)", "Stack y capacidades del equipo",
      "Integraciones y datos", "Seguridad y cumplimiento legal", "Infraestructura y operación",
      "Mantenimiento y costos recurrentes", "Supuestos críticos", "Dependencias externas"]),
    ("skills/agentic-flow-knowledge/SKILL.md", ["name", "description"],
     ["## Cuándo usar", "## Procedimiento", "## Reglas", "### generate", "### split", "### refresh", "### audit",
      "### agents-md", "invoke_subagent", "research", "AGENTS.md", "GEMINI.md", "templates/agents-md-block.md",
      "templates/knowledge-module.md"]),
    ("skills/agentic-flow-knowledge/references/analysis-checklist.md", [], ["DDL", "CI", "AGENTS.md"]),
    ("skills/agentic-flow-knowledge/references/interview-guide.md", [], ["pendiente de validar", "suficiente", "no sé"]),
    ("skills/agentic-flow-refine/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["to_refine", "ready", "refinement.md", "story-template.md", "next_id", "refine-clarify"]),
    ("skills/agentic-flow-plan/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["Bounded", "Architectural", "plan-design", "plan-spec", "plan-format.md", "in_progress", "planning.md"]),
    ("skills/agentic-flow-plan/references/plan-format.md", [], ["Estado: LISTO", "PRELIMINAR", "## Tareas"]),
    ("skills/agentic-flow-implement/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["Estado: LISTO", "implement-start", "commands.format", "commands.test", "open_pr", "coding-rules.md"]),
    ("skills/agentic-flow-implement/references/test-plan-format.md", [], ["TC-H01", "TC-B01", "TC-E01", "TC-R01"]),
    ("skills/agentic-flow-implement/references/pr-description.md", [], ["Cambios:", "Criterios de aceptacion:"]),
    ("skills/agentic-flow-review/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["get_pr_diff", "post_comments", "review-rules.md", "bloqueante", "líneas añadidas", "general-rules.md"]),
    ("skills/agentic-flow-review/references/general-rules.md", [], ["G-SEC", "G-TEST", "secretos"]),
    ("skills/agentic-flow-test/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["## Modo generar", "## Modo analizar", "nunca ejecutar", "suite_path", "base_url_env", "BLOQUEADO"]),
    ("skills/agentic-flow-test/references/results-format.md", [], ["/agentic-flow-test results", "correction-plan.md"]),
    ("skills/agentic-flow-remediate/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["## Modo automático", "## Modo manual", "## Ciclo por repo", "invoke_subagent", "agentic-flow-vuln-remediator",
      "remediate-start", "remediate-plan", "skip_uncloned", "SECRET", "KNOWLEDGE_CANDIDATES"]),
    ("skills/agentic-flow-backport/SKILL.md", ["name", "description"], ROLE_SKILL_HEADINGS +
     ["backport-conflicts", "--diff-filter=U", "git rev-list --count", "Merge commit", "git diff --check"]),
    # Agentes (7)
    ("agents/agentic-flow-refiner.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-refine", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-planner.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-plan", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-implementor.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-implement", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-reviewer.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-review", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-tester.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-test", "nunca ejecuta", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-vuln-remediator.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-remediate", "KNOWLEDGE_CANDIDATES", ".agents/agentic-flow.yaml"]),
    ("agents/agentic-flow-backport.md", ["name", "description", "mainAgent", "subagent", "tools"],
     AGENT_HEADINGS + ["agentic-flow-backport", ".agents/agentic-flow.yaml"]),
]


class PluginStructureTest(unittest.TestCase):
    def test_reviewer_is_read_only(self):
        fm = parse_frontmatter((ROOT / "agents/agentic-flow-reviewer.md").read_text(encoding="utf-8"))
        tools = fm.get("tools") or []
        for forbidden in ("write_to_file", "replace_file_content", "multi_replace_file_content"):
            self.assertNotIn(forbidden, tools, f"reviewer no debe tener herramienta de escritura '{forbidden}'")
    def test_expected_components(self):
        missing = []
        for rel, keys, needles in EXPECTED:
            path = ROOT / rel
            if not path.is_file():
                missing.append(f"{rel}: no existe")
                continue
            if path.suffix in (".json", ".svg"):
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

    def test_all_skills_declare_plugin_root_resolution(self):
        skill_names = [
            "agentic-flow-backport",
            "agentic-flow-discovery",
            "agentic-flow-implement",
            "agentic-flow-init",
            "agentic-flow-knowledge",
            "agentic-flow-plan",
            "agentic-flow-refine",
            "agentic-flow-remediate",
            "agentic-flow-review",
            "agentic-flow-test",
        ]
        for name in skill_names:
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("Raíz del plugin (`<PLUGIN_ROOT>`)", text, f"{name} no declara resolución de <PLUGIN_ROOT>")


if __name__ == "__main__":
    unittest.main()
