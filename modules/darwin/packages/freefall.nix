{
  stdenvNoCC,
  fetchurl,
  _7zz,
  lib,
}:
stdenvNoCC.mkDerivation rec {
  pname = "freefall-app";
  version = "0.4.0";

  src = fetchurl {
    url = "https://github.com/walidboulanouar/freefall/releases/download/v${version}/Freefall-macOS.dmg";
    hash = "sha256-bgZ0kJ8saY6SvI01Y6zjUcmx4fh12pffoX3ubA7AVYY=";
  };

  nativeBuildInputs = [ _7zz ];
  dontUnpack = true;
  dontFixup = true;

  installPhase = ''
    runHook preInstall
    7zz x -y "$src" > /dev/null
    mkdir -p "$out/Applications"
    cp -R Freefall.app "$out/Applications/"
    runHook postInstall
  '';

  meta = {
    description = "Voice and screen agent for macOS";
    homepage = "https://github.com/walidboulanouar/freefall";
    license = lib.licenses.mit;
    platforms = [ "aarch64-darwin" ];
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
  };
}
