# hytools plugin

The HyTools workflow for Claude Code, as eight skills: RFCs in
[Hytools/rfcs](https://github.com/Hytools/rfcs) (its RFC 001 defines the
process), the accepted RFC as the spec, and GitHub issues as tickets. A plugin
is how Claude Code installs skills together: enabling `hytools` gives a
repository all eight, as `/hytools:<skill>`.

## Install

Every HyTools repository enables it in its committed `.claude/settings.json`,
so Claude Code offers to install it when the repository is trusted:

```json
{
  "extraKnownMarketplaces": {
    "hytools": {
      "source": { "source": "github", "repo": "Hytools/.github" }
    }
  },
  "enabledPlugins": { "hytools@hytools": true }
}
```

Or by hand:

```text
/plugin install hytools --marketplace Hytools/.github
```

## Versions

Claude Code installs the plugin once per `version` in
`.claude-plugin/plugin.json`: a change that keeps the same version never
reaches the repositories that installed it. So every commit that changes
anything under `plugins/hytools/` raises it, which a pre-commit hook enforces
(`scripts/check_plugin_version.py`):

- **patch** (`0.1.0` → `0.1.1`): wording and fixes that don't change what a
  skill does;
- **minor** (`0.1.0` → `0.2.0`): a new skill, or a skill that does more;
- **major** (`0.x` → `1.0.0`): a skill renamed or removed, or a change a
  repository must adapt to (its `CLAUDE.md`, the RFC or issue formats).

## The workflow

There is no orchestrator: run one skill at a time, each in its own session if
you like, and batch them: grill several topics first, then write several RFCs,
and so on. Each step leaves a file or an issue behind for the next one to pick
up:

```text
system-grill / grill-with-docs → <rfcs>/grills/<topic>.md (+ CONTEXT.md)
to-rfc                         → <rfcs>/rfcs/NNN-<feature>.md, draft, PR
  the user reviews the PR and merges it as accepted
to-tickets                     → epic + issues on GitHub
implement                      → commits on a feature branch, PR
ticket-review (spec review), architecture-review
                               → findings → to-tickets (fix issues)
```

`<rfcs>` in the skills is the checkout of `Hytools/rfcs`.

The skills:

- `system-grill`: once, in the RFC repository; scope, system shape,
  boundaries; grill notes for the founding RFCs.
- `grill-with-docs`: shared understanding, `CONTEXT.md`, and grill notes with
  the call: RFC or issues only.
- `to-rfc`: grill notes to a draft RFC from the template, PR; accepted when the
  user merges it.
- `to-tickets`: an accepted RFC, "issues only" grill notes or review findings
  to an epic and issues on GitHub, with acceptance criteria and dependencies.
- `implement`: one subagent per issue, in sequence; builds it with `tdd`, runs
  `ticket-review`, then the user approves the commit.
- `tdd`: red-green at the agreed seams, given/when/then, prove-it for bugs.
- `ticket-review`: Standards and Spec axes, per issue in `implement`, and a
  feature's spec review against its RFC.
- `architecture-review`: the whole diff against the accepted RFCs and the
  repository's `CLAUDE.md`.

`grill-with-docs`, `to-tickets`, `implement`, `tdd` and `ticket-review` are
adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT),
`tdd` also from
[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT);
each skill links its source.

## What a repository provides

The skills are generic; each repository's `CLAUDE.md` gives them the
specifics:

- **Checks**: the commands that must be green before a commit (format, lint,
  tests).
- **Tests**: how the RFC's seams are built there, and the prior art to copy
  (the fake for Hypixel, Mojang and Discord, the test database).
- **The system**: what this repository owns, pointing to the accepted RFCs.
- **Rules**: never commit, push, open a PR or create issues without the user's
  approval; never contradict an accepted RFC.

Every HyTools repository also has a `REUSE.toml`, checked by `reuse lint` in
its pre-commit hooks, and declares every file's copyright and license there,
never in file headers. Its first annotation, `**`, is HyTools' own work under
BSD-3-Clause; every other annotation is third-party material. Text copied from
elsewhere gets its annotation and its license text in `LICENSES/` in the same
change.

`CONTEXT.md` (the glossary) lives at the root of the RFC repository and of
each code repository that needs words of its own.
