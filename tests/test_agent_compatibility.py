#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_repo_text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class PortableAgentContractTests(unittest.TestCase):
    def test_skill_declares_portable_agent_contract(self):
        skill = read_repo_text("SKILL.md")

        self.assertIn("## Portable Agent Contract", skill)
        for phrase in (
            "resolve the skill directory",
            "Do not fabricate Lark content",
            "ask for exported Markdown, transcript, or pasted text",
            "Deliver SVG and PNG",
            "state whether the original document was modified",
        ):
            self.assertIn(phrase, skill)

    def test_agent_compatibility_reference_exists_and_covers_external_agents(self):
        reference = read_repo_text("references/agent-compatibility.md")

        for phrase in (
            "Trae",
            "external agents",
            "<skill-dir>",
            "No direct Lark access",
            "Do not infer private document content from a URL",
            "Compatibility Test Matrix",
        ):
            self.assertIn(phrase, reference)

    def test_readme_includes_non_codex_usage(self):
        readme = read_repo_text("README.md")

        self.assertIn("External agents", readme)
        self.assertIn("clone the repository anywhere", readme)
        self.assertIn("pass the absolute skill path", readme)
        self.assertIn("python3 /path/to/lark-doc-visual-guide/scripts/check_environment.py", readme)

    def test_external_agent_profile_has_portable_prompt(self):
        profile = read_repo_text("agents/external.yaml")

        self.assertIn("$lark-doc-visual-guide", profile)
        self.assertIn("<skill-dir>", profile)
        self.assertIn("SVG and PNG", profile)
        self.assertIn("do not modify the original Lark document", profile)


class ValidateArtifactScriptTests(unittest.TestCase):
    def test_static_validation_passes_good_svg_and_fails_bad_svg(self):
        module = load_module("validate_artifact", ROOT / "scripts" / "validate_artifact.py")

        good = ROOT / "tests" / "fixtures" / "good_guide.svg"
        bad = ROOT / "tests" / "fixtures" / "bad_guide.svg"

        self.assertEqual(module.validate_artifact(good, render=False), 0)
        self.assertEqual(module.validate_artifact(bad, render=False), 1)


if __name__ == "__main__":
    unittest.main()
