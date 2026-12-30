{
  config,
  home-manager,
  lib,
  pkgs,
  user,
  ...
}:
let
  freefall = pkgs.callPackage ./packages/freefall.nix { };
  mcp = import "${home-manager}/modules/lib/mcp.nix" { inherit lib; };
in
{
  imports = [
    ../common/config.nix
  ];

  environment = {
    etc."hermes/config.yaml".text = builtins.toJSON {
      skills.external_dirs = [ "${user.homeDirectory}/.agents/skills" ];
      mcp_servers =
        lib.mapAttrs (
          name: server:
          mcp.transformMcpServer {
            inherit server;
            extraTransforms = [ (mcp.wrapEnvFilesCommand { inherit pkgs name; }) ];
          }
        ) config.home-manager.users.${user.username}.programs.mcp.servers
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
    shells = with pkgs; [ zsh ];
    systemPath = lib.mkOrder 1100 [
      "/opt/homebrew/bin"
      "/opt/homebrew/sbin"
    ];
    systemPackages = with pkgs; [
      ghostty-bin
      obsidian
      bitwarden-desktop
      freefall
    ];
    pathsToLink = [ "/Applications" ];
  };

  homebrew = {
    enable = true;
    brews = [ "atuin" ];
    taps = [ "pistachionet/awake" ];
    casks = [
      "pistachionet/awake/awake"
      "blender"
      "chatgpt"
      "display-pilot"
      "google-chrome"
      "signal"
      "steam"
      "vcv-rack"
      "tailscale-app"
      "imageoptim"
    ];
    onActivation = {
      autoUpdate = false;
      cleanup = "uninstall";
      upgrade = false;
    };
  };

  fonts.packages = with pkgs; [
    nerd-fonts.inconsolata
    libertine
    libre-baskerville
  ];

  system.keyboard = {
    enableKeyMapping = true;
    remapCapsLockToControl = true;
  };

  system.defaults = {
    screencapture.location = "${user.homeDirectory}/workspace/screencaptures";

    dock = {
      autohide = true;
      orientation = "bottom";
      showhidden = true;
      mineffect = "genie";
      launchanim = true;
      show-process-indicators = true;
      tilesize = 48;
      static-only = true;
      mru-spaces = false;
      show-recents = false;
    };

    finder = {
      AppleShowAllExtensions = true;
      FXEnableExtensionChangeWarning = false;
      CreateDesktop = false;
    };

    loginwindow = {
      GuestEnabled = false;
      DisableConsoleAccess = true;
    };

    SoftwareUpdate.AutomaticallyInstallMacOSUpdates = true;

    NSGlobalDomain = {
      AppleInterfaceStyle = "Dark";
      AppleInterfaceStyleSwitchesAutomatically = false;
      AppleKeyboardUIMode = 2;
      ApplePressAndHoldEnabled = false;
      NSAutomaticCapitalizationEnabled = false;
      NSAutomaticDashSubstitutionEnabled = false;
      NSAutomaticPeriodSubstitutionEnabled = false;
      NSAutomaticQuoteSubstitutionEnabled = false;
      NSAutomaticSpellingCorrectionEnabled = false;
      NSNavPanelExpandedStateForSaveMode = true;
      NSNavPanelExpandedStateForSaveMode2 = true;
      _HIHideMenuBar = false;
    };
  };

  networking.applicationFirewall = {
    enable = true;
    blockAllIncoming = false;
    enableStealthMode = true;
  };
}
