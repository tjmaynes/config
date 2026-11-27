# last30DaysDeps Design

**Status:** Approved (conversation 2026-11-24)

## Goal

Declare and install the last30days / Printing Press helper tools under a single
`last30DaysDeps` grouping owned by the AI Home Manager module, following the
same pin-and-install style as `rea-agents`.

## Shape

```nix
last30DaysDeps = {
  npmPackages = [ "@mvanhorn/printing-press-library" ];
  clis = [
    "digg-pp-cli"
    "arxiv-pp-cli"
    "techmeme-pp-cli"
    "yahoo-finance-pp-cli"
  ];
};
```

- `npmPackages`: the installer package on npm (one entry today).
- `clis`: the Go CLI binary names last30days expects on PATH.

## Install approach

1. **Installer** - `pkgs.buildNpmPackage` for
   `@mvanhorn/printing-press-library@0.1.27`, same pattern as `rea-agents`
   (fetchurl tarball, `npmDepsHash`, `dontNpmBuild`, pin `nodejs_24`).
2. **CLIs** - For each name in `clis`, `fetchurl` the platform-matched
   prebuilt from the Printing Press GitHub release tag
   `{name-without-pp-cli}-current` (for example `digg-current` →
   `digg-pp-cli-darwin-arm64`), wrap into `$out/bin/<cli>`. Support
   `aarch64-darwin` and `x86_64-linux` (Gaia + CI/dev tooling). Pin content
   with Nix hashes so mutable `-current` tags cannot drift silently.
3. **Home Manager** - Add the installer and all CLI packages to
   `home.packages` from `modules/common/home/ai.nix`.

## Non-goals

- Homebrew formulae for these tools.
- Packaging MCP `.mcpb` companions.
- Running the npm installer’s impure `go install` path at activation time.
- Managing `yt-dlp` (separate concern; already on Homebrew from ad-hoc setup).

## Tradeoffs

- `-current` release tags are mutable upstream; Nix hashes freeze the bytes we
  ship. Updating requires refreshing hashes (and ideally verifying against
  `checksums.txt`).
- Prebuilts may lag the live catalog’s `source_commit` that `npx … install`
  would build. Prefer release pins for purity and build cost over
  `buildGoModule` of the large monorepo (~500MB).
