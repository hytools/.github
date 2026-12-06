---
name: ticket-review
description: >-
  Review the changes since a fixed point (or the uncommitted changes) on two
  separate axes, Standards (this repo's documented rules plus a code-smell
  baseline) and Spec (does the diff do what the ticket or spec asked?), in two
  parallel subagents. Use after each ticket, for the whole feature against the
  spec, or when asked to review a branch against its spec.
---

# ticket-review

- `<rfcs>` is the checkout of `Hytools/rfcs`.
- Adapted from mattpocock/skills (MIT),
  <https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review>
- Named `ticket-review` so it doesn't shadow Claude Code's own `/code-review`.

## Purpose

Catch two different failures separately: code that follows every rule but builds
the wrong thing, and code that builds the right thing but breaks the rules.
Architecture questions are `architecture-review`'s job, not this one's.

## Steps

1. **Pin what to review.** A fixed point (commit, branch, tag) → `git diff <fp>`
   (this includes uncommitted changes) and `git log <fp>..HEAD --oneline`. Check
   that it resolves (`git rev-parse <fp>`) and the diff is non-empty. Include
   untracked files the ticket created (`git status --porcelain`).

2. **Find the spec**, in this order: what was passed in (an issue number for
   per-issue review: its body via `gh issue view`, plus the user stories and
   Detailed design parts of the RFC it links; an RFC path for feature review:
   its Motivation's user stories and its Detailed design) → the epic of the
   branch's open PR → ask. No spec → skip the Spec axis and say so.

3. **Collect the standards sources:** `CLAUDE.md`, `CONTEXT.md` (naming must use
   its terms; `_Avoid_` words are violations), the accepted RFCs in
   `<rfcs>/rfcs/` that the spec relies on. Plus the smell baseline below.

4. **Spawn both subagents in parallel**, each with a fresh context. If the
   caller asks for one axis only, spawn only that one and say so in the output.
   The caller may add to an axis's brief, e.g. the format of the Spec report.
   - **Standards**: the diff command, commit list, the list of standards files,
     and the smell baseline pasted in full. Brief: "Report per file/hunk (a)
     every violation of a documented standard, citing file and rule, and (b) any
     baseline smell, named, with the hunk quoted. Documented breaches can be
     hard; smells are always judgement calls, and a documented repo rule
     overrides the baseline. Skip what the formatter and linter in `CLAUDE.md`'s
     checks enforce. Under 400 words."
   - **Spec**: the diff command, commit list, the issue number and the RFC path.
     Brief: "Report (a) requirements or acceptance criteria missing or partial,
     (b) behaviour not asked for (scope creep), (c) requirements that look
     implemented but wrongly, (d) acceptance criteria with no test of their own.
     Quote the spec line for each. Under 400 words."

5. **Aggregate** under `## Standards` and `## Spec`, lightly cleaned, not merged
   or re-ranked. End with one line: findings per axis and the worst one
   *within each axis*.

6. **Findings to fix** → offer `hytools:to-tickets` (its Fix issues section) to
   turn them into issues under the epic. Inside `implement`, the subagent fixes
   them itself instead.

## Spec review of a whole feature

After `implement` has built an epic: fixed point = the base commit it reported,
spec = the RFC (or the epic, for a change with no RFC), **Spec axis only** (the
per-issue reviews already checked every line against the standards). Add to the
Spec brief: "Report in this format, one row per user story, Result ✅ delivered,
◐ partial or ❌ missing. Only ◐ and ❌ rows get a short reason quoting the RFC
line. Below the table, list behaviour no story asked for, if any." with the
template below. Every ◐ and ❌, and any scope creep the user wants removed, is a
finding for step 6.

```md
Spec review: X of Y stories delivered.

| Story | Issues   | Tests | Result | Reason                     |
| ----- | -------- | ----- | ------ | -------------------------- |
| #1    | #12, #13 | 4     | ✅     |                            |
| #2    | #14      | 1     | ◐      | "...", quoted from the RFC |
| #3    |          | 0     | ❌     | "...", quoted from the RFC |

Not asked for: ...
```

## Smell baseline

Always a judgement call ("possible Feature Envy"), never a hard violation; a
documented repo rule wins.

- **Mysterious name**: doesn't say what it does or holds, or isn't the
  `CONTEXT.md` term → rename.
- **Duplicated code**: the same logic shape in several hunks → extract it.
- **Feature envy**: a function (often a route handler) works mostly on another
  type's data → move it onto that type.
- **Data clumps**: the same fields keep travelling together → make them a
  struct.
- **Primitive obsession**: a `String`/`u64` standing for a domain concept (a
  Discord snowflake, a Minecraft UUID) → give it its own type.
- **Repeated matches**: the same `match` on the same enum in several places →
  one method on the enum.
- **Shotgun surgery**: one logical change scattered over many files → gather
  what changes together.
- **Divergent change**: one module edited for unrelated reasons → split it.
- **Speculative generality**: traits, generics or parameters the spec doesn't
  need → delete.
- **Middle man**: a module that only delegates → call the target directly.
- **Swallowed errors**: `unwrap`/`expect` on fallible I/O outside tests, or
  `let _ =` on a `Result` → handle or propagate.

## Output

```md
## Standards

<findings>

## Spec

<findings>

Summary: Standards N findings (worst: ...), Spec M findings (worst: ...)
```
