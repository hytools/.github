---
name: implement
description: >-
  Implement the GitHub issues of an epic, one after another. Gives each issue to
  a subagent that builds it test-first and runs ticket-review on its own work
  until it is clean; then shows the user the proposed commit and commits only on
  their approval; offers the PR at the end. Use after to-tickets, with an epic
  or one issue number.
---

# implement

- `<rfcs>` is the checkout of `Hytools/rfcs`.
- Adapted from mattpocock/skills (MIT),
  <https://github.com/mattpocock/skills/tree/main/skills/engineering/implement>

## Purpose

Build the issues in dependency order, each in a fresh subagent context, each
reviewed and fixed by its own subagent before the user sees it; this session
only orchestrates and commits.

## Steps

0. **Preflight.** Clean working tree, on a feature branch. On the integration
   branch, create `feat/<epic slug>` from it first (or a worktree in
   `worktrees/<slug>` if the user prefers). Note the base commit
   (`git merge-base HEAD <integration branch>`) and report it at the end: the
   spec review and the architecture review diff against it.

1. **Load the epic and its issues.** `gh issue view <epic> --json title,body`,
   its sub-issues (`gh api repos/<owner>/<repo>/issues/<epic>/sub_issues`, or
   the task list in its body), each issue's body and state, and the RFC the epic
   links (in `<rfcs>`). If a single issue was passed, do only that one (its
   blockers must be closed or done on this branch). State the issue titles
   before starting.

2. **Pick the next issue**: the lowest-numbered open issue not yet done on this
   branch whose blockers are all done. "Done on this branch" = a commit on the
   branch with `Refs #N` in its footer, since issues close only when the PR
   merges.

3. **Dispatch it** to one subagent with a fresh context, on the feature branch,
   with a clean working tree. Assign the issue to the user first
   (`gh issue edit <n> --add-assignee @me`) so it shows as in progress, and give
   the subagent the prompt below, filled in, including the start commit
   (`git rev-parse HEAD`). Only this session edits issues.

4. **When the subagent reports "ready"** (the issue is built, the checks are
   green, its ticket review is clean):
   - Run the checks in `CLAUDE.md` yourself. Red → send the failure to the same
     subagent (`SendMessage`, it keeps its context).
   - Stage everything and show the user the proposed commit: header
     `<type>(<scope>): <issue title>`, a body only if a non-obvious *why* needs
     explaining, and the footer `Refs #N`. Ask with AskUserQuestion: "Commit
     issue #N with this message?" → "Commit", "Change the message". Commit only
     on "Commit".
   - Tick the issue's acceptance criteria in its body
     (`gh issue edit <n> --body-file ...`).

   **The subagent reports open findings instead** (still not clean after two
   review rounds), or a domain question: bring them to the user. Don't commit.

   **Nesting turned off** (the subagent can't run the ticket review): run
   `ticket-review` yourself on the working tree before showing the commit, fixed
   point = the start commit. Send findings to the same subagent, at most two
   rounds.

5. **Repeat** from step 2 until every issue is done on the branch.

6. **Wrap up.** Run the checks in `CLAUDE.md` once more. Report the base commit
   and suggest the next steps the user may run: `hytools:ticket-review` as a
   spec review against the RFC, `hytools:architecture-review`. Offer to push the
   branch and open the PR (pushing needs the user's yes): its body links the RFC
   and the epic, with one `Closes #N` line per issue. Then offer to add the PR
   to the RFC's `related-issues` (commit on approval).

## Subagent prompt

```text
You are implementing one GitHub issue in a HyTools repository (see its
CLAUDE.md for the stack and checks).

Issue: #<n> (read it with: gh issue view <n>)
Start commit: <sha of HEAD when this issue started>
RFC (the spec; context only, build ONLY the issue):
<rfcs>/rfcs/NNN-<feature>.md

Before writing code, read:
1. CLAUDE.md: stack, checks, conventions, "The system".
2. CONTEXT.md: use exactly these terms in type, function, test, route and
   command names.
3. The RFC's Detailed design, and the user stories the issue names.
4. The hytools:tdd skill (with its tests.md and mocking.md): how you work.
5. The closest existing module as the template for style (errors, where
   tests live, API docs on routes).

Then:
- Build test-first at the issue's seams: one failing test, minimal code,
  repeat. Each acceptance criterion (Given/When/Then) becomes one test with
  // given, // when, // then blocks. Go through the checklist at the end of
  the tdd skill before you report.
- Run single tests often. Run all the checks in CLAUDE.md once at the end.
  They must be green.
- Do NOT commit, and don't edit the issue. Leave your changes in the
  working tree.
- Ticket review of your own work: call the Skill tool with
  hytools:ticket-review (both axes), fixed point = <start commit>,
  spec = issue #<n> plus the parts of the RFC it names. Fix every finding
  you agree with (say why for any you don't), run the checks, and review
  again. At most two review rounds.
- Don't edit migrations that already exist. Build nothing the issue doesn't
  ask for.
- If the issue and the RFC don't answer a domain question, stop and report
  it. Don't guess. If the RFC's design doesn't hold, stop and report it:
  that takes a new RFC, not a workaround.

Report (under 300 words), starting with one line: "ready" (last ticket
review clean, checks green) or "open findings" / "question". Then: what you
built, tests added (seam + behaviour), acceptance criteria met / not met,
review findings fixed or rejected (and why), decisions you had to take, and
a proposed commit header.
```

## Rules

- Questions a subagent reports go to the user; no guessing on domain rules.
- Fix issues (from the spec review or the architecture review, created by
  `to-tickets`) run exactly like any other issue.
- An issue that turns out too big is split (new issues under the same epic, with
  the user's approval) rather than letting one subagent run out of context.

## Output

- Every issue done on the branch, each committed with a message the user
  approved
- The checks green on the feature branch
- A short report per issue: tests added, decisions taken
