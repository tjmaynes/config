"""Gaia contracts remain evaluation-only so they can run on Linux."""

import unittest

from tests.support import (
    HOSTS,
    PACKAGE_NAMES,
    PACKAGE_PNAMES,
    USER,
    eval_json,
    eval_raw,
)

CONFIG = HOSTS["gaia"]
HOME = f"{CONFIG}.{USER}"


class GaiaTests(unittest.TestCase):
    def test_mpv_is_enabled_for_the_workstation(self):
        self.assertIs(eval_json(f"{HOME}.programs.mpv.enable"), True)

    def test_chatgpt_opens_at_graphical_login(self):
        agent = eval_json(
            f"{HOME}.launchd.agents", apply="agents: agents.open-chatgpt or null"
        )
        self.assertIsNotNone(agent)
        self.assertIs(agent["enable"], True)
        self.assertEqual(agent["domain"], "gui")
        config = agent["config"]
        self.assertEqual(
            config["ProgramArguments"], ["/usr/bin/open", "/Applications/ChatGPT.app"]
        )
        self.assertEqual(config["LimitLoadToSessionType"], "Aqua")
        self.assertIs(config["RunAtLoad"], True)
        self.assertIs(config["KeepAlive"], False)

    def test_nix_garbage_collection_runs_weekly_as_root(self):
        daemon = eval_json(f"{CONFIG}.launchd.daemons.nix-gc")
        self.assertTrue(daemon["command"].endswith("/bin/nix-collect-garbage -d"))
        config = daemon["serviceConfig"]
        self.assertIn(config["UserName"], (None, "root"))
        self.assertIs(config["RunAtLoad"], False)
        self.assertEqual(
            config["StartCalendarInterval"],
            [{"Weekday": 7, "Hour": 3, "Minute": 15, "Day": None, "Month": None}],
        )

    def test_mail_sync_runs_nightly_in_the_user_environment(self):
        agent = eval_json(f"{HOME}.launchd.agents.sync-icloud-mail")
        self.assertIs(agent["enable"], True)
        config = agent["config"]
        self.assertEqual(
            config["StartCalendarInterval"],
            {"Hour": 2, "Minute": 0, "Day": None, "Month": None, "Weekday": None},
        )
        self.assertEqual(
            config["ProgramArguments"],
            ["/etc/profiles/per-user/tjmaynes/bin/sync-icloud-mail"],
        )
        self.assertEqual(config["EnvironmentVariables"]["HOME"], "/Users/tjmaynes")
        self.assertIs(config["RunAtLoad"], False)
        self.assertIs(config["KeepAlive"], False)
        for key, filename in (
            ("StandardOutPath", "stdout.log"),
            ("StandardErrorPath", "stderr.log"),
        ):
            with self.subTest(key=key):
                self.assertEqual(
                    config[key], f"/Users/tjmaynes/workspace/mailbox/logs/{filename}"
                )

    def test_mail_log_directory_exists_before_agent_setup(self):
        activation = eval_json(f"{HOME}.home.activation.ensureICloudMailLogDirectory")
        self.assertIn("writeBoundary", activation["after"])
        self.assertIn("setupLaunchAgents", activation["before"])
        self.assertIn(
            'run mkdir -p -- "/Users/tjmaynes/workspace/mailbox/logs"',
            activation["data"],
        )

    def test_atuin_uses_homebrew_without_a_conflicting_nix_package(self):
        brews = eval_json(f"{CONFIG}.homebrew.brews")
        self.assertIn("atuin", [brew["name"] for brew in brews])
        self.assertIs(eval_json(f"{HOME}.programs.atuin.enable"), False)
        self.assertNotIn(
            "atuin", eval_json(f"{HOME}.home.packages", apply=PACKAGE_PNAMES)
        )
        self.assertIn(
            'eval "$(/opt/homebrew/bin/atuin init zsh)"',
            eval_json(f"{HOME}.programs.zsh.initContent"),
        )

    def test_homebrew_commands_are_on_the_system_path(self):
        paths = eval_json(f"{CONFIG}.environment.systemPath").split(":")
        for path in ("/opt/homebrew/bin", "/opt/homebrew/sbin"):
            with self.subTest(path=path):
                self.assertIn(path, paths)
                self.assertLess(
                    paths.index("/run/current-system/sw/bin"), paths.index(path)
                )

    def test_syncthing_launch_agents_are_absent(self):
        agents = eval_json(f"{HOME}.launchd.agents", apply="builtins.attrNames")
        self.assertNotIn("syncthing", agents)
        self.assertNotIn("syncthing-init", agents)

    def test_host_identity_and_state_version(self):
        self.assertEqual(eval_json(f"{CONFIG}.networking.hostName"), "gaia")
        self.assertEqual(eval_json(f"{CONFIG}.system.stateVersion"), 4)

    def test_emacs_runs_without_a_background_service(self):
        self.assertIs(eval_json(f"{HOME}.programs.emacs.enable"), True)
        self.assertIs(eval_json(f"{HOME}.services.emacs.enable"), False)

    def test_application_bundles_are_copied(self):
        self.assertIs(eval_json(f"{HOME}.targets.darwin.copyApps.enable"), True)
        self.assertIs(eval_json(f"{HOME}.targets.darwin.linkApps.enable"), False)

    def test_screenshot_directory_is_created_on_activation(self):
        self.assertEqual(
            eval_json(f"{CONFIG}.system.defaults.screencapture.location"),
            "/Users/tjmaynes/workspace/screencaptures",
        )
        self.assertIn(
            'run mkdir -p -- "/Users/tjmaynes/workspace/screencaptures"',
            eval_raw(f"{HOME}.home.activation.ensureScreencaptureDirectory.data"),
        )

    def test_appearance_and_keyboard_preferences(self):
        for option, expected in {
            "AppleInterfaceStyle": "Dark",
            "AppleInterfaceStyleSwitchesAutomatically": False,
            "AppleKeyboardUIMode": 2,
        }.items():
            with self.subTest(option=option):
                self.assertEqual(
                    eval_json(f"{CONFIG}.system.defaults.NSGlobalDomain.{option}"),
                    expected,
                )

    def test_gui_applications_are_system_packages(self):
        packages = eval_json(
            f"{CONFIG}.environment.systemPackages", apply=PACKAGE_PNAMES
        )
        for package in (
            "ghostty-bin",
            "obsidian",
            "bitwarden-desktop",
        ):
            with self.subTest(package=package):
                self.assertIn(package, packages)
        self.assertNotIn("google-chrome", packages)

    def test_hermes_desktop_is_managed_by_home_manager(self):
        packages = eval_json(f"{HOME}.home.packages", apply=PACKAGE_PNAMES)
        self.assertIn("hermes-desktop", packages)
        names = eval_json(f"{HOME}.home.packages", apply=PACKAGE_NAMES)
        self.assertTrue(any(name.startswith("hermes-agent-") for name in names))
        casks = eval_json(f"{CONFIG}.homebrew.casks")
        self.assertNotIn("hermes-desktop", [cask["name"] for cask in casks])

    def test_hermes_mobile_connector_is_installed_by_home_manager(self):
        self.assertEqual(
            eval_json(
                f"{HOME}.services.hermes-agent.extraPlugins", apply=PACKAGE_NAMES
            ),
            ["hermes-mobile-app-connector"],
        )
        self.assertEqual(
            eval_json(f"{HOME}.services.hermes-agent.settings.plugins.enabled"),
            ["hermes-mobile-app-connector"],
        )

    def test_hermes_gateway_is_managed_by_home_manager(self):
        self.assertIs(eval_json(f"{HOME}.services.hermes-agent.enable"), True)
        agent = eval_json(f"{HOME}.launchd.agents.hermes-agent.config")
        self.assertTrue(agent["ProgramArguments"][0].endswith("/bin/hermes"))
        self.assertEqual(agent["ProgramArguments"][1:], ["gateway"])
        self.assertEqual(
            agent["EnvironmentVariables"]["HERMES_MANAGED"], "home-manager"
        )
        self.assertEqual(
            eval_json(f"{HOME}.services.hermes-agent.settings.webapp"),
            {"enabled": True, "host": "127.0.0.1", "port": 9120},
        )
        self.assertNotIn(
            "hermes/config.yaml",
            eval_json(f"{CONFIG}.environment.etc", apply="builtins.attrNames"),
        )

    def test_hindsight_is_managed_by_home_manager(self):
        packages = eval_json(f"{HOME}.home.packages", apply=PACKAGE_PNAMES)
        self.assertIn("hindsight", packages)

    def test_freefall_is_available_to_hermes(self):
        packages = eval_json(
            f"{CONFIG}.environment.systemPackages", apply=PACKAGE_PNAMES
        )
        self.assertIn("freefall-app", packages)
        server = eval_json(
            f"{HOME}.services.hermes-agent.settings.mcp_servers.freefall"
        )
        self.assertIn(
            "freefall-app-0.4.0/Applications/Freefall.app/", server["command"]
        )
        self.assertTrue(server["command"].endswith("/brain/python/bin/python3"))
        self.assertEqual(server["args"], ["-m", "freefall.cli", "mcp"])

    def test_hermes_uses_shared_skills_and_mcp_servers(self):
        config = eval_json(f"{HOME}.services.hermes-agent.settings")
        self.assertEqual(
            config["skills"]["external_dirs"], ["/Users/tjmaynes/.agents/skills"]
        )
        for name in ("playwright", "rea"):
            with self.subTest(server=name):
                server = config["mcp_servers"][name]
                self.assertEqual(
                    server["command"],
                    eval_json(f"{HOME}.programs.mcp.servers.{name}.command"),
                )
                self.assertEqual(
                    server.get("args", []),
                    eval_json(f"{HOME}.programs.mcp.servers.{name}.args"),
                )

    def test_podman_is_installed_without_managing_user_machines(self):
        packages = eval_json(f"{HOME}.home.packages", apply=PACKAGE_PNAMES)
        self.assertIn("podman", packages)
        self.assertIs(eval_json(f"{HOME}.services.podman.enable"), False)
        brews = eval_json(f"{CONFIG}.homebrew.brews")
        self.assertNotIn("podman", [brew["name"] for brew in brews])

    def test_homebrew_casks(self):
        taps = eval_json(f"{CONFIG}.homebrew.taps")
        self.assertIn("pistachionet/awake", [tap["name"] for tap in taps])
        casks = eval_json(f"{CONFIG}.homebrew.casks")
        self.assertEqual(
            [cask["name"] for cask in casks],
            [
                "pistachionet/awake/awake",
                "blender",
                "chatgpt",
                "display-pilot",
                "google-chrome",
                "signal",
                "steam",
                "vcv-rack",
                "tailscale-app",
                "imageoptim",
            ],
        )

    def test_font_packages(self):
        self.assertEqual(
            eval_json(f"{CONFIG}.fonts.packages", apply=PACKAGE_PNAMES),
            [
                "nerd-fonts-inconsolata",
                "linux-libertine",
                "libre-baskerville",
            ],
        )

    def test_system_derivation_evaluates_without_building(self):
        self.assertTrue(
            eval_raw(f"{CONFIG}.system.build.toplevel.drvPath").endswith(".drv")
        )
