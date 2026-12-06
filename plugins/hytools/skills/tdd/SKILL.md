---
name: tdd
description: >-
  Test-driven development for HyTools repositories. Red-green in vertical slices
  at the seams agreed in the RFC (whole service through its public interface,
  domain unit tests). Use when implementing a ticket, building a feature or
  fixing a bug test-first.
---

# tdd

- Adapted from mattpocock/skills (MIT),
  <https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd>
- Also from addyosmani/agent-skills (MIT): given/when/then blocks, prove-it for
  bugs and the final checklist.
  <https://github.com/addyosmani/agent-skills/tree/main/skills/test-driven-development>

## Purpose

Produce tests worth keeping: they describe behaviour in the domain's language,
survive refactoring, and sit at the seams agreed in the spec.

## Steps

1. **Read `CONTEXT.md`** so test names use the domain's words, and the issue's
   **Seams** line.
2. **Write the seams down** before the first test. Only test at seams agreed in
   the RFC's Testing part or the issue. Need a new one? Stop and ask.
3. **Loop, one slice at a time:**
   - **Red**: one failing test for the next behaviour, written as `// given`,
     `// when`, `// then` (see [tests.md](tests.md)). Run it, see it fail for
     the right reason. A new test that passes on its first run proves nothing:
     check that it tests the right thing.
   - **Green**: the least code that passes. No speculative features.
   - Run the single test, then the module's tests (commands in `CLAUDE.md`).
4. **Refactor later.** Refactoring isn't part of the loop; it happens after
   `ticket-review`.
5. **Finish** with the checks in `CLAUDE.md` and the checklist below.

## Fixing a bug: prove it first

Don't start with the fix.

1. Write a test that reproduces the bug at the highest seam that shows it, in
   given/when/then form.
2. Run it and see it fail, for the reason the bug report describes.
3. Fix the code with the least change that makes it pass.
4. Run the whole suite: nothing else broke.

## Seams

The RFC's Testing part names them; the repository's `CLAUDE.md` says how each is
built there and where the prior art is. The usual ones:

- **Whole service**, the main seam: the service driven through its public
  interface (HTTP for the API, commands for the bot), a real database with the
  real migrations, fakes only for Hypixel, Mojang and Discord.
- **Domain**: plain unit tests on pure functions and types, for rule matching,
  nickname rendering, ownership proof; many variations, fast.
- **Client**: an upstream client against a fake upstream with a controlled
  clock, for rate limits, caching, parsing upstream answers.

## What a good test is

Behaviour through public interfaces, never internals. See [tests.md](tests.md)
and [mocking.md](mocking.md).

## Anti-patterns

- **Implementation-coupled**: fakes your own modules, tests private helpers, or
  checks a side channel (querying a table instead of reading back through the
  API). Breaks on refactor while behaviour stays the same.
- **Tautological**: the expected value is computed the way the code computes it,
  so it can never fail. Use a known literal or a worked example from the spec.
- **Horizontal slicing**: all tests first, then all code. Work one test → one
  implementation → repeat.

## Checklist before you finish

- Every acceptance criterion of the issue has a test, and its name says which
  behaviour it checks.
- Every new test has `// given`, `// when`, `// then`, with one action under
  `when`.
- Every test was seen failing before the code that makes it pass.
- A bug fix comes with a test that failed before the fix.
- No `#[ignore]` tests, no tests deleted or weakened to get green.
- The checks in `CLAUDE.md` are green.

## Output

Passing tests at the agreed seams, named after behaviour in the domain's
language, and the minimal code that makes them pass.
