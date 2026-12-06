---
name: system-grill
description: >-
  System-level planning before any feature work. Grills the user on what the
  whole HyTools system is (the API and the tools around it), its boundaries and
  how the tools talk, and leaves CONTEXT.md and one set of grill notes per
  founding RFC in Hytools/rfcs, for to-rfc to write up later. Use once at the
  start, or when the architecture itself is in question.
disable-model-invocation: true
---

# system-grill

- Uses `hytools:grill-with-docs` for the rules of grilling and its grill notes;
  this skill only sets the agenda and the outputs. Writing the RFCs is a
  separate step: `hytools:to-rfc`, per note, when the user runs it.
- `<rfcs>` is the checkout of `Hytools/rfcs`.

## Purpose

A feature's grill assumes the system's shape is already decided. This skill
decides that shape first, so features have RFCs to stand on. It runs in
`<rfcs>`; the system's `CONTEXT.md` lives there until code repositories exist.

## The vision, as the owner stated it

Input, not decisions: the grill turns it into RFCs.

- HyTools is a set of free tools to interact with Hypixel data and HyTools' own
  database, with many utilities, built around one large **API**.
- Planned tools: a **Discord bot**, a **Minecraft mod**, a **dashboard** to
  configure things, a **presentation website** for the project (not tied to the
  rest), and later a **data site**, in the spirit of SkyCrypt but not limited to
  SkyBlock. The data site is the furthest out; the others matter first.
- Several clients, some not written in Rust (the mod), need the same data and
  rules: that's why the API is central.

## Prior art

Read in a subagent if it's large; facts, not decisions:

- **`Oblivion-FR/OBot`**: a verification bot built for the Oblivion community
  because the one they used didn't satisfy them. `main` (v0.3.0) is a Rust
  monolith in production: a Discord bot and a web panel, verification through
  the Discord account linked on the Hypixel profile, role rules and rule groups,
  nickname formats, a periodic refresh, a log channel, FR/EN translations,
  privacy tools. Branch `refactor/micro-services` holds a frozen Rust REST API
  (Hypixel, Mojang and Discord proxies with rate limit and cache, API keys,
  settings, rules, nicknames, verifications). It is a reference for the new API,
  not its start: the new API is built from scratch from the RFCs.
- **`Hytools/specifications`** (archived): the 2025 *cahier des charges*, in
  French. Same four parts (bot, website with dashboard and public stats, mod
  with in-game stats and a chat bridge, private API), Discord OAuth2, the
  Hypixel key kept server-side.
- **The other archived `Hytools/*` repositories**: earlier attempts (a Python
  API, a JS admin panel, a Vue website, a Java SkyBlock co-op mod). Only what
  they teach, not their code.

## Steps

1. **Load what exists**, as `hytools:grill-with-docs` step 1, including RFC 001
   (the process). Present the prior art as a short table (capability, where it
   exists today, state) before the first round: it is the scope everyone argues
   from.

2. **Check the facts the vision rests on** before asking anything (they're your
   job): the Hypixel API's key and usage policy (one key per application?
   per-key limits? can a key be shipped in a mod?), what Mojang, Microsoft and
   Discord offer for identifying a Minecraft player and a Discord user, and how
   the data site's history would grow the database. Bring them as context to the
   rounds that need them.

3. **Grill with the `hytools:grill-with-docs` rules** (rounds, popups, frontier,
   language as you go), over this agenda. Earlier branches are prerequisites of
   later ones:
   1. **Scope**: who uses each tool (any server and player, invited
      communities), which of OBot's features HyTools must cover, what is out,
      what ships first.
   2. **Constraints**: hosting, cost, availability, data protection (GDPR: the
      users are mostly in the EU), how much operational work the maintainers
      accept.
   3. **System shape**: what the API is (one service or several behind one
      front), which tools are separate programs, which repositories they live
      in, which languages.
   4. **Boundaries and data ownership**: which part owns which data and which
      external API (Hypixel, Mojang, Discord gateway and REST); who writes to
      Discord; whether the API is public to third parties.
   5. **Communication**: synchronous calls, events, shared database; how one
      tool learns what another did (a verification from the dashboard needs a
      log message from the bot).
   6. **Identity and access**: how dashboard users, bot commands and mod players
      are identified, how tools authenticate to the API, who may see or erase
      what.
   7. **Cross-cutting**: upstream outages, rate limits and caching across all
      clients, translations, observability, deployment, migrations, the contract
      between the API and its clients (OpenAPI, versioning).
   8. **OBot**: does Oblivion move to the HyTools bot once it covers OBot's
      features, and how are its verified members carried over?

4. **Save grill notes per future RFC**, as `hytools:grill-with-docs` step 8
   does, one file per decision as RFC 001's Format asks, each once the branches
   it depends on are settled, so a long grill can stop and resume across
   sessions. Expect at least: `system-architecture` (shape, tools,
   repositories, to become `002`), then `data-ownership`, `communication` and
   `identity`. The build order of the first features goes in
   `system-architecture`'s notes, starting with a tracer bullet: the thinnest
   end-to-end path through the API and one client (usually: a member verifies
   through the bot and gets a role).

5. **Finish** as `hytools:grill-with-docs` step 7 over the whole system, then
   list the grill notes written, in the order `to-rfc` should take them.
   Nothing is committed without the user's approval.

## Output

- `<rfcs>/CONTEXT.md` with the system's language
- `<rfcs>/grills/*.md`, one per founding RFC, committed on approval, ready for
  `/hytools:to-rfc`
- Once those RFCs are accepted: the first code repository can be created, with
  a `CLAUDE.md` whose "The system" section points to them
