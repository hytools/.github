{
  description = "HyTools organization files and shared tooling";

  # The tooling every HyTools repository uses, at one version for the whole
  # organization: a repository takes this flake as an input, without
  # `inputs.nixpkgs.follows`, so it gets the tools from this flake's lock.
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
    git-hooks = {
      url = "github:cachix/git-hooks.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      git-hooks,
    }:
    let
      inherit (nixpkgs) lib;

      # Every system the tools build on. x86_64-darwin (Intel Macs) is gone from
      # nixpkgs since 26.11.
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];

      # claude-code is unfree: allowed here alone, so that no repository using
      # this flake has to allow unfree packages itself
      pkgsFor =
        system:
        import nixpkgs {
          inherit system;
          config.allowUnfreePredicate = pkg: lib.getName pkg == "claude-code";
        };

      eachSystem = f: lib.genAttrs systems (system: f system (pkgsFor system));

      # The hooks every repository runs, with the tools pinned above. Each reads
      # its configuration from the repository it runs in (`.rumdl.toml`,
      # `REUSE.toml`), so the rules stay each repository's own.
      standardHooks = pkgs: {
        rumdl-fmt = {
          enable = true;
          name = "rumdl fmt";
          package = pkgs.rumdl;
          entry = "${lib.getExe pkgs.rumdl} fmt --check";
          types = [ "markdown" ];
        };
        rumdl-check = {
          enable = true;
          name = "rumdl check";
          package = pkgs.rumdl;
          entry = "${lib.getExe pkgs.rumdl} check";
          types = [ "markdown" ];
        };
        # Commit messages follow Conventional Commits
        convco = {
          enable = true;
          package = pkgs.convco;
        };
        # Copyright and licenses, all declared in REUSE.toml
        reuse = {
          enable = true;
          package = pkgs.reuse;
        };
        # The official Nix formatter, the one `nix fmt` runs through nixfmt-tree
        nixfmt = {
          enable = true;
          package = pkgs.nixfmt;
        };
        # The GitHub Actions workflows, with shellcheck on their `run` steps
        actionlint = {
          enable = true;
          package = pkgs.actionlint;
        };
      };
    in
    {
      packages = eachSystem (
        _: pkgs: {
          inherit (pkgs)
            claude-code
            convco
            nixfmt-tree
            reuse
            rumdl
            ;

          # The organization's merge settings and ruleset, set on a repository
          # (organization-wide rulesets need the paid Team plan)
          apply-repo-settings = pkgs.writers.writePython3Bin "apply-repo-settings" {
            makeWrapperArgs = [
              "--prefix"
              "PATH"
              ":"
              (lib.makeBinPath [ pkgs.gh ])
            ];
          } (builtins.readFile ./scripts/apply_repo_settings.py);
        }
      );

      lib = {
        # The systems every repository supports: use these, not a list of its own
        inherit systems;

        # The pre-commit check of a repository: the standard hooks, merged with
        # `hooks`, which can add hooks or change and disable standard ones
        # (`reuse.enable = false`).
        mkChecks =
          {
            system,
            src,
            hooks ? { },
          }:
          git-hooks.lib.${system}.run {
            inherit src;
            hooks = lib.recursiveUpdate (standardHooks (pkgsFor system)) hooks;
          };

        # A development shell with the tools of `checks`' hooks and its git hooks
        # installed. Any other `mkShell` argument passes through:
        # `packages` and `shellHook` are added to the standard ones, the rest
        # (`inputsFrom`, environment variables, ...) is used as given. A
        # repository that builds its shell another way can still take this one
        # in its `inputsFrom`.
        mkDevShell =
          {
            system,
            checks,
            packages ? [ ],
            shellHook ? "",
            ...
          }@args:
          let
            pkgs = pkgsFor system;
          in
          pkgs.mkShell (
            removeAttrs args [
              "system"
              "checks"
            ]
            // {
              packages = checks.enabledPackages ++ packages;
              shellHook = checks.shellHook + shellHook;
            }
          );
      };

      formatter = eachSystem (_: pkgs: pkgs.nixfmt-tree);

      checks = eachSystem (
        system: pkgs: {
          # Building it lints it with flake8; it's never run here
          inherit (self.packages.${system}) apply-repo-settings;

          pre-commit = self.lib.mkChecks {
            inherit system;
            src = ./.;
            hooks = {
              # The marketplace and the plugin with its skills, as Claude Code
              # loads them
              claude-plugin-validate = {
                enable = true;
                name = "claude plugin validate";
                package = pkgs.claude-code;
                entry = toString (
                  pkgs.writeShellScript "claude-plugin-validate" ''
                    set -e
                    ${lib.getExe pkgs.claude-code} plugin validate .
                    ${lib.getExe pkgs.claude-code} plugin validate plugins/hytools
                  ''
                );
                files = "^(\\.claude-plugin|plugins)/";
                pass_filenames = false;
              };
              # A changed plugin needs a new version, or the repositories that
              # installed it never get the change
              plugin-version =
                let
                  script = pkgs.writers.writePython3Bin "check-plugin-version" {
                    makeWrapperArgs = [
                      "--prefix"
                      "PATH"
                      ":"
                      (lib.makeBinPath [ pkgs.git ])
                    ];
                  } (builtins.readFile ./scripts/check_plugin_version.py);
                in
                {
                  enable = true;
                  name = "plugin version raised";
                  package = script;
                  entry = lib.getExe script;
                  files = "^plugins/";
                  pass_filenames = false;
                };
            };
          };
        }
      );

      devShells = eachSystem (
        system: pkgs: {
          default = self.lib.mkDevShell {
            inherit system;
            checks = self.checks.${system}.pre-commit;
            # To run and edit the scripts from their source: the Python the
            # packages are built with, and the gh apply-repo-settings calls
            packages = [
              pkgs.python3
              pkgs.gh
            ];
          };
        }
      );
    };
}
