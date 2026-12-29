"""Prefetch the locked Hermes source from GitHub's direct archive endpoint."""

import json
import subprocess


def direct_archive_url(url):
    prefix = "https://github.com/NousResearch/hermes-agent/archive/"
    suffix = ".tar.gz"
    if not url.startswith(prefix) or not url.endswith(suffix):
        raise ValueError(f"Unexpected Hermes source URL: {url}")
    revision = url[len(prefix) : -len(suffix)]
    if not revision or ".." in revision.split("/"):
        raise ValueError(f"Unexpected Hermes source revision: {revision}")
    return f"https://codeload.github.com/NousResearch/hermes-agent/tar.gz/{revision}"


def main():
    nix = ["nix", "--extra-experimental-features", "nix-command flakes"]
    expression = """
      let
        flake = builtins.getFlake (toString ./.);
        src = flake.inputs.llm-agents.packages.${builtins.currentSystem}.hermes-agent.src;
      in { inherit (src) outputHash urls; }
    """
    source = json.loads(
        subprocess.check_output(
            [*nix, "eval", "--impure", "--json", "--expr", expression], text=True
        )
    )
    if len(source["urls"]) != 1:
        raise ValueError("Expected exactly one upstream Hermes source URL")
    subprocess.run(
        [
            *nix,
            "store",
            "prefetch-file",
            "--unpack",
            "--name",
            "source",
            "--expected-hash",
            source["outputHash"],
            direct_archive_url(source["urls"][0]),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
