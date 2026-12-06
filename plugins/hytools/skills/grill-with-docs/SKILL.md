---
name: grill-with-docs
description: >-
  Interview the user relentlessly about a topic (or, with system-grill, the
  whole system) until there is a shared understanding, while building the
  ubiquitous language in CONTEXT.md. Saves the result as grill notes in
  Hytools/rfcs (grills/<topic>.md), with the call: RFC (to-rfc writes it later)
  or issues only. Use before to-rfc, from system-grill, or when the user wants
  to be grilled on a plan.
---

# grill-with-docs

- `<rfcs>` is the checkout of `Hytools/rfcs`.
- Adapted from mattpocock/skills (MIT): grill-with-docs, which combines
  grilling and domain-modeling.
  <https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs>

## Purpose

Reach a shared understanding of what to build before anything is written, and
leave behind the domain language (`CONTEXT.md`) that every later step uses, plus
grill notes that `to-rfc` or `to-tickets` turns into a document.

## Steps

1. **Load what exists.** Read `CLAUDE.md`, `CONTEXT.md`, the RFC process
   (`<rfcs>/rfcs/001-rfc-process.md`) and every RFC in `<rfcs>/rfcs/` whose
   topic overlaps, read by its `status` (see **RFC statuses** below), the grill
   notes in `<rfcs>/grills/` (settled in earlier sessions, not yet written up:
   build on them like on a draft), and the code the topic touches. The prior art
   `system-grill` lists (OBot, the archived HyTools repositories) is a reference
   for behaviour.

2. **Map the design tree.** Every decision branches into the decisions that hang
   off it. Typical branches here:
   - Which **service** owns this behaviour and its data? Which other services
     must learn about it, and how (REST call, event, shared database)?
   - What are the domain objects, their identity, and the rules that must always
     hold?
   - Which actions change state, and which are rejected (and why)?
   - What happens when Hypixel, Mojang or Discord is slow, rate-limited, down,
     or says something surprising (a renamed player, a removed role, a member
     who left)?
   - What do the Discord member and the server admin see: commands, buttons,
     panel pages, log messages, in which languages?
   - What personal data is stored, for how long, and how is it erased?

3. **Grill in rounds.** The **frontier** is every decision whose prerequisites
   are already settled. Ask the whole frontier, in this way:
   - **Context first.** Before each round, write 2-4 lines of plain text: what
     you found in the repo and what the questions are about. Say how many
     questions and popups follow ("9 questions, 3 popups").
   - **Popup is the default.** Every decision goes into the **AskUserQuestion**
     popup, yes/no questions included. Give 2-4 real alternatives, each with its
     consequence in the description. Put your recommended answer first, end its
     label with "(Recommended)" and give the reason ("because ...").
     `multiSelect` when the answers are not exclusive. The user can always type
     their own answer through "Other".
   - **Plain text only for what cannot be a choice:** you need a name, a number
     or a rule in the user's own words and there are no sensible options. Number
     them. Never use the text list for questions that have a recommended answer
     and alternatives, and never invite "yes to all". When in doubt, use the
     popup.
   - **A popup holds at most 4 questions.** A frontier of more than 4 is asked
     as consecutive popups of up to 4, one right after the other, with no text
     in between. Recompute the frontier only after the last popup. If the
     frontier is very large, ask the questions that shape the design most first
     and recompute.
   - Every question must stand on its own: name the service, object or term,
     never "see above". Keep the question text to one or two sentences; details
     belong in the text before the popup or in the option descriptions.

   A question that depends on another open question waits for a later round.

4. **Facts are your job, decisions are the user's.** Never ask the user
   something you can look up in the repositories, in the prior art or in the
   Hypixel, Mojang and Discord API docs (dispatch a subagent with a fresh
   context if it's a big search). Put every decision to the user.

5. **Build the language as you go** (don't batch it):
   - A term conflicts with `CONTEXT.md` → call it out: "CONTEXT.md defines
     *Verification* as X, you seem to mean Y. Which is it?"
   - A term is vague or overloaded → propose one precise term ("guild" means
     both a Discord server and a Hypixel guild: pick one word for each).
   - Stress-test relationships with concrete edge-case scenarios ("A member
     verifies, then unlinks Discord on Hypixel. At the next refresh, what
     happens to their roles?").
   - The user says how something works → check the code agrees; surface
     contradictions.
   - A term is settled → write it into `CONTEXT.md` right away, using
     [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md).

6. **Decide the document.** Check the topic against "When an RFC is needed" in
   RFC 001. Substantial → it gets an RFC, and the grill must also have covered
   what its template asks for: the alternatives and why they lose, drawbacks,
   prior art, what stays open. Not substantial → issues only. Put the call to
   the user as a popup with your recommendation. Never contradict an accepted
   RFC; if the topic seems to need that, say so: it takes a new RFC that
   supersedes it.

7. **Finish.** The session is done when the frontier is empty: every branch
   visited, nothing silently assumed. Write the agreed understanding as normal
   text, 5–10 short bullets, one point per line. Then ask the user to confirm
   with AskUserQuestion: a short question only ("Is this the shared
   understanding?") with the options "Yes, go on" and "Change something". Never
   put the summary into the question text: a popup cannot show it. Do not act on
   it before they confirm.

8. **Save the grill notes** to `<rfcs>/grills/<topic>.md`, `<topic>` in kebab
   case (the future RFC's `feature` ident when the call is RFC), from the
   template below. They carry everything a later session needs without this
   conversation: write each decision with the option chosen and why, not just
   the answer. Run `nix develop -c rumdl fmt .` in `<rfcs>`. Propose the commit
   (`docs(grill): <topic>`, with `CONTEXT.md` if it changed) on `main` of
   `<rfcs>`, and commit on the user's approval. Grill notes are working
   material, not decisions: RFC 001 lets them land on `main` without a PR, and
   the RFC's PR deletes them.

   A grill that only changes an earlier topic's notes edits that file instead.

## RFC statuses

How every `hytools` skill reads an RFC's `status` (RFC 001 defines them):

| Status              | Build on it          | Cut issues from it |
| ------------------- | -------------------- | ------------------ |
| `accepted`          | yes, as a rule       | yes                |
| `draft`             | as a proposal        | no                 |
| `deferred`          | yes, in principle    | not now            |
| `superseded by NNN` | no, follow it to NNN | no                 |
| `rejected`          | no                   | no                 |

- `accepted`: never contradict it; changing it takes a new RFC that supersedes
  it.
- `draft`: an open decision; anything built on it says so.
- `superseded by NNN`: NNN is the rule; the old one is prior art for the
  reasoning NNN replaced.
- `rejected`: an answer already given; cite it when one of the alternatives it
  turned down comes back.

## Grill notes template

```md
# <Topic>

- Grilled: YYYY-MM-DD
- Call: RFC `<feature>` | issues only, in <repository>
- Builds on: <accepted RFCs, other grill notes>

## Problem

What it solves, for whom, in two or three sentences.

## Agreed

- One decision per bullet: the choice, and why it won.

## User stories

1. As a <actor>, I want <feature>, so that <benefit>

## Alternatives rejected

- <Option>: why it lost.

## Drawbacks and risks

## Prior art

## Test seams

Only if they were discussed; `to-rfc` agrees them otherwise.

## Open questions

What the grill left open, and whether it blocks the RFC.

## Terms added to CONTEXT.md
```

## Output

- `<rfcs>/grills/<topic>.md`, confirmed by the user and committed on approval:
  `to-rfc` turns it into an RFC, or `to-tickets` into issues, in this session
  or a later one
- `CONTEXT.md` created or updated
