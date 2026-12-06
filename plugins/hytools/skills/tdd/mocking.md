# When to fake

Adapted from mattpocock/skills (MIT) for HyTools.

Fake only at **system boundaries**:

- **Hypixel, Mojang and Discord**: a fake HTTP server on a local port, with the
  base URLs pointed at it. Copy the shape of real responses from the API docs or
  a recorded answer, never invent fields. The repository's `CLAUDE.md` names its
  fake.
- **Time**: control the clock (in Rust, `tokio::time::pause` and `advance`) for
  rate limits, caches and schedules; pass "now" into domain functions instead of
  reading the clock inside them.
- **Randomness**, if any (API key generation).

Do **not** fake:

- Your own modules: rules, nickname rendering, verification, the database layer.
- The database. Use a real one, fresh per test (an in-memory SQLite, or a
  throwaway database), with the real migrations.

## Designing for testability

- **Pass dependencies in** (base URLs, the database, "now"), so a test can point
  them at fakes.
- **Keep rules in pure functions and types.** Logic with no I/O is testable with
  a plain unit test and needs no fakes at all, which is the cheapest test there
  is.
