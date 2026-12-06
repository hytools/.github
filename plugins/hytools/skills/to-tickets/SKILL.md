---
name: to-tickets
description: >-
  Cut an accepted RFC (or grill notes whose call is "issues only") into
  tracer-bullet GitHub issues (vertical slices) under one epic issue, with
  acceptance criteria and blocking edges. Also turns ticket-review and
  architecture-review findings into fix issues. Use after the RFC is accepted,
  before implement, or after a review.
---

# to-tickets

- `<rfcs>` is the checkout of `Hytools/rfcs`.
- Adapted from mattpocock/skills (MIT),
  <https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets>

## Purpose

Split the work into issues that each deliver a working end-to-end slice, small
enough for one subagent's fresh context, with explicit dependencies, so progress
shows on GitHub and the RFC links to its implementation.

## Steps

1. **Read the source**, the path passed in, or else ask, listing the accepted
   RFCs with no epic in `related-issues` and the "issues only" grill notes:
   - an RFC: it must be `status: accepted` on `main` of `<rfcs>`. Any other
     status → stop and say why: a draft isn't decided yet, a deferred one isn't
     to be built now, a rejected one never will be, and a superseded one points
     to the RFC to cut instead;
   - grill notes whose call is "issues only" (`<rfcs>/grills/<topic>.md`);
   - review findings (from `ticket-review` or `architecture-review`): see
     **Fix issues** below.

   Plus `CONTEXT.md` and the accepted RFCs it relies on. The issues go to the
   repository the code lands in (the one the source names, or this one:
   `gh repo view --json nameWithOwner`).

2. **Look for prefactoring.** "Make the change easy, then make the easy change."
   If a prefactor helps, it becomes the first issue.

3. **Draft vertical slices.**
   - Each issue cuts a narrow but complete path through every part it needs:
     migration, domain, route, client call, bot command or dashboard page,
     tests. Not "all the domain types" as one issue and "all the routes" as
     another.
   - A finished issue is demoable or verifiable on its own (a test passes, a
     curl works, a command answers in a test server).
   - Sized for one fresh context window.

4. **Set blocking edges.** Each issue lists the issues that must be done before
   it starts. They're built one after another (see `implement`), but the edges
   still say what depends on what. Pre-assign anything two issues could both
   claim:
   - **Database migrations**: give each issue that adds one its number
     (`0006_...`, `0007_...`).
   - Shared contracts (OpenAPI types, payloads, `Cargo.toml` dependencies): one
     issue owns each change.

5. **Quiz the user.** Show a numbered list: title, blocked by, what it delivers,
   user stories covered. Ask: granularity right? Edges right? Merge or split
   any? Iterate until approved. Creating issues publishes them: create nothing
   before this approval.

6. **Create the issues** with `gh`, in dependency order. Each gets one of the
   organization's issue types (`gh issue create --type <type>`), no label. If
   the repository refuses the type, create the issue without it and say so.
   - The **epic** first, type `Feature`: title `<RFC title>` (or the feature's
     name), body = link to the RFC, the one-paragraph summary, and a task list
     of the issues, filled in once they exist.

   - Each **issue**, type `Task`, from the template below (the sections of the
     organization's Task issue form), then attach it to the epic as a
     sub-issue, with the issue's numeric `id`, not its number. If that call
     fails, the task list in the epic is enough: say so.

     ```sh
     gh api repos/<owner>/<repo>/issues/<epic>/sub_issues \
       -F sub_issue_id=<issue id>
     ```

   - Edit the epic's body with the final task list.

7. **Link back.** In `<rfcs>`, add the epic and issue links to the RFC's
   `related-issues` (a metadata edit RFC 001 allows), propose the commit
   `docs(rfc): link the issues of NNN`, and commit and push only with the user's
   approval. From grill notes instead: delete them, as the epic replaces them,
   and propose `docs(grill): move <topic> to <epic link>`.

## Fix issues

From the findings of a review (`ticket-review`'s spec review, or
`architecture-review`), for the epic they were found on:

- Group findings that change the same thing. One fix issue must still fit one
  subagent. A ❌ story (missing behaviour) is its own issue.
- Draft them with the template below, type `Task`, titled `Fix: <what>`, each
  listing the findings it fixes with their source, and each finding as at least
  one Given/When/Then acceptance criterion.
- Quiz the user as in step 5, then create them under the same epic.
- After `implement` builds them, the review that found them runs once more. At
  most two rounds; what is still open goes to the user: fix by hand, move to a
  new RFC's scope, or accept.
- A finding that shows the RFC itself is wrong is not a fix issue: stop, it
  takes a new RFC.

## Issue template

```md
**What to build:** the end-to-end behaviour this issue makes work, from the
user's perspective.

**RFC:** <link to the RFC>, user stories #3, #4; Detailed design:
<section names>

**Blocked by:** #NN, #NN | None (can start immediately)

**Seams:** which of the RFC's test seams this issue tests at

**Migration:** 0007 (only when pre-assigned)

## Acceptance criteria

- [ ] Given <state before>, when <one action>, then <observable result> (e.g.
      "Given a member whose Hypixel profile links another Discord account, when
      they verify, then they are told the link doesn't match and get no role")
- [ ] Given ..., when ..., then ...
- [ ] Tests at the agreed seams pass; the checks in `CLAUDE.md` are green
```

No file paths or code snippets in issues; they go stale. Exception: pre-assigned
migration numbers.

## Output

- One epic and its issues on GitHub, the issues attached to the epic
- The RFC's `related-issues` updated, or the grill notes deleted (committed on
  approval)
- The approved order, ready for `implement`
