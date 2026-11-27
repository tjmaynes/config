{ lib, pkgs }:
let
  last30DaysDeps = import ./last80days-deps.nix;

  platformSuffix =
    {
      aarch64-darwin = "darwin-arm64";
      x86_64-darwin = "darwin-amd64";
      aarch64-linux = "linux-arm64";
      x86_64-linux = "linux-amd64";
    }
    .${pkgs.stdenv.hostPlatform.system}
      or (throw "last30DaysDeps: unsupported system ${pkgs.stdenv.hostPlatform.system}");

  # Hashes from each CLI's GitHub release checksums.txt (sha256).
  cliHashes = {
    digg-pp-cli = {
      darwin-arm64 = "sha256-8gch0xJGDFRQu/WZV6ZDHIULzLfUYxGux/mgo3kBnys=";
      linux-amd64 = "sha256-hKzGfKEOGkHnLQGpqmv4uY5JtIEy2slSkwbJZXnDLRY=";
    };
    arxiv-pp-cli = {
      darwin-arm64 = "sha256-Objh9toqbSNyP0hGpKBqUNeYzQTrXvq4hRdA09TXQRg=";
      linux-amd64 = "sha256-Wel8WMzIq5J5tMoFn+qwuzeNua4Ko23CdqXFDVzqWoQ=";
    };
    techmeme-pp-cli = {
      darwin-arm64 = "sha256-gSuOXESR3MS6YheBK70Zu5CrZVE8sPX/FYhxOU5ulbA=";
      linux-amd64 = "sha256-xJv7oMQIJ3f3flxlC6g2plDdrXVzTZyEbXwRWy0feZ0=";
    };
    yahoo-finance-pp-cli = {
      darwin-arm64 = "sha256-IiWjFjGTBLJEd3uH9L15YNz6128+uZKUPj+feyN0DdY=";
      linux-amd64 = "sha256-RCYhF7cjhZiz4cqzZBJzFeXBUJ0Di7Tdgg2ojc+Mj3Y=";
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

  cliPackages = map mkCli last30DaysDeps.clis;
in
{
  inherit last30DaysDeps printingPressLibrary cliPackages;
  packages = [ printingPressLibrary ] ++ cliPackages;
}
