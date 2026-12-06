# CONTEXT.md format

`CONTEXT.md` lives at the repository root. It is the ubiquitous language of the
project and nothing else: no implementation details, no plans, no decisions
(those go to the RFCs in `<rfcs>` and to issues). A new term is added in the
same change as the RFC that introduces it.

If the grilling splits the system into contexts whose words genuinely differ,
give each its own `## <Context>` section; one shared language is the default.

## Template

```md
# {Project name}

{One or two sentences: what the system is responsible for, and what it is not.}

## Language

### {Cluster, e.g. Verification}

**Verification**: The proof that a **Member** owns a **Minecraft account**, and
the record of it on one **Server**. _Avoid_: Link, registration

**Server**:
A Discord server that uses the bot.
_Avoid_: Guild (reserved for **Hypixel guild**)

## Services

- **{service}**: {what it owns, in domain terms}. Talks to: {service} by {REST /
  event}.
```

## Rules

- **Be opinionated.** When several words exist for one concept, pick one and
  list the rest under `_Avoid_`. Code, tests, tickets, commands, panel texts and
  API routes use the chosen word.
- **Tight definitions.** One or two sentences. Say what it *is*, not how it is
  implemented.
- **Bold other terms** inside a definition: `**Server**`.
- **Only domain terms.** "Rate limiter", "cache" or "DTO" don't belong here,
  however often the code uses them.
- **Group terms** under subheadings when clusters emerge.
