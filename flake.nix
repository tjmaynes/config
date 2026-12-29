{
  description = "TJ Maynes' Nix system configurations";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
    nixpkgs-unstable.url = "github:NixOS/nixpkgs/nixos-unstable";
    llm-agents.url = "github:numtide/llm-agents.nix";

    home-manager = {
      url = "github:nix-community/home-manager/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    nix-darwin = {
      url = "github:nix-darwin/nix-darwin/nix-darwin-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    superpowers = {
      url = "github:obra/superpowers/main";
      flake = false;
    };

    tjmaynes-skills = {
      url = "github:tjmaynes/skills/main";
      flake = false;
    };

    mattpocock-skills = {
      url = "github:mattpocock/skills/main";
      flake = false;
    };

    addyosmani-agent-skills = {
      url = "github:addyosmani/agent-skills/main";
      flake = false;
    };

    last30days-skill = {
      url = "github:mvanhorn/last30days-skill/main";
      flake = false;
    };

    archify = {
      url = "github:tt-a1i/archify/main";
      flake = false;
    };

    humanizer = {
      url = "github:blader/humanizer/main";
      flake = false;
    };
  };

  outputs =
    {
      nixpkgs,
      nixpkgs-unstable,
      home-manager,
      nix-darwin,
      llm-agents,
      superpowers,
      tjmaynes-skills,
      mattpocock-skills,
      addyosmani-agent-skills,
      last30days-skill,
      archify,
      humanizer,
      ...
    }:
    let
      supportedSystems = [
        "aarch64-darwin"
        "x86_64-linux"
      ];
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
      unstableFor =
        system:
        import nixpkgs-unstable {
          inherit system;
          config = {
            allowUnfree = true;
            allowBroken = false;
          };
        };
      identity = {
        username = "tjmaynes";
        fullName = "TJ Maynes";
        email = "tj@tjmaynes.com";
        githubUsername = "tjmaynes";
        timezone = "America/Chicago";
      };
      skillRepos = [
        {
          name = "humanizer";
          source = humanizer;
          rootSkill = true;
        }
        {
          name = "superpowers";
          source = superpowers;
          subdir = "skills";
        }
        {
          name = "tjmaynes-skills";
          source = tjmaynes-skills;
          subdir = "skills";
        }
        {
          name = "mattpocock-skills";
          source = mattpocock-skills;
          subdir = "skills/productivity";
          include = [
            "grill-me"
            "grilling"
          ];
        }
        {
          name = "addyosmani-agent-skills";
          source = addyosmani-agent-skills;
          subdir = "skills";
          include = [ "interview-me" ];
        }
        {
          name = "last30days-skill";
          source = last30days-skill;
          subdir = "skills";
          include = [ "last30days" ];
        }
        {
          name = "archify";
          source = archify;
          subdir = ".";
          include = [ "archify" ];
        }
      ];
      gaiaUser = identity // {
        homeDirectory = "/Users/${identity.username}";
      };
    in
    {
      darwinConfigurations.gaia = nix-darwin.lib.darwinSystem {
        system = "aarch64-darwin";
        specialArgs = {
          inherit
            home-manager
            identity
            skillRepos
            llm-agents
            ;
          user = gaiaUser;
          pkgsUnstable = unstableFor "aarch64-darwin";
        };
        modules = [
          home-manager.darwinModules.home-manager
          ./hosts/gaia/default.nix
        ];
      };

      formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.nixfmt);

      devShells = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              actionlint
              deadnix
              nixfmt
              python314
              ripgrep
              ruff
              statix
            ];
          };
        }
      );
    };
}
