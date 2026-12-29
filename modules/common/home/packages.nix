{ pkgs, ... }:
{
  home.packages = with pkgs; [
    aspell
    bat
    curl
    docling
    ffmpeg
    gh
    gnupg
    htop
    jq
    openssh
    pandoc
    podman
    shfmt
    tree
  ];
}
