# last30DaysDeps Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Pin and install `@mvanhorn/printing-press-library` plus the four Printing Press CLIs last30days uses, under a shared `last30DaysDeps` grouping in the AI Home Manager module.

**Architecture:** Keep the dep catalog as a small importable Nix expression. Build the npm installer with `buildNpmPackage` (like `rea-agents`). Install each CLI from a hash-pinned GitHub release binary into `$out/bin`. Wire both into `home.packages` from `ai.nix`.

**Tech Stack:** Nix flakes, Home Manager, `buildNpmPackage`, `fetchurl`, Python `unittest` source contracts.

**Spec:** `docs/superpowers/specs/2026-11-24-last80days-deps-design.md`

## Global Constraints

- Catalog name is exactly `last30DaysDeps` with `npmPackages` and `clis` attrs.
- npm pin: `@mvanhorn/printing-press-library` version `0.1.27`.
- CLIs exactly: `digg-pp-cli`, `arxiv-pp-cli`, `techmeme-pp-cli`, `yahoo-finance-pp-cli`.
- Platforms: `aarch64-darwin` and `x86_64-linux` binary URLs/hashes.
- Prefer Nix store install; do not add Homebrew entries for these tools.
- Do not commit secrets; do not run `make bootstrap` / `make deploy` unless asked.

## Review Focus

- Wrong platform asset selected on Gaia (`aarch64-darwin`) or Linux CI.
- Mutable `-current` release content drift without a hash update (build must fail closed).
- CLI wrapper name must be bare `digg-pp-cli` (not the platform-suffixed asset name).
- Installer package must expose `printing-press-library` on PATH.
- Unit test must fail if `last30DaysDeps` loses a required CLI name.

---

### Task 1: Catalog + source contract

**Files:**
- Create: `lib/last80days-deps.nix`
- Modify: `tests/unit/test_shared_sources.py`
- Modify: `modules/common/home/ai.nix` (import only after Task 2 if needed; Task 1 may stop at lib + test)

**Interfaces:**
- Consumes: nothing
- Produces: `import ./last80days-deps.nix` → `{ npmPackages = [ "@mvanhorn/printing-press-library" ]; clis = [ "digg-pp-cli" "arxiv-pp-cli" "techmeme-pp-cli" "yahoo-finance-pp-cli" ]; }`

- [ ] **Step 1: Write the failing test**

Add `test_last80days_deps_catalog` to `tests/unit/test_shared_sources.py` that:
- reads `lib/last80days-deps.nix` (or `ai.nix` if the catalog lives only there — prefer `lib/`)
- asserts the file contains `npmPackages`, `@mvanhorn/printing-press-library`, and each of the four CLI strings
- asserts `modules/common/home/ai.nix` references `last30DaysDeps` (will fail until Task 2 wires it)

- [ ] **Step 2: Run test to verify it fails**

Run: `make test-unit` (or the focused unittest for `test_last80days_deps_catalog`)
Expected: FAIL (missing catalog and/or ai.nix reference)

- [ ] **Step 3: Add `lib/last80days-deps.nix` with the approved attrset**

- [ ] **Step 4: Run the catalog assertions that do not yet require install wiring; keep the ai.nix reference assertion red if still unwired**

- [ ] **Step 5: Commit** (only if the user asked for commits; otherwise leave staged work uncommitted)

---

### Task 2: Package installer + CLIs and wire `ai.nix`

**Files:**
- Modify: `modules/common/home/ai.nix`
- Optionally create: `lib/last80days-packages.nix` if packaging helpers would clutter `ai.nix`

**Interfaces:**
- Consumes: `last30DaysDeps` from Task 1
- Produces: derivations on `home.packages` for `printing-press-library` and each CLI in `last30DaysDeps.clis`

- [ ] **Step 1: Extend/adjust the unit test** so it also asserts `ai.nix` contains `buildNpmPackage` (or an import of a helper that does) for printing-press and installs packages derived from `last30DaysDeps.clis` (string presence of each CLI name next to packaging is enough at unit level)

- [ ] **Step 2: Run test — expect FAIL on missing wiring**

- [ ] **Step 3: Implement packaging**

  - `buildNpmPackage` for `@mvanhorn/printing-press-library@0.1.27` (compute `npmDepsHash` with a throw-hash build like REA).
  - For each CLI: map host platform to asset suffix (`darwin-arm64`, `linux-amd64`, …); `fetchurl` from
    `https://github.com/mvanhorn/printing-press-library/releases/download/<stem>-current/<cli>-<suffix>`
    where `stem` is the CLI name with `-pp-cli` removed (`digg-pp-cli` → `digg`).
  - Install each binary to `$out/bin/<cli>` with execute bit.
  - Add installer + CLI packages to `home.packages`.
  - Import and use `last30DaysDeps` so the catalog remains the name source.

- [ ] **Step 4: Run unit test — expect PASS**

- [ ] **Step 5: Prefetch hashes** for all four CLIs × both platforms (or only platforms you declare) and for the npm tarball/`npmDepsHash`

- [ ] **Step 6: Run `make format-check`, `make lint`, `make test-unit`, and `make eval`**

Expected: all green; Gaia evaluation includes the new packages.

- [ ] **Step 7: Update `README.md` briefly** near the REA / last30days notes: last30DaysDeps pins the Printing Press installer and the four CLIs via Nix.

- [ ] **Step 8: Commit** (only if the user asked)

---

### Task 3: Handoff verification

**Files:** none new

- [ ] **Step 1: Inspect scoped diff** for secrets and unrelated churn
- [ ] **Step 2: Re-run `make format-check lint test-unit eval`**
- [ ] **Step 3: Summarize for the user** what was pinned, how to refresh hashes when `-current` moves, and that activation is still an explicit `make deploy` / `make bootstrap` step
