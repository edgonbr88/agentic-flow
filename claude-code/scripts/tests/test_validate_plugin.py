import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_plugin import (  # noqa: E402
    check_agent_skills,
    check_forbidden,
    check_frontmatter,
    check_references,
    main,
    parse_frontmatter,
)


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


VALID_AGENT = "---\nname: a\ndescription: hace algo\nskills:\n  - agentic-flow:s\n---\ncuerpo\n"
VALID_SKILL = "---\nname: s\ndescription: skill\n---\ncuerpo\n"


class ValidatePluginTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_parse_frontmatter_folded_and_list(self):
        fm = parse_frontmatter(
            "---\nname: x\ndescription: >\n  uno\n  dos\nskills:\n  - agentic-flow:plan\n---\nbody"
        )
        self.assertEqual(fm["name"], "x")
        self.assertEqual(fm["description"], "uno dos")
        self.assertEqual(fm["skills"], ["agentic-flow:plan"])

    def test_parse_frontmatter_absent(self):
        self.assertEqual(parse_frontmatter("# sin frontmatter\n"), {})

    def test_parse_frontmatter_inline_list(self):
        fm = parse_frontmatter("---\nname: r\ndisallowedTools: [Write, Edit]\n---\n")
        self.assertEqual(fm["disallowedTools"], ["Write", "Edit"])

    def test_missing_description_reported(self):
        write(self.root, "agents/a.md", "---\nname: a\n---\nx\n")
        errors = check_frontmatter(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("agents/a.md", errors[0])

    def test_valid_frontmatter_no_errors(self):
        write(self.root, "agents/a.md", VALID_AGENT)
        write(self.root, "skills/s/SKILL.md", VALID_SKILL)
        self.assertEqual(check_frontmatter(self.root), [])

    def test_forbidden_patterns(self):
        write(self.root, "skills/s/SKILL.md", VALID_SKILL + "ver /home/alice/x\nver /Users/bob/y\n")
        errors = check_forbidden(self.root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all("skills/s/SKILL.md" in e for e in errors))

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
        write(self.root, "skills/s/SKILL.md", VALID_SKILL + "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/nope.py\n")
        errors = check_references(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("scripts/nope.py", errors[0])

    def test_plugin_root_reference_existing(self):
        write(self.root, "scripts/ok.py", "")
        write(self.root, "skills/s/SKILL.md", VALID_SKILL + "`${CLAUDE_PLUGIN_ROOT}/scripts/ok.py`\n")
        self.assertEqual(check_references(self.root), [])

    def test_agent_skill_missing(self):
        write(self.root, "agents/a.md", VALID_AGENT.replace("agentic-flow:s", "agentic-flow:ghost"))
        errors = check_agent_skills(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("ghost", errors[0])

    def test_main_exit_codes(self):
        write(self.root, "agents/a.md", VALID_AGENT)
        write(self.root, "skills/s/SKILL.md", VALID_SKILL)
        self.assertEqual(main([str(self.root)]), 0)
        write(self.root, "agents/b.md", "---\nname: b\n---\n")
        self.assertEqual(main([str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
