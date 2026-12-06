# CLAUDE.md

Loaded into every Claude Code session in this repository.

## What this is

The HyTools organization's `.github` repository: the profile page in
`profile/`, the Claude Code marketplace in `.claude-plugin/` with its one
plugin, `hytools`, in `plugins/hytools/` (its README describes the skills), and
the organization's shared tooling in `flake.nix` (`README.md` describes its
`packages` and `lib`). Every other HyTools repository imports that flake, so a
change to `lib` or a nixpkgs bump changes them all: keep `lib`'s arguments
backward-compatible.

## Checks

Green before every commit: `nix develop -c rumdl fmt --check .`,
`nix develop -c rumdl check .` (fix with `rumdl fmt .`),
`nix develop -c reuse lint` and `claude plugin validate` on `.` and
`plugins/hytools`. The pre-commit hook runs them all, with nixpkgs' own
claude-code, and convco checks the commit message.

## Rules

- Never commit, push or open a PR without the user's approval; show a commit's
  message first. Conventional Commits.
- Licensing (HyTools rule): every file's copyright and license is declared in
  `REUSE.toml`, never in a header in the file. Its first annotation, `**`, is
  HyTools' own work under BSD-3-Clause; every other annotation is third-party
  material, so an entry there means a dependency and no entry means it's ours.
  Copying third-party text in: add its annotation and its license text in
  `LICENSES/` (`reuse download <SPDX-id>`) in the same change.
- The adapted skills (see `REUSE.toml`) stay MIT: keep their source link in the
  skill's header when editing them.
- A change under `plugins/hytools/` raises `version` in its
  `.claude-plugin/plugin.json` in the same commit, as the plugin README's
  Versions section says; a pre-commit hook refuses it otherwise.
- Scripts with logic (hooks, checks, CI helpers) are Python, in
  `scripts/<name>.py`, packaged with `pkgs.writers.writePython3Bin`; never bash.
