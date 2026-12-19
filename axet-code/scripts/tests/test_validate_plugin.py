import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_plugin import (
    check_agents, check_forbidden, check_references, check_skills, parse_frontmatter, validate, yaml,
)

PACKAGE = Path(__file__).resolve().parents[2]

class ValidatePluginTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="axet relocated ")
        self.root = Path(self.temp.name) / "bundle with spaces"
        shutil.copytree(PACKAGE, self.root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def tearDown(self):
        self.temp.cleanup()

    def edit(self, relative, transform):
        path = self.root / relative
        path.write_text(transform(path.read_text()))

    def test_package_is_valid_and_relocatable(self):
        self.assertEqual(validate(PACKAGE), [])
        self.assertEqual(validate(self.root), [])

    def test_templates_and_examples_use_independent_config(self):
        files = [PACKAGE / "templates/agentic-flow.yaml", *PACKAGE.glob("examples/*/agentic-flow.yaml")]
        for path in files:
            with self.subTest(path=path):
                data = yaml.safe_load(path.read_text())
                self.assertEqual(data["version"], 1)
                self.assertEqual(data["knowledge"]["rules_dir"], ".axet-code/rules")
                self.assertFalse(data["review"]["post_comments"])
                for section in ("vcs", "tracker"):
                    self.assertNotIn("token", data[section].get("auth", {}))
                    self.assertNotEqual(data[section].get("access"), "mcp")

    def test_missing_skill_is_detected(self):
        (self.root / "skills/agentic-flow-plan/SKILL.md").unlink()
        self.assertTrue(check_skills(self.root))
        self.assertTrue(check_agents(self.root))

    def test_skill_name_must_match_directory(self):
        self.edit("skills/agentic-flow-init/SKILL.md", lambda t: t.replace("name: agentic-flow-init", "name: init", 1))
        self.assertTrue(any("name no coincide" in e for e in check_skills(self.root)))

    def test_invalid_yaml_is_detected(self):
        (self.root / "skills/agentic-flow-init/SKILL.md").write_text("---\nname: [\n---\n")
        self.assertTrue(check_skills(self.root))

    def test_frontmatter_reads_folded_descriptions(self):
        data = parse_frontmatter("---\nname: demo\ndescription: >-\n  primera\n  segunda\n---\ncontenido")
        self.assertEqual(data["description"], "primera segunda")

    def test_agent_name_field_is_rejected(self):
        self.edit("agents/agentic-flow-reviewer.md", lambda t: t.replace("---\n", "---\nname: x\n", 1))
        self.assertTrue(any("toma el nombre del archivo" in e for e in check_agents(self.root)))

    def test_agent_cannot_delegate(self):
        self.edit("agents/agentic-flow-planner.md", lambda t: t.replace("  - view\n", "  - view\n  - agent\n", 1))
        self.assertTrue(any("no deben delegar" in e for e in check_agents(self.root)))

    def test_unknown_tool_is_rejected(self):
        self.edit("agents/agentic-flow-planner.md", lambda t: t.replace("  - view\n", "  - view_file\n", 1))
        self.assertTrue(any("tools desconocidas" in e for e in check_agents(self.root)))

    def test_reviewer_must_stay_read_only(self):
        self.edit("agents/agentic-flow-reviewer.md", lambda t: t.replace("  - view\n", "  - view\n  - write\n", 1))
        self.assertTrue(any("solo lectura" in e for e in check_agents(self.root)))

    def test_agent_skill_must_exist(self):
        self.edit("agents/agentic-flow-tester.md", lambda t: t.replace("skills: [agentic-flow-test]", "skills: [nope]"))
        self.assertTrue(any("skill inexistente" in e for e in check_agents(self.root)))

    def test_missing_reference_is_detected(self):
        (self.root / "skills/agentic-flow-plan/references/plan-format.md").unlink()
        self.assertTrue(any("plan-format.md" in e for e in check_references(self.root)))

    def test_plugin_root_cannot_point_into_skills(self):
        self.edit("core/shared/overview.md", lambda t: t + "\n`<PLUGIN_ROOT>/skills/agentic-flow-plan/SKILL.md`\n")
        self.assertTrue(any("<SKILLS_DIR>" in e for e in check_references(self.root)))

    def test_foreign_runtime_config_and_tools_are_detected(self):
        self.edit("core/shared/runtime.md", lambda t: t + "\nask_question en .codex/agentic-flow.yaml y $agentic-flow:plan\n")
        errors = check_forbidden(self.root)
        for label in ("configuración de Codex", "herramienta de otro cliente", "espacio de nombres"):
            self.assertTrue(any(label in e for e in errors), label)

    def test_greenfield_discovery_flow_is_wired(self):
        init_text = (PACKAGE / "skills/agentic-flow-init/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("directorio vacío", init_text)
        self.assertIn("%agentic-flow-discovery", init_text)
        detection_text = (PACKAGE / "skills/agentic-flow-init/references/detection.md").read_text(encoding="utf-8")
        self.assertIn("Proyecto desde cero", detection_text)
        guide_text = (PACKAGE / "skills/agentic-flow-discovery/references/discovery-guide.md").read_text(encoding="utf-8")
        for topic in (
            "Problema y propuesta de valor", "Métricas de éxito (KPIs)", "Alcance y MVP",
            "Restricciones de tiempo y presupuesto", "Modelo de retorno", "Gobernanza y stakeholders",
            "Escala y rendimiento", "Construir vs. comprar (Build vs. Buy)", "Stack y capacidades del equipo",
            "Integraciones y datos", "Seguridad y cumplimiento legal", "Infraestructura y operación",
            "Mantenimiento y costos recurrentes", "Supuestos críticos", "Dependencias externas",
        ):
            self.assertIn(topic, guide_text)

    def test_modular_knowledge_is_configured_and_documented(self):
        cfg = yaml.safe_load((PACKAGE / "templates/agentic-flow.yaml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["knowledge"]["modular"], "auto")
        self.assertEqual(cfg["knowledge"]["module_file"], "KNOWLEDGE.md")
        self.assertTrue((PACKAGE / "templates/knowledge-module.md").is_file())
        k_skill = (PACKAGE / "skills/agentic-flow-knowledge/SKILL.md").read_text(encoding="utf-8")
        for needle in ("### split", "templates/knowledge-module.md", "knowledge.modular"):
            self.assertIn(needle, k_skill)
        k_contract = (PACKAGE / "core/shared/knowledge.md").read_text(encoding="utf-8")
        for needle in ("Conocimiento modular por subdirectorio", "Carga bajo demanda", "module_file"):
            self.assertIn(needle, k_contract)

if __name__ == "__main__":
    unittest.main()
