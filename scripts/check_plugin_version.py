"""Refuse a change to a plugin that doesn't raise its version.

Claude Code installs a plugin from a GitHub marketplace once per version: a
change under plugins/<name>/ that keeps the same "version" in its
.claude-plugin/plugin.json never reaches the repositories that installed it.

For every plugin that changed, compares its plugin.json before and after:

- at commit time, the staged files against HEAD;
- on a range, as `prek run --from-ref A --to-ref B` gives it (CI on a pull
  request), B against A.

A plugin that didn't exist before, and the very first commit, pass.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

PLUGINS = Path("plugins")

# A revision for `git show <revision>:<path>`: the empty one is the index
INDEX = ""


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True)


def compared_revisions() -> tuple[str, str]:
    """The revisions before and after the change."""
    from_ref = os.environ.get("PRE_COMMIT_FROM_REF")
    to_ref = os.environ.get("PRE_COMMIT_TO_REF")
    if from_ref and to_ref:
        return from_ref, to_ref
    return "HEAD", INDEX


def changed(plugin: Path, before: str, after: str) -> bool:
    if after == INDEX:
        diff = git("diff", "--cached", "--quiet", before, "--", str(plugin))
    else:
        diff = git("diff", "--quiet", before, after, "--", str(plugin))
    return diff.returncode != 0


def version_at(revision: str, manifest: Path) -> str | None:
    """The plugin's version at `revision`, or None when the manifest doesn't
    exist there."""
    shown = git("show", f"{revision}:{manifest}")
    if shown.returncode != 0:
        return None
    return json.loads(shown.stdout).get("version", "")


def parse(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def check(plugin: Path, before: str, after: str) -> str | None:
    """Why the plugin's change can't go in, if it can't."""
    if not changed(plugin, before, after):
        return None

    manifest = plugin / ".claude-plugin" / "plugin.json"
    old = version_at(before, manifest)
    new = version_at(after, manifest)
    if old is None or new is None:
        return None

    if not new:
        return f'{manifest}: no "version"; every plugin needs one'
    if new == old:
        return (
            f"{plugin} changed, but its version is still {old}: "
            f'raise "version" in {manifest}'
        )
    try:
        if old and parse(new) < parse(old):
            return f"{manifest}: version {new} is lower than {old}"
    except ValueError:
        return f"{manifest}: versions are MAJOR.MINOR.PATCH, got {new}"
    return None


def main() -> int:
    before, after = compared_revisions()
    if git("rev-parse", "--verify", "--quiet", before).returncode != 0:
        return 0

    problems = []
    for plugin in sorted(PLUGINS.glob("*/")):
        problem = check(plugin, before, after)
        if problem is not None:
            problems.append(problem)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
