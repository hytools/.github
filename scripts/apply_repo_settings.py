"""Give a HyTools repository the organization's merge settings and ruleset.

Organization-wide rulesets need the paid GitHub Team plan, so the same ruleset
is set on each repository instead. A free organization can only do that on a
public repository.

Usage: apply-repo-settings <repository> [<repository> ...]

Each repository, under the Hytools organization, gets:

- rebase merging only, and its branch deleted once merged;
- on its default branch, the ruleset "main": no deletion or force-push, a
  linear history, changes through a pull request, and the shared CI check
  passed. Organization admins can bypass it.

Running it again updates the ruleset in place.
"""

import json
import subprocess
import sys

ORG = "Hytools"
RULESET = "main"

# The GitHub Actions app, so that only a workflow can report the check
GITHUB_ACTIONS = 15368

# `<job of checks.yml> / <name of the job in nix-flake-check.yml>`
CHECK = "nix-flake-check / Nix flake check"

# The built-in "Organization admin" role of a ruleset's bypass list
ORGANIZATION_ADMIN = 1

MERGE_SETTINGS = {
    "allow_merge_commit": False,
    "allow_squash_merge": False,
    "allow_rebase_merge": True,
    "delete_branch_on_merge": True,
}

RULES = {
    "name": RULESET,
    "target": "branch",
    "enforcement": "active",
    "conditions": {
        "ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []},
    },
    "bypass_actors": [
        {
            "actor_id": ORGANIZATION_ADMIN,
            "actor_type": "OrganizationAdmin",
            "bypass_mode": "always",
        },
    ],
    "rules": [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {"type": "required_linear_history"},
        {
            "type": "pull_request",
            "parameters": {
                # One maintainer can't approve their own pull request
                "required_approving_review_count": 0,
                "dismiss_stale_reviews_on_push": True,
                "require_code_owner_review": False,
                "require_last_push_approval": False,
                "required_review_thread_resolution": True,
                "allowed_merge_methods": ["rebase"],
            },
        },
        {
            "type": "required_status_checks",
            "parameters": {
                "strict_required_status_checks_policy": False,
                "required_status_checks": [
                    {"context": CHECK, "integration_id": GITHUB_ACTIONS},
                ],
            },
        },
    ],
}


def gh_api(method: str, path: str, body: dict | None = None) -> object:
    command = ["gh", "api", "--method", method, path]
    if body is not None:
        command += ["--input", "-"]
    result = subprocess.run(
        command,
        input=json.dumps(body) if body is not None else None,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout) if result.stdout else None


def existing_ruleset(repository: str) -> int | None:
    """The id of the repository's ruleset named RULESET, if it has one."""
    rulesets = gh_api("GET", f"repos/{ORG}/{repository}/rulesets")
    for ruleset in rulesets:
        if ruleset["name"] == RULESET:
            return ruleset["id"]
    return None


def apply(repository: str) -> None:
    gh_api("PATCH", f"repos/{ORG}/{repository}", MERGE_SETTINGS)

    ruleset = existing_ruleset(repository)
    if ruleset is None:
        gh_api("POST", f"repos/{ORG}/{repository}/rulesets", RULES)
        print(f"{repository}: ruleset {RULESET} created")
    else:
        path = f"repos/{ORG}/{repository}/rulesets/{ruleset}"
        gh_api("PUT", path, RULES)
        print(f"{repository}: ruleset {RULESET} updated")


def main() -> int:
    repositories = sys.argv[1:]
    if not repositories:
        print(__doc__, file=sys.stderr)
        return 2

    failed = False
    for repository in repositories:
        try:
            apply(repository)
        except subprocess.CalledProcessError as error:
            print(f"{repository}: {error.stderr.strip()}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
