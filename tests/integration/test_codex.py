"""Verify native Home Manager Codex and MCP configuration."""

import unittest
from pathlib import Path

from tests.support import HOSTS, PACKAGE_PNAMES, USER, eval_json


class CodexHomeTests(unittest.TestCase):
    def test_last30days_dependencies_are_installed(self):
        expected = {
            "printing-press-library",
            "digg-pp-cli",
            "arxiv-pp-cli",
            "techmeme-pp-cli",
            "yahoo-finance-pp-cli",
        }
        for host, config in HOSTS.items():
            with self.subTest(host=host):
                packages = eval_json(
                    f"{config}.{USER}.home.packages", apply=PACKAGE_PNAMES
                )
                self.assertTrue(expected.issubset(packages))

    def test_home_assistant_mcp_uses_the_official_endpoint(self):
        for host, config in HOSTS.items():
            with self.subTest(host=host):
                self.assertEqual(
                    eval_json(
                        f'{config}.{USER}.programs.mcp.servers."home-assistant".url'
                    ),
                    "https://home.example.invalid/api/mcp",
                )

    def test_global_instructions_are_installed_for_each_host(self):
        expected = (
            Path(__file__).resolve().parents[2] / "modules/common/home/ai/context.md"
        ).read_text()
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                self.assertEqual(
                    eval_json(
                        f'{home}.home.file.".codex/AGENTS.md".source',
                        apply="builtins.readFile",
                    ),
                    expected,
                )

    def test_playwright_mcp_uses_the_pinned_package(self):
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                command = eval_json(f"{home}.programs.mcp.servers.playwright.command")
                self.assertEqual(
                    command,
                    eval_json(
                        f"{config.removesuffix('.config')}.pkgs.playwright-mcp.outPath"
                    )
                    + "/bin/playwright-mcp",
                )
                self.assertEqual(
                    eval_json(f"{home}.programs.mcp.servers.playwright.args"), []
                )

    def test_rea_mcp_and_skill_share_the_pinned_package(self):
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                command = eval_json(f"{home}.programs.mcp.servers.rea.command")
                self.assertTrue(command.endswith("/bin/rea"))
                packages = eval_json(f"{home}.home.packages", apply=PACKAGE_PNAMES)
                self.assertIn("rea-agents", packages)
                self.assertIn("frida-tools", packages)
                self.assertEqual(
                    eval_json(f"{home}.programs.mcp.servers.rea.args"), ["mcp"]
                )
                skill = eval_json(
                    f'{home}.home.file.".agents/skills/reverse-engineer-anything".source'
                )
                self.assertEqual(
                    skill,
                    command.removesuffix("/bin/rea")
                    + "/lib/node_modules/rea-agents/skills/reverse-engineer-anything",
                )

    def test_codex_uses_native_mutable_settings_and_llm_agents_package(self):
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                self.assertIs(eval_json(f"{home}.programs.codex.enable"), True)
                self.assertIs(eval_json(f"{home}.programs.codex.mutableSettings"), True)
                self.assertIs(
                    eval_json(f"{home}.programs.codex.enableMcpIntegration"), True
                )
                self.assertIs(eval_json(f"{home}.programs.mcp.enable"), True)
                self.assertEqual(
                    eval_json(f"{home}.programs.codex.package.pname"), "codex"
                )
                self.assertEqual(
                    eval_json(f"{home}.programs.codex.settings.model"),
                    "gpt-6.1-terra",
                )
                self.assertEqual(
                    eval_json(f"{home}.programs.codex.settings.model_reasoning_effort"),
                    "high",
                )
                self.assertIs(
                    eval_json(f"{home}.programs.codex.settings.features.js_repl"),
                    True,
                )

    def test_user_config_is_merged_without_an_immutable_home_file(self):
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                activation = eval_json(f"{home}.home.activation.codexMutableSettings")
                self.assertIn("linkGeneration", activation["after"])
                self.assertIn("/.codex/config.toml", activation["data"])
                files = eval_json(
                    f"{home}.home.file", apply="files: builtins.attrNames files"
                )
                self.assertNotIn(".codex/config.toml", files)
                self.assertNotIn(".codex/auth.json", files)
                self.assertNotIn(".config/codex-nix/managed.json", files)

    def test_home_manager_does_not_manage_project_overrides(self):
        for host, config in HOSTS.items():
            home = f"{config}.{USER}"
            with self.subTest(host=host):
                self.assertEqual(eval_json(f"{home}.programs.codex.profiles"), {})
                files = eval_json(
                    f"{home}.home.file", apply="files: builtins.attrNames files"
                )
                self.assertFalse(any("consulting/sproutup" in path for path in files))
