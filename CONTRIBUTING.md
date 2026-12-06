# Contributing to HyTools

Thanks for wanting to help. This guide applies to every HyTools repository; a
repository's own `CONTRIBUTING.md` adds what's specific to it.

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md). To
report a vulnerability, see [SECURITY.md](SECURITY.md) instead of opening an
issue.

## Before you start

- **A substantial change** (a new tool, data or API ownership, a change that
  breaks a client, authentication, stored personal data, a feature across tools)
  starts as an RFC in [Hytools/rfcs](https://github.com/Hytools/rfcs). Its
  [RFC 001](https://github.com/Hytools/rfcs/blob/main/rfcs/001-rfc-process.md)
  says exactly what counts, and how an RFC is written and accepted. No code for
  it is merged before the RFC is.
- **Anything else** (a bug, a small improvement) starts as an issue in the
  repository concerned, unless it's trivial enough to go straight to a pull
  request.
- Work cut from an accepted RFC is tracked as issues under one epic per RFC:
  pick an open one and say so in it before starting.

## Development environment

Every repository has a Nix flake. Enter its shell with `nix develop`, or let
direnv load it with `direnv allow`. It puts the tools in your `PATH` and
installs the git hooks. The tools come, at one version for the whole
organization, from [Hytools/.github](https://github.com/Hytools/.github).

The pre-commit hooks format and lint what you commit, check licensing with
`reuse lint`, and check each commit message. `nix flake check` runs them all on
every file, and CI runs it on every pull request.

## Commits

Pull requests are merged by **rebasing**: each of your commits lands on `main`
as it is. So every commit counts:

- One logical change per commit, which builds and passes the checks on its own.
- Messages follow [Conventional Commits](https://www.conventionalcommits.org):
  `<type>(<scope>): <description>`, such as `feat(api): verify members by their
  linked Discord account` or `fix(bot): keep roles when Hypixel is down`. The
  hook and CI check them with convco.
- The body, when there is one, explains why the change is made, not what the
  diff already shows. A breaking change gets a `BREAKING CHANGE:` footer saying
  what breaks.
- Clean up before review: fold fixes into the commit they fix
  (`git commit --fixup` then `git rebase -i --autosquash`) rather than adding
  "fix review" commits. Update your branch by rebasing on `main`, never by
  merging it in.

## Pull requests

- Link what the pull request does: `Closes #N` for each issue it completes, and
  the RFC it implements, if any.
- Keep it to one concern; a large change goes in several pull requests that each
  make sense on their own.
- CI must pass. A maintainer reviews it before it's merged.

## AI-assisted contributions

Contributions written with AI tools are welcome; the person who submits them
answers for them like for any other. The `hytools` Claude Code plugin in
[Hytools/.github](https://github.com/Hytools/.github) follows this guide and
the RFC process, and every repository enables it.

## Licensing

HyTools is licensed under BSD-3-Clause. By contributing, you agree that your
contribution is licensed the same way.

Every repository declares the copyright and license of each file in its
`REUSE.toml`, never in a header in the file. Its first entry is HyTools' own
work; any other entry is third-party material. If you copy or adapt text or
code from elsewhere, add its entry there and its license text in `LICENSES/`
(`reuse download <SPDX-id>`) in the same commit.
