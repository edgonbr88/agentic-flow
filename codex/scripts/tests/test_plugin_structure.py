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


if __name__ == "__main__":
    unittest.main()
