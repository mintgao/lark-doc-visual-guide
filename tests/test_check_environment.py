#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_environment.py"


def load_module():
    spec = importlib.util.spec_from_file_location("check_environment", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class EnvironmentCheckTests(unittest.TestCase):
    def test_full_mode_when_lark_cli_node_npx_and_python_are_available(self):
        module = load_module()

        def fake_which(name: str) -> str | None:
            return f"/bin/{name}" if name in {"python3", "lark-cli", "node", "npx"} else None

        def fake_version(command: list[str]) -> tuple[int, str]:
            versions = {
                "python3": "Python 3.12.1",
                "lark-cli": "lark-cli version 1.0.45",
                "node": "v25.5.0",
                "npx": "10.9.2",
            }
            return 0, versions[command[0]]

        report = module.detect_environment(which=fake_which, run_version=fake_version)

        self.assertEqual(report["mode"], "full")
        self.assertTrue(report["dependencies"]["lark-cli"]["available"])
        self.assertTrue(report["capabilities"]["read_lark_documents"])
        self.assertTrue(report["capabilities"]["run_whiteboard_cli_via_npx"])

    def test_basic_mode_when_only_python_is_available(self):
        module = load_module()

        def fake_which(name: str) -> str | None:
            return "/bin/python3" if name == "python3" else None

        def fake_version(command: list[str]) -> tuple[int, str]:
            return 0, "Python 3.11.8"

        report = module.detect_environment(which=fake_which, run_version=fake_version)

        self.assertEqual(report["mode"], "basic")
        self.assertFalse(report["capabilities"]["read_lark_documents"])
        self.assertTrue(report["capabilities"]["run_svg_static_checks"])
        self.assertIn("lark-cli", report["missing"])

    def test_json_output_is_machine_readable(self):
        module = load_module()

        report = {
            "mode": "basic",
            "dependencies": {},
            "capabilities": {},
            "missing": ["lark-cli"],
            "next_steps": ["Install lark-cli if direct Lark reading is required."],
        }

        encoded = module.format_json(report)
        decoded = json.loads(encoded)

        self.assertEqual(decoded["mode"], "basic")
        self.assertEqual(decoded["missing"], ["lark-cli"])


if __name__ == "__main__":
    unittest.main()
