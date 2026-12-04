import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from install_agents import AGENT_NAMES, install_agents, main

SOURCE = Path(__file__).resolve().parents[2] / "agents"


class InstallAgentsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="agentic codex ")
        self.root = Path(self.temp.name)
        self.destination = self.root / ".codex" / "agents"

    def tearDown(self):
        self.temp.cleanup()

    def test_install_all_roles_and_preserve_project(self):
        config = self.root / ".codex/config.toml"
        config.parent.mkdir()
        config.write_text('model = "personal-model"\n')
        instructions = self.root / "AGENTS.md"
        instructions.write_text("Instrucciones existentes\n")
        messages = install_agents(SOURCE, self.destination)
        self.assertEqual(len(messages), 7)
        for name in AGENT_NAMES:
            filename = name + ".toml"
            self.assertEqual((self.destination / filename).read_bytes(), (SOURCE / filename).read_bytes())
        self.assertEqual(config.read_text(), 'model = "personal-model"\n')
        self.assertEqual(instructions.read_text(), "Instrucciones existentes\n")
        self.assertFalse((self.root / ".codex/agentic-flow.yaml").exists())

    def test_dry_run_leaves_no_directories(self):
        messages = install_agents(SOURCE, self.destination, dry_run=True)
        self.assertEqual(len(messages), 7)
        self.assertFalse((self.root / ".codex").exists())

    def test_second_install_does_not_rewrite_files(self):
        install_agents(SOURCE, self.destination)
        before = {p.name: p.stat().st_mtime_ns for p in self.destination.iterdir()}
        install_agents(SOURCE, self.destination)
        self.assertEqual(before, {p.name: p.stat().st_mtime_ns for p in self.destination.iterdir()})

    def test_conflict_prevents_partial_install(self):
        self.destination.mkdir(parents=True)
        conflict = self.destination / (AGENT_NAMES[-1] + ".toml")
        conflict.write_text("contenido personalizado")
        with self.assertRaisesRegex(ValueError, "otro contenido"):
            install_agents(SOURCE, self.destination)
        self.assertEqual(list(self.destination.iterdir()), [conflict])
        self.assertEqual(conflict.read_text(), "contenido personalizado")

    def test_overwrite_updates_only_package_roles(self):
        self.destination.mkdir(parents=True)
        custom = self.destination / "my-agent.toml"
        custom.write_text("mi agente")
        updated = self.destination / (AGENT_NAMES[0] + ".toml")
        updated.write_text("viejo")
        install_agents(SOURCE, self.destination, overwrite=True)
        self.assertEqual(updated.read_bytes(), (SOURCE / updated.name).read_bytes())
        self.assertEqual(custom.read_text(), "mi agente")

    def test_symlink_is_never_followed_for_overwrite(self):
        self.destination.mkdir(parents=True)
        outside = self.root / "unrelated.toml"
        outside.write_text("conservar")
        (self.destination / (AGENT_NAMES[-1] + ".toml")).symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "enlace simbólico"):
            install_agents(SOURCE, self.destination, overwrite=True)
        self.assertEqual(outside.read_text(), "conservar")
        self.assertEqual(len(list(self.destination.iterdir())), 1)

    def test_missing_source_prevents_partial_install(self):
        source = self.root / "source"
        source.mkdir()
        (source / (AGENT_NAMES[0] + ".toml")).write_text("primer rol")
        with self.assertRaises(OSError):
            install_agents(source, self.destination)
        self.assertFalse(self.destination.exists())

    def test_project_cli_handles_spaces(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--project", str(self.root), "--dry-run"]), 0)
            self.assertFalse(self.destination.exists())
            self.assertEqual(main(["--project", str(self.root)]), 0)
        self.assertEqual(len(list(self.destination.glob("*.toml"))), 7)

    def test_missing_project_is_not_created(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["--project", str(self.root / "missing")])
        self.assertFalse((self.root / "missing").exists())


if __name__ == "__main__":
    unittest.main()
