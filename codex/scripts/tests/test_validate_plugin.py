import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_plugin import (
    check_agents, check_forbidden, check_manifest, check_references, check_skills,
    parse_frontmatter, validate,
)

PACKAGE = Path(__file__).resolve().parents[2]


class ValidatePluginTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="codex relocated ")
        self.root = Path(self.temp.name) / "bundle with spaces"
        shutil.copytree(PACKAGE, self.root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def tearDown(self):
        self.temp.cleanup()

    def change_json(self, relative, transform):
        path = self.root / relative
        value = json.loads(path.read_text())
        transform(value)
        path.write_text(json.dumps(value))

    def test_package_is_relocatable(self):
        self.assertEqual(validate(self.root), [])

    def test_missing_skill_is_detected(self):
        (self.root / "skills/plan/SKILL.md").unlink()
        self.assertTrue(check_skills(self.root))
        self.assertTrue(check_agents(self.root))

    def test_invalid_yaml_is_detected(self):
        (self.root / "skills/init/SKILL.md").write_text("---\nname: [\n---\n")
        self.assertTrue(check_skills(self.root))

    def test_frontmatter_reads_folded_descriptions(self):
        data = parse_frontmatter("---\nname: demo\ndescription: >-\n  primera\n  segunda\n---\ncontenido")
        self.assertEqual(data["description"], "primera segunda")

    def test_invalid_toml_is_detected(self):
        (self.root / "agents/agentic-flow-reviewer.toml").write_text('name = ["unterminated"\n')
        self.assertTrue(check_agents(self.root))

    def test_missing_agent_instructions_are_detected(self):
        (self.root / "agents/agentic-flow-reviewer.toml").write_text(
            'name = "agentic-flow-reviewer"\ndescription = "review"\n')
        self.assertTrue(check_agents(self.root))

    def test_agents_cannot_silently_override_session(self):
        path = self.root / "agents/agentic-flow-reviewer.toml"
        path.write_text(path.read_text() + '\nmodel = "unexpected-model"\n')
        self.assertTrue(check_agents(self.root))

    def test_missing_reference_is_detected(self):
        (self.root / "skills/plan/references/plan-format.md").unlink()
        errors = check_references(self.root)
        self.assertTrue(any("plan-format.md" in e for e in errors))

    def test_manifest_rejects_escaping_paths(self):
        self.change_json("plugin.json", lambda m: m["extensions"]["com.openai"].update(
            {"onboardingSkill": "./../outside/SKILL.md"}))
        self.assertTrue(any("sale del paquete" in e for e in check_manifest(self.root)))

    def test_marketplace_resolves_from_package_root(self):
        self.change_json(".agents/plugins/marketplace.json", lambda m: m["plugins"][0]["source"].update(
            {"path": "./skills"}))
        self.assertTrue(check_manifest(self.root))

    def test_invalid_manifest_types_return_diagnostics(self):
        (self.root / "plugin.json").write_text("[]")
        self.assertTrue(check_manifest(self.root))

    def test_foreign_runtime_config_and_tools_are_detected(self):
        path = self.root / "core/shared/runtime.md"
        path.write_text(path.read_text() + "\nask_question en .agents/agentic-flow.yaml\n")
        errors = check_forbidden(self.root)
        self.assertTrue(any("configuración de Antigravity" in e for e in errors))
        self.assertTrue(any("herramienta de otro cliente" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
