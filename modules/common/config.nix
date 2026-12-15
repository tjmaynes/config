# System settings shared by nix-darwin and NixOS.
{ lib, pkgs, ... }:
{
  nix.gc = {
    automatic = true;
    options = "-d";
  }
  // lib.optionalAttrs pkgs.stdenv.hostPlatform.isLinux {
    # Match nix-darwin's weekly default.
    dates = "Sun 03:15";
  };

  nix.settings.experimental-features = [
    "nix-command"
    "flakes"
  ];

  nixpkgs.config.allowUnfree = true;
  nixpkgs.config.allowBroken = false;
}
