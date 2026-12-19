import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PACKAGE))
import install as inst

class InstallTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="axet install ")
        self.root = Path(self.temp.name) / "project with spaces"
        self.root.mkdir()
        self.layout = inst.project_layout(self.root)
        self.repl = inst.substitution(self.layout, self.root)

    def tearDown(self):
        self.temp.cleanup()

    def run_install(self, **kwargs):
        return inst.install(PACKAGE, self.layout, self.repl, **kwargs)

    def test_installs_every_piece(self):
        self.run_install()
        for name in inst.SKILL_NAMES:
            self.assertTrue((self.layout.skills / name / "SKILL.md").is_file())
        for name in inst.AGENT_NAMES:
            self.assertTrue((self.layout.agents / f"{name}.md").is_file())
        for relative in ("core/shared/runtime.md", "templates/agentic-flow.yaml",
                         "templates/knowledge-module.md", "scripts/jira.py", "scripts/_http.py",
                         "examples/startup-github-trello/README.md"):
            self.assertTrue((self.layout.plugin / relative).is_file(), relative)
        self.assertFalse((self.layout.plugin / "scripts/validate_plugin.py").exists())
        self.assertFalse((self.layout.plugin / "scripts/tests").exists())

    def test_markers_are_replaced_with_project_relative_paths(self):
        self.run_install()
        text = (self.layout.skills / "agentic-flow-plan/SKILL.md").read_text()
        self.assertNotIn("<PLUGIN_ROOT>", text)
        self.assertNotIn("<SKILLS_DIR>", text)
        self.assertIn(".axet-code/agentic-flow/core/shared/overview.md", text)
        self.assertIn(".axet-code/skills/agentic-flow-plan/references/plan-format.md", text)
        agent = (self.layout.agents / "agentic-flow-planner.md").read_text()
        self.assertIn(".axet-code/skills/agentic-flow-plan/SKILL.md", agent)
        self.assertNotIn(str(self.root), text)

    def test_global_uses_absolute_paths_and_env(self):
        env = {"AXET_CONFIG_DIR": str(self.root / "cfg")}
        layout = inst.global_layout(env)
        inst.install(PACKAGE, layout, inst.substitution(layout, None))
        text = (layout.skills / "agentic-flow-plan/SKILL.md").read_text()
        self.assertIn(str(self.root / "cfg/agentic-flow/core/shared/overview.md"), text)
        custom = inst.global_layout({"AXET_CONFIG_DIR": str(self.root / "cfg"),
                                     "AXET_SKILLS_DIR": str(self.root / "s"),
                                     "AXET_AGENTS_DIR": str(self.root / "a")})
        self.assertEqual((custom.skills, custom.agents), (self.root / "s", self.root / "a"))

    def test_dry_run_writes_nothing(self):
        messages = self.run_install(dry_run=True)
        self.assertTrue(messages)
        self.assertFalse((self.root / ".axet-code").exists())

    def test_second_install_does_not_rewrite(self):
        self.run_install()
        files = [p for p in (self.root / ".axet-code").rglob("*") if p.is_file()]
        before = {p: p.stat().st_mtime_ns for p in files}
        messages = self.run_install()
        self.assertTrue(all(m.startswith("Sin cambios") for m in messages))
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in files})

    def test_conflict_prevents_partial_install(self):
        conflict = self.layout.agents / f"{inst.AGENT_NAMES[-1]}.md"
        conflict.parent.mkdir(parents=True)
        conflict.write_text("personalizado")
        with self.assertRaisesRegex(ValueError, "otro contenido"):
            self.run_install()
        self.assertEqual([p for p in (self.root / ".axet-code").rglob("*") if p.is_file()], [conflict])

    def test_overwrite_keeps_foreign_files(self):
        self.run_install()
        foreign = self.layout.agents / "mi-agente.md"
        foreign.write_text("mío")
        target = self.layout.agents / f"{inst.AGENT_NAMES[0]}.md"
        target.write_text("viejo")
        self.run_install(overwrite=True)
        self.assertNotEqual(target.read_text(), "viejo")
        self.assertEqual(foreign.read_text(), "mío")

    def test_symlink_is_never_followed(self):
        outside = self.root / "outside.md"
        outside.write_text("conservar")
        self.layout.agents.mkdir(parents=True)
        (self.layout.agents / f"{inst.AGENT_NAMES[0]}.md").symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "enlace simbólico"):
            self.run_install(overwrite=True)
        self.assertEqual(outside.read_text(), "conservar")

    def test_symlinked_directory_is_rejected(self):
        outside = self.root / "elsewhere"
        outside.mkdir()
        self.layout.skills.parent.mkdir(parents=True)
        self.layout.skills.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "enlace simbólico"):
            self.run_install()
        self.assertEqual(list(outside.iterdir()), [])

    def test_missing_source_piece_prevents_install(self):
        source = Path(self.temp.name) / "pkg"
        shutil.copytree(PACKAGE, source, ignore=shutil.ignore_patterns("__pycache__"))
        (source / "agents/agentic-flow-tester.md").unlink()
        with self.assertRaisesRegex(ValueError, "agentic-flow-tester"):
            inst.install(source, self.layout, self.repl)
        self.assertFalse((self.root / ".axet-code").exists())

    def test_cli_project(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(inst.main(["--project", str(self.root), "--dry-run"]), 0)
            self.assertFalse((self.root / ".axet-code").exists())
            self.assertEqual(inst.main(["--project", str(self.root)]), 0)
        self.assertTrue((self.layout.skills / "agentic-flow-init/SKILL.md").is_file())

    def test_cli_missing_project_is_not_created(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            inst.main(["--project", str(self.root / "missing")])
        self.assertFalse((self.root / "missing").exists())

if __name__ == "__main__":
    unittest.main()
