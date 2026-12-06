---
name: architecture-review
description: >-
  Review a feature's whole diff against the RFCs, the boundaries in CLAUDE.md
  and the domain language (layering, ownership of data and external APIs,
  contracts between parts, migrations). Use after implement has built an epic,
  or when asked to check the architecture of a branch. Findings go to
  to-tickets as fix issues.
---

# architecture-review

- `<rfcs>` is the checkout of `Hytools/rfcs`.
- The project-specific checks come from the RFCs and "The system" in
  `CLAUDE.md`; they grow as decisions are taken.

## Purpose

`ticket-review` checks lines and the spec. This checks the shape: does each part
own what the RFCs say it owns, do dependencies point the right way, are the
contracts between parts kept, and is the domain kept out of the plumbing.

It runs once per feature over the whole diff, because most architecture problems
only show across several tickets.

## Steps

1. **Pin the fixed point** (the feature's base commit). Diff:
   `git diff <fp>...HEAD`. Also list the crates, modules, migrations, contracts
   (OpenAPI, event payloads) and config files touched.

2. **Load the rules**: "The system" and the conventions in `CLAUDE.md`,
   `CONTEXT.md`, every `accepted` RFC in `<rfcs>/rfcs/` (not the `superseded`
   ones: their replacement is the rule), and the feature's own RFC. Turn each
   accepted RFC's Detailed design into checks of its own and add them to the
   list below.

3. **Run the checks** (in a subagent with a fresh context if the diff is large).
   For each finding: severity, file:line, rule broken (cite the RFC or
   `CLAUDE.md` line), and a concrete fix.

4. **Run the checks in `CLAUDE.md`**: green. A rule of this review that keeps
   being broken is a candidate for an automated check (a test, a clippy lint, a
   `deny` in a crate boundary): suggest it.

## Checks

## Boundaries and ownership

- Each part touches only the data and the external APIs the RFCs give it. No
  part reads another part's tables.
- Calls between parts go only through their published contract (REST routes,
  events), never through shared internals.

## Layering

- Domain logic (rules, nickname rendering, ownership proof) lives in modules
  with no HTTP, database or Discord types in their signatures.
- Route handlers and command handlers translate input ↔ domain calls and contain
  no business rules.

## Model

- Rules that must always hold are enforced in one place, not re-checked (or
  forgotten) in each handler.
- Domain concepts have their own types where mixing them up is possible (Discord
  IDs, Minecraft UUIDs, Hypixel guild IDs).
- The same logic built twice in different tickets or modules: a `warning`. Name
  the missing type or function and where it should live.

## Contracts and persistence

- A breaking change to a route or payload gets a new version, not an edit,
  unless the RFCs say otherwise.
- The OpenAPI docs match the routes.
- Schema changes only through new migrations; no applied migration edited.

## External APIs

- Every Hypixel, Mojang and Discord call goes through the shared client with its
  rate limit and cache.
- Upstream failures map to clear errors; nothing panics on an unexpected answer.

## Language

- Type, function, route, command and panel names use `CONTEXT.md` terms; no
  `_Avoid_` words.

## Severity

- **blocker**: breaks an accepted RFC, a contract between parts, or a rule that
  must always hold. Must be fixed, or, if the RFC turns out wrong, superseded by
  a new RFC (RFC 001: code never quietly diverges from the record).
- **warning**: a design weakness (logic in handlers, missing type, a boundary
  that looks wrong). The user decides.
- **note**: worth knowing, no action needed.

## Output

```md
## Architecture review: <feature>

| Area                    | Result            |
| ----------------------- | ----------------- |
| Boundaries & ownership  | pass / N findings |
| Layering                | ...               |
| Model                   | ...               |
| Contracts & persistence | ...               |
| External APIs           | ...               |
| Language                | ...               |
| RFC NNN: <title>        | ...               |

### Findings

1. **blocker**: `src/routes/rules.rs:42`: <what's wrong> (RFC 002, Detailed
   design, "Data ownership"). Fix: <the change>.

Summary: X blockers, Y warnings, Z notes. Ready to merge: yes / no.
```
