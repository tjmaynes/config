{ lib, pkgs, ... }:
let
  clis = [
    "digg-pp-cli"
    "arxiv-pp-cli"
    "techmeme-pp-cli"
    "yahoo-finance-pp-cli"
  ];

  platformSuffix =
    {
      aarch64-darwin = "darwin-arm64";
      x86_64-darwin = "darwin-amd64";
      aarch64-linux = "linux-arm64";
      x86_64-linux = "linux-amd64";
    }
    .${pkgs.stdenv.hostPlatform.system}
      or (throw "last30DaysDeps: unsupported system ${pkgs.stdenv.hostPlatform.system}");

  # GitHub release asset digests; upstream can replace assets under current tags.
  cliHashes = {
    digg-pp-cli = {
      darwin-arm64 = "sha256-GOkjd4+2PT45YNazOEpLFEUJN1wVJqiu6xBbg5x1y8I=";
      linux-amd64 = "sha256-nfM2wyXS/bALH0Eh/mlPdA8tIeqvKeK6dioFDdm1wI8=";
    };
    arxiv-pp-cli = {
      darwin-arm64 = "sha256-Objh9toqbSNyP0hGpKBqUNeYzQTrXvq4hRdA09TXQRg=";
      linux-amd64 = "sha256-Wel8WMzIq5J5tMoFn+qwuzeNua4Ko23CdqXFDVzqWoQ=";
    };
    techmeme-pp-cli = {
      darwin-arm64 = "sha256-fwvv48KVXXHzQP7p4e8bh8kBqNJLXsWYN8Z1er31SHw=";
      linux-amd64 = "sha256-YWa5uR7L0yxwtwprzSQhlnlD8hPEjto0a2vBiCXqHGQ=";
    };
    yahoo-finance-pp-cli = {
      darwin-arm64 = "sha256-VeVmNFqSb3Rq9oKZwVU+6DpJFzYHLbQTjOMZhoYpKuE=";
      linux-amd64 = "sha256-ISz+jYWz5X2VVXSTim7sAbNFudx2aruSPR8IqG8ES0I=";
    };
  };

  mkCli =
    cli:
    let
      stem = lib.removeSuffix "-pp-cli" cli;
      hash =
        cliHashes.${cli}.${platformSuffix}
          or (throw "last30DaysDeps: missing hash for ${cli} on ${platformSuffix}");
    in
    pkgs.stdenvNoCC.mkDerivation {
      pname = cli;
      version = "current";
      src = pkgs.fetchurl {
        url = "https://github.com/mvanhorn/printing-press-library/releases/download/${stem}-current/${cli}-${platformSuffix}";
        inherit hash;
      };
      dontUnpack = true;
      installPhase = ''
        runHook preInstall
        mkdir -p "$out/bin"
        install -m755 "$src" "$out/bin/${cli}"
        runHook postInstall
      '';
      meta = {
        description = "Printing Press CLI ${cli}";
        mainProgram = cli;
      };
    };

  printingPressLibrary = pkgs.buildNpmPackage rec {
    pname = "printing-press-library";
    version = "0.1.27";
    src = pkgs.fetchurl {
      url = "https://registry.npmjs.org/@mvanhorn/printing-press-library/-/printing-press-library-${version}.tgz";
      hash = "sha512-dAbHtoCiZxZpkWZb4oN8PS/FdaYvpPXIVd4XEFjYKYnvBoLjitIzoz21R2C9hU81b0AAipz4w4Azm21+qiEJMw==";
    };
    # Upstream tarball has no lockfile; vendor one so npmDepsHash stays pinned.
    postPatch = ''
      cp ${./printing-press-library-package-lock.json} package-lock.json
    '';
    npmDepsHash = "sha256-Q8zJwsVqGHbhnOKAs1eng+ibdRpJHkYQBq6+p5vsHys=";
    dontNpmBuild = true;
    nodejs = pkgs.nodejs_24;
    meta = {
      description = "Installer and catalog CLI for Printing Press-generated CLIs";
      mainProgram = "printing-press-library";
    };
  };

  cliPackages = map mkCli clis;
in
{
  home.packages = [ printingPressLibrary ] ++ cliPackages;
}
