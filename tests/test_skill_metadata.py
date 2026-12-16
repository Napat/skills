"""Regression cases for the portable skill format and executable examples."""
import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from scripts import validate_skill as validator

REPO = Path(__file__).resolve().parents[1]


class MetadataTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "demo"
        self.root.mkdir()
        self.ui = self.root / "agents/openai.yaml"
        self.ui.parent.mkdir()
        self.write("Brief and clear")

    def write(self, description, body=""):
        (self.root / "SKILL.md").write_text(f"---\nname: demo\ndescription: {description}\n---\n{body}")

    def errors(self):
        return "\n".join(validator.validate(self.root))

    def test_multiline_description_and_optional_metadata(self):
        self.assertFalse(self.errors())
        self.write(">\n  ภาษาไทย\n  and English")
        self.assertFalse(self.errors())
        self.write("x" * 1024)
        self.assertFalse(self.errors())
        self.write("x" * 1025)
        self.assertIn("description", self.errors())

    def test_invalid_yaml_and_name(self):
        for desc in ["[broken", "[]", "null", '""', "same\ndescription: other"]:
            with self.subTest(desc=desc):
                self.write(desc)
                self.assertTrue(self.errors())
        self.assertIn("duplicate key", self.errors())
        for name in ["a" * 65, "a--b", "Demo", "other"]:
            (self.root / "SKILL.md").write_text(f"---\nname: {name}\ndescription: test\n---\n")
            self.assertIn("name", self.errors())

    def test_malformed_optional_ui_and_scope(self):
        for invalid in ["[", "interface: []", "interface:\n  display_name: x\n  display_name: y",
                        "policy: {allow_implicit_invocation: 'no'}", "interface: {default_prompt: Use $demo-2}"]:
            with self.subTest(invalid=invalid):
                self.ui.write_text(invalid)
                self.assertIn("openai.yaml", self.errors())
        self.ui.write_text("interface: {default_prompt: Use $demo.}")
        self.assertFalse(self.errors())

    def test_portable_links_and_fenced_examples(self):
        self.write("docs", "[file](references/file.md#part)\n~~~md\n[x](sample)\n~~~\n")
        self.assertIn("SKILL.md:5", self.errors())
        refs = self.root / "references"
        refs.mkdir()
        (refs / "file.md").write_text("[back](../SKILL.md)\n")
        self.assertFalse(self.errors())
        (refs / "file.md").write_text("[outside](../../demo/../another-skill)\n")
        self.assertIn("references/file.md:1", self.errors())

    def test_basic_mode_does_not_guess_complex_yaml(self):
        with patch.object(validator, "yaml", None):
            self.assertFalse(self.errors())
            self.write(">\n  folded")
            self.assertIn("requirements-dev", self.errors())

    def test_reader_guides_and_images_use_the_repository_boundary(self):
        repo = self.root.parent
        docs = repo / "docs" / "examples"
        docs.mkdir(parents=True)
        (repo / "README.md").write_text("[Start](docs/examples/demo.md)")
        (repo / "CONTRIBUTING.md").write_text("[Missing](unknown.md)")
        (docs / "demo.md").write_text(
            "[Package](../../demo/SKILL.md)\n![Diagram](order.png)\n```md\n[x](sample)\n```\n"
        )
        errors = validator.repository_link_errors(repo)
        self.assertEqual(len(errors), 2)
        self.assertIn("CONTRIBUTING.md:1", errors[0])
        self.assertIn("docs/examples/demo.md:2", errors[1])
        (repo / "CONTRIBUTING.md").write_text("[Start](README.md)")
        (docs / "order.png").touch()
        self.assertFalse(validator.repository_link_errors(repo))
        self.write("guide", "[repo only](../docs/examples/demo.md)")
        self.assertIn("non-portable", self.errors())

    def test_confluence_cloud_example_round_trips(self):
        guide = (REPO / "confluence-spec-manager/references/confluence-output.md").read_text()
        get, put = re.findall(r"\x60{3}http\n(.*?)\n\x60{3}", guide, re.S)
        header, raw = put.split("\n\n", 1)
        page = json.loads(raw)
        path = "/wiki/api/v2/pages/" + page["id"]
        self.assertEqual(get, "GET " + path + "?body-format=storage")
        self.assertEqual(header.splitlines()[0], "PUT " + path)
        self.assertEqual(page["version"]["number"], 7 + 1)
        self.assertEqual(page["body"]["representation"], "storage")
        self.assertTrue(ET.fromstring(page["body"]["value"]).text)
        self.assertIn("title", page)
        self.assertEqual(page["status"], "current")
