"""Real Nix fixture behavior and Home Manager skill source wiring."""

import json
import unittest
from functools import cache

from tests.support import HOSTS, ROOT, USER, run_nix


@cache
def skill_snapshot(host):
    expression = f"""
      let
        flake = builtins.getFlake {json.dumps(str(ROOT))};
        files = flake.darwinConfigurations.{host}.config.{USER}.home.file;
        repos = [ "superpowers" "tjmaynes-skills" "mattpocock-skills"
                  "addyosmani-agent-skills" "last30days-skill" "archify" "humanizer" ];
        skills = [ "brainstorming" "agentsmd-generator" "grill-me" "grilling"
                   "interview-me" "last30days" "archify" "humanizer" ];
      in {{
        sources = builtins.listToAttrs (map (name: {{
          inherit name;
          value = flake.inputs.${{name}}.outPath;
        }}) repos);
        files = builtins.listToAttrs (map (name: {{
          inherit name;
          value = {{
            source = toString files.".agents/skills/${{name}}".source;
            onChange = files.".agents/skills/${{name}}".onChange;
          }};
        }}) skills);
      }}
    """
    return json.loads(run_nix("eval", "--impure", "--json", "--expr", expression))


class AgentSkillsTests(unittest.TestCase):
    def test_skill_discovery_filters_and_rejects_invalid_repositories(self):
        checks = json.loads(
            run_nix(
                "eval",
                "--impure",
                "--json",
                "--file",
                "tests/fixtures/agent-skills.nix",
            )
        )
        expected = {
            "discovers-valid-skills",
            "discovers-root-skill",
            "rejects-invalid-root-skill",
            "filters-included-skills",
            "rejects-duplicate-repositories",
            "rejects-duplicate-targets",
            "rejects-missing-subdirectory",
            "rejects-duplicate-includes",
            "rejects-unknown-includes",
            "rejects-structurally-invalid-includes",
        }
        self.assertEqual(set(checks), expected)
        for name, passed in checks.items():
            with self.subTest(contract=name):
                self.assertIs(passed, True)

    def test_hosts_link_skills_from_locked_sources(self):
        for repository, subdir, skills in (
            ("superpowers", "skills", ("brainstorming",)),
            ("tjmaynes-skills", "skills", ("agentsmd-generator",)),
            ("mattpocock-skills", "skills/productivity", ("grill-me", "grilling")),
            ("addyosmani-agent-skills", "skills", ("interview-me",)),
            ("last30days-skill", "skills", ("last30days",)),
            ("archify", ".", ("archify",)),
        ):
            for host in HOSTS:
                snapshot = skill_snapshot(host)
                source = snapshot["sources"][repository]
                for skill in skills:
                    with self.subTest(host=host, repository=repository, skill=skill):
                        self.assertEqual(
                            snapshot["files"][skill]["source"],
                            f"{source}/{subdir}/{skill}",
                        )

    def test_hosts_link_root_skill_from_locked_source(self):
        for host in HOSTS:
            with self.subTest(host=host):
                snapshot = skill_snapshot(host)
                self.assertEqual(
                    snapshot["files"]["humanizer"]["source"],
                    snapshot["sources"]["humanizer"],
                )

    def test_managed_skills_report_changes_during_activation(self):
        for host in HOSTS:
            for skill in ("brainstorming", "humanizer"):
                with self.subTest(host=host, skill=skill):
                    hook = skill_snapshot(host)["files"][skill]["onChange"]
                    self.assertIn(f"Installed or updated agent skill: {skill}", hook)
