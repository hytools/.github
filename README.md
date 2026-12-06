# .github

Default community files and shared tooling for the
[HyTools](https://github.com/Hytools) organization.

- [`profile/README.md`](profile/README.md): the organization's profile page.
- [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md) and
  [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md): how to contribute, report a
  vulnerability, and behave, in every HyTools repository. GitHub shows them in
  any repository that doesn't have its own.
- [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE) and
  [`.github/pull_request_template.md`](.github/pull_request_template.md): the
  issue forms (Bug, Feature and Task, the organization's issue types) and the
  pull request template. A repository with its own `.github/ISSUE_TEMPLATE/`
  gets none of these forms, so it copies the ones it keeps.
- [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json): a Claude
  Code marketplace. Its plugin, [`hytools`](plugins/hytools/README.md), bundles
  the skills behind the workflow every HyTools repository follows: from a
  grilling session to an RFC in [Hytools/rfcs](https://github.com/Hytools/rfcs),
  then GitHub issues, built test-first and reviewed.
- [`flake.nix`](flake.nix): the tooling every HyTools repository uses, at one
  version for the whole organization (see below).
- [`.github/workflows/nix-flake-check.yml`](.github/workflows/nix-flake-check.yml):
  the CI every HyTools repository calls (see below).

These files apply to all repositories in the organization unless a repository
provides its own.

## Shared tooling

The flake pins nixpkgs once for the organization and provides, from it:

- `packages`: `rumdl`, `reuse`, `convco`, `nixfmt-tree` and `claude-code`
  (unfree, allowed here so that no repository has to allow it), to run one
  directly (`nix run github:Hytools/.github#claude-code`) or to use in another
  flake (`hytools.packages.${system}.nixfmt-tree` as its `formatter`).
- `lib.systems`: the systems every repository supports, `x86_64-linux`,
  `aarch64-linux` and `aarch64-darwin` (nixpkgs dropped Intel Macs in 26.11).
- `lib.mkChecks { system; src; hooks ? {}; }`: the pre-commit check with the
  standard hooks (rumdl, reuse, convco, nixfmt, actionlint). `hooks` adds hooks
  or changes
  and disables standard ones, as in `reuse.enable = false`. A hook's tool comes
  from its `package`, which a custom hook sets too.
- `lib.mkDevShell { system; checks; ... }`: a development shell with the tools
  of `checks`' hooks and its git hooks. `packages` and `shellHook` are added to
  the standard ones; any other `mkShell` argument is used as given. A
  repository that builds its shell another way can put this one in its
  `inputsFrom`.

A repository takes it as an input **without** `inputs.nixpkgs.follows`, so it
gets the tools from this flake's lock, not from its own nixpkgs:

```nix
{
  inputs.hytools.url = "github:Hytools/.github";

  outputs =
    { self, hytools }:
    let
      eachSystem = f: hytools.inputs.nixpkgs.lib.genAttrs hytools.lib.systems f;
    in
    {
      formatter = eachSystem (system: hytools.packages.${system}.nixfmt-tree);
      checks = eachSystem (system: {
        pre-commit = hytools.lib.mkChecks {
          inherit system;
          src = ./.;
        };
      });
      devShells = eachSystem (system: {
        default = hytools.lib.mkDevShell {
          inherit system;
          checks = self.checks.${system}.pre-commit;
        };
      });
    };
}
```

Upgrading the tools means bumping `nixpkgs` here, then
`nix flake update hytools` in each repository. Dependabot does both: every
repository has a `.github/dependabot.yml` for the `nix` ecosystem, which opens
one weekly PR moving all of its `flake.lock` inputs (only the locked revisions:
a branch in `flake.nix`, like `nixos-26.11`, is moved by hand). A repository can
still have its own nixpkgs for its own build. The hooks read each repository's
own configuration (`.rumdl.toml`, `REUSE.toml`): the versions are shared, the
rules stay each repository's.

## Shared CI

`.github/workflows/nix-flake-check.yml` is a reusable workflow. It runs
`nix flake check` on every system, which runs the pre-commit hooks over every
file. On a pull request, it also runs the hooks over the pull request's commits,
for the hooks that compare revisions (the plugin version), and checks that each
commit follows Conventional Commits. The Nix store is cached in the GitHub
Actions cache, keyed on the flake files, with older caches deleted as new ones
replace them.

A repository calls it from its own `.github/workflows/checks.yml`:

```yaml
name: Checks

on:
  push:
    branches: [main]
  pull_request:

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  nix-flake-check:
    uses: Hytools/.github/.github/workflows/nix-flake-check.yml@main
    permissions:
      contents: read
      actions: write
```

The check this workflow reports, `nix-flake-check / Nix flake check`, is the
one the ruleset below requires: keep the job names when changing either.

`actions: write` lets the cache action delete the caches it replaces. This
repository calls its own copy (`./.github/workflows/nix-flake-check.yml`), so
a change to the workflow runs in the pull request that makes it. Dependabot
keeps the actions it uses current, as it does the flake inputs.

## Organization settings

Set once on GitHub, for every repository:

- **Security:** the "GitHub recommended" configuration is the default for new
  public repositories: private vulnerability reporting (the channel
  [SECURITY.md](SECURITY.md) gives), secret scanning with push protection,
  Dependabot alerts and CodeQL.
- **Members:** an organization member can read every repository; write access
  is given per repository.
- **Actions:** a workflow's `GITHUB_TOKEN` is read-only unless the workflow asks
  for more. The actions allowed are GitHub's own, `cachix/install-nix-action`,
  `nix-community/cache-nix-action` and the organization's own: a new one is
  added to the list in the organization settings first.

Organization-wide rulesets need the paid GitHub Team plan, so each repository
gets the same ruleset from `apply-repo-settings`, once it's public:

```sh
nix run github:Hytools/.github#apply-repo-settings -- rfcs
```

It allows rebase merging only and deletes merged branches. On the default
branch, it refuses deletion and force-pushes, keeps the history linear, and
requires a pull request with the shared CI check passed. Organization admins
can bypass it. Running it again updates the ruleset in place.
