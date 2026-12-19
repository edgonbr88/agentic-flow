import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_plugin import tomllib, validate, yaml

ROOT = Path(__file__).resolve().parents[2]


class PluginStructureTest(unittest.TestCase):
    def test_complete_package(self):
        self.assertEqual(validate(ROOT), [])

    def test_template_and_examples_use_independent_config(self):
        files = [ROOT / "templates/agentic-flow.yaml", *ROOT.glob("examples/*/agentic-flow.yaml")]
        for path in files:
            with self.subTest(path=path):
                data = yaml.safe_load(path.read_text())
                self.assertEqual(data["version"], 1)
                self.assertEqual(data["knowledge"]["rules_dir"], ".codex/rules")
                self.assertFalse(data["review"]["post_comments"])
                for section in ("vcs", "tracker"):
                    self.assertNotIn("token", data[section].get("auth", {}))

    def test_native_config_enables_the_declared_plugin(self):
        config = tomllib.loads((ROOT / "templates/config.toml").read_text())
        self.assertEqual(config["plugins"], {"agentic-flow@agentic-flow-codex-local": {"enabled": True}})
        self.assertNotIn("mcp_servers", config)
        self.assertNotIn("model", config)

    def test_greenfield_discovery_flow_is_wired(self):
        init_text = (ROOT / "skills/init/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("directorio vacío", init_text)
        self.assertIn("$agentic-flow:discovery", init_text)
        detection_text = (ROOT / "skills/init/references/detection.md").read_text(encoding="utf-8")
        self.assertIn("Proyecto desde cero", detection_text)
        guide_text = (ROOT / "skills/discovery/references/discovery-guide.md").read_text(encoding="utf-8")
        for topic in (
            "Problema y propuesta de valor", "Métricas de éxito (KPIs)", "Alcance y MVP",
            "Restricciones de tiempo y presupuesto", "Modelo de retorno", "Gobernanza y stakeholders",
            "Escala y rendimiento", "Construir vs. comprar (Build vs. Buy)", "Stack y capacidades del equipo",
            "Integraciones y datos", "Seguridad y cumplimiento legal", "Infraestructura y operación",
            "Mantenimiento y costos recurrentes", "Supuestos críticos", "Dependencias externas",
        ):
            self.assertIn(topic, guide_text)

    def test_modular_knowledge_is_configured_and_documented(self):
        cfg = yaml.safe_load((ROOT / "templates/agentic-flow.yaml").read_text(encoding="utf-8"))
        self.assertEqual(cfg["knowledge"]["modular"], "auto")
        self.assertEqual(cfg["knowledge"]["module_file"], "KNOWLEDGE.md")
        self.assertTrue((ROOT / "templates/knowledge-module.md").is_file())
        k_skill = (ROOT / "skills/knowledge/SKILL.md").read_text(encoding="utf-8")
        for needle in ("### split", "templates/knowledge-module.md", "knowledge.modular"):
            self.assertIn(needle, k_skill)
        k_contract = (ROOT / "core/shared/knowledge.md").read_text(encoding="utf-8")
        for needle in ("Conocimiento modular por subdirectorio", "Carga bajo demanda", "module_file"):
            self.assertIn(needle, k_contract)


if __name__ == "__main__":
    unittest.main()
