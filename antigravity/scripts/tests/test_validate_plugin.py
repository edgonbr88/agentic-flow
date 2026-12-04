import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_plugin import (  # noqa: E402
    check_agent_skills,
    check_forbidden,
    check_frontmatter,
    check_manifest,
    check_references,
    main,
    parse_frontmatter,
)


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


VALID_MANIFEST = json.dumps(
    {
        "name": "agentic-flow",
        "description": "Plugin de prueba",
        "suggestedPrompts": ["uno", "dos", "tres"],
    }
)
VALID_AGENT = (
    "---\nname: agentic-flow-a\ndescription: hace algo\nmainAgent: true\nsubagent: true\ntools:\n  - view_file\n---\n"
    "Lee la skill `agentic-flow-s`.\n"
)
VALID_SKILL = "---\nname: agentic-flow-s\ndescription: skill\n---\ncuerpo\n"


class ValidatePluginTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_parse_frontmatter_folded_and_list(self):
        fm = parse_frontmatter(
            "---\nname: x\ndescription: >-\n  uno\n  dos\ntools:\n  - view_file\n---\nbody"
        )
        self.assertEqual(fm["name"], "x")
        self.assertEqual(fm["description"], "uno dos")
        self.assertEqual(fm["tools"], ["view_file"])

    def test_parse_frontmatter_absent(self):
        self.assertEqual(parse_frontmatter("# sin frontmatter\n"), {})

    def test_parse_frontmatter_inline_list(self):
        fm = parse_frontmatter("---\nname: r\ntools: [view_file, grep_search]\n---\n")
        self.assertEqual(fm["tools"], ["view_file", "grep_search"])

    def test_manifest_validation(self):
        self.assertEqual(len(check_manifest(self.root)), 1)
        write(self.root, "plugin.json", VALID_MANIFEST)
        self.assertEqual(check_manifest(self.root), [])
        write(self.root, "plugin.json", json.dumps({"name": "x", "description": "y", "unknownKey": 1}))
        self.assertEqual(len(check_manifest(self.root)), 1)

    def test_manifest_logo_check(self):
        write(self.root, "plugin.json", json.dumps({"name": "x", "description": "y", "logo": "assets/logo.svg"}))
        self.assertEqual(len(check_manifest(self.root)), 1)
        write(self.root, "assets/logo.svg", "<svg/>")
        self.assertEqual(check_manifest(self.root), [])

    def test_missing_frontmatter_fields_reported(self):
        write(self.root, "agents/a.md", "---\nname: a\n---\nx\n")
        errors = check_frontmatter(self.root)
        self.assertEqual(len(errors), 4)
        self.assertTrue(all("agents/a.md" in e for e in errors))

    def test_valid_frontmatter_no_errors(self):
        write(self.root, "agents/a.md", VALID_AGENT)
        write(self.root, "skills/agentic-flow-s/SKILL.md", VALID_SKILL)
        self.assertEqual(check_frontmatter(self.root), [])

    def test_forbidden_patterns(self):
        write(
            self.root,
            "skills/agentic-flow-s/SKILL.md",
            VALID_SKILL + "ver /home/alice/x\n${CLAUDE_PLUGIN_ROOT}/a\n",
        )
        errors = check_forbidden(self.root)
        self.assertEqual(len(errors), 2)

    def test_forbidden_tokens(self):
        write(self.root, "templates/x.yaml", "token: glpat-abcdefghij\n")
        self.assertEqual(len(check_forbidden(self.root)), 1)

    def test_real_email_forbidden_example_allowed(self):
        write(self.root, "agents/a.md", VALID_AGENT + "mail dev@example.com\n")
        self.assertEqual(check_forbidden(self.root), [])
        write(self.root, "agents/b.md", VALID_AGENT + "mail juan@empresa.com\n")
        self.assertEqual(len(check_forbidden(self.root)), 1)

    def test_examples_dir_not_scanned(self):
        write(self.root, "examples/x.md", "/home/alice/proyecto\n")
        self.assertEqual(check_forbidden(self.root), [])

    def test_plugin_root_reference_missing(self):
        write(self.root, "skills/agentic-flow-s/SKILL.md", VALID_SKILL + "python3 <PLUGIN_ROOT>/scripts/nope.py\n")
        errors = check_references(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("scripts/nope.py", errors[0])

    def test_plugin_root_reference_existing(self):
        write(self.root, "scripts/ok.py", "")
        write(self.root, "skills/agentic-flow-s/SKILL.md", VALID_SKILL + "`<PLUGIN_ROOT>/scripts/ok.py`\n")
        self.assertEqual(check_references(self.root), [])

    def test_agent_skill_missing(self):
        write(self.root, "agents/a.md", VALID_AGENT.replace("agentic-flow-s", "agentic-flow-ghost"))
        errors = check_agent_skills(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("agentic-flow-ghost", errors[0])

    def test_main_exit_codes(self):
        write(self.root, "plugin.json", VALID_MANIFEST)
        write(self.root, "agents/a.md", VALID_AGENT)
        write(self.root, "skills/agentic-flow-s/SKILL.md", VALID_SKILL)
        self.assertEqual(main([str(self.root)]), 0)
        write(self.root, "agents/b.md", "---\nname: b\n---\n")
        self.assertEqual(main([str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
