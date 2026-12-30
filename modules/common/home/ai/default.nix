{
  lib,
  llm-agents,
  pkgs,
  skillRepos,
  ...
}:
let
  agentSkills = import ../../../../lib/agent-skills.nix { inherit lib; };
  aiPackages = llm-agents.packages.${pkgs.stdenv.hostPlatform.system};
in
{
  imports = [
    ./last30days.nix
    ./rea.nix
  ];

  home.packages = [
    aiPackages.hindsight
  ]
  ++ lib.optionals (!pkgs.stdenv.hostPlatform.isDarwin) [ aiPackages.hermes-agent ];

  home.file = lib.mapAttrs (
    name: file:
    file
    // {
      onChange = "echo ${lib.escapeShellArg "Installed or updated agent skill: ${baseNameOf name}"}";
    }
  ) (agentSkills.buildHomeFiles skillRepos);

  programs.codex = {
    enable = true;
    package = aiPackages.codex;
    context = ./context.md;
    mutableSettings = true;
    enableMcpIntegration = true;
    settings = {
      model = "gpt-6.1-terra";
      model_reasoning_effort = "high";
      personality = "pragmatic";
      features.js_repl = true;
    };
  };

  programs.mcp = {
    enable = true;
    servers = {
      playwright.command = "${pkgs.playwright-mcp}/bin/playwright-mcp";
    };
  };
}
