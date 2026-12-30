{
  config,
  home-manager,
  lib,
  llm-agents,
  pkgs,
  user,
  ...
}:
let
  hermes = llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.hermes-agent;
  # Gaia is the only supported Darwin host and uses aarch64-darwin. Imports
  # cannot depend on pkgs, so select its pinned source explicitly here.
  hermesForModule = llm-agents.packages.aarch64-darwin.hermes-agent;
  hermesModule =
    (import "${hermesForModule.src}/nix/homeManagerModules.nix" {
      inputs.self.packages.aarch64-darwin.default = hermesForModule;
    }).flake.homeManagerModules.default;
  hermesModulePython = pkgs.writeShellScriptBin "python3" ''
    export PYTHONPATH=${lib.escapeShellArg "${hermes.unwrapped}/${hermes.python.sitePackages}"}''${PYTHONPATH:+:$PYTHONPATH}
    exec ${hermes.pythonEnv}/bin/python3 "$@"
  '';
  freefall = pkgs.callPackage ./packages/freefall.nix { };
  mcp = import "${home-manager}/modules/lib/mcp.nix" { inherit lib; };
  hermesMobilePlugins = pkgs.fetchFromGitHub {
    owner = "NousResearch";
    repo = "hermes-official-plugins";
    # Matches the connector revision in the pinned Hermes plugin catalog.
    rev = "104633dfa7e0f3a8e9fe20462ddc7dd3f16c0060";
    hash = "sha256-WxZpnCg/JB0vYRdTt9ApMKxvHQ6d4g6FyDLwe2CIXk8=";
  };
  hermesMobile = pkgs.runCommand "hermes-mobile-app-connector" { } ''
    cp -R ${hermesMobilePlugins}/hermes-mobile-app-connector "$out"
  '';
in
{
  imports = [ hermesModule ];

  home.packages = [ llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.hermes-desktop ];
  programs.hermes-agent.enable = true;

  services.hermes-agent = {
    enable = true;
    gateway.enable = true;
    # The module needs a Python executable that can import Hermes itself;
    # llm-agents.nix keeps its application and dependency paths separate.
    package = hermes // {
      hermesVenv = hermesModulePython;
    };
    extraPlugins = [ hermesMobile ];
    settings = {
      plugins.enabled = [ "hermes-mobile-app-connector" ];
      skills.external_dirs = [ "${user.homeDirectory}/.agents/skills" ];
      webapp = {
        enabled = true;
        host = "127.0.0.1";
        port = 9120;
      };
      mcp_servers =
        lib.mapAttrs (
          name: server:
          mcp.transformMcpServer {
            inherit server;
            extraTransforms = [ (mcp.wrapEnvFilesCommand { inherit pkgs name; }) ];
          }
        ) config.programs.mcp.servers
        // {
          freefall = {
            command = "${freefall}/Applications/Freefall.app/Contents/Resources/brain/python/bin/python3";
            args = [
              "-m"
              "freefall.cli"
              "mcp"
            ];
          };
        };
    };
  };
}
