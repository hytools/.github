---
name: to-rfc
description: >-
  Turn grill notes (Hytools/rfcs grills/<topic>.md, written by
  grill-with-docs) into a draft RFC in Hytools/rfcs, from its
  template, including the user stories and the test seams. The RFC is the spec.
  No new interview, only synthesis. Use on grill notes whose call is RFC.
---

# to-rfc

- Follows RFC 001 (`<rfcs>/rfcs/001-rfc-process.md`): the RFC's Detailed design
  is the spec; there is no separate spec document.
- `<rfcs>` is the checkout of `Hytools/rfcs`.

## Purpose

Write the decision down, from the grill notes, so the review, the issues, the
implementation and the final checks all work against the same document. It
doesn't need the session the grill ran in.

## Steps

1. **Pick the notes.** The path passed in, or else list `<rfcs>/grills/` with
   each file's call and open questions and ask which one. Notes whose call is
   "issues only" go to `to-tickets` instead. Read the notes, and the notes and
   RFCs they build on: an RFC built on a draft or on other notes says so in its
   Unresolved questions.

2. **Don't interview.** Synthesize what the notes agreed. Only ask if something
   the template needs is missing from them, and then ask at most one round; add
   the answers to the notes too.

3. **Explore the code** if you haven't: the modules the topic touches, their
   schema, their routes or commands, and the prior art the notes cite. Use the
   terms from `CONTEXT.md` everywhere, and read the other RFCs by their status
   (`hytools:grill-with-docs`, RFC statuses). An alternative a rejected RFC
   already turned down goes in Alternatives with a link to it. An RFC that
   changes an accepted one says so in its Summary, and its PR sets the old one's
   status to `superseded by NNN`.

4. **Agree the test seams**, unless the notes already settled them (skip for an
   RFC with nothing to build). A seam is
   the public boundary a test observes behaviour through. Prefer the highest
   seam; the fewer, the better: a whole service driven through its public
   interface (HTTP for the API, commands for the bot) with a real database and
   fakes only for Hypixel, Mojang and Discord, then pure domain tests for rules
   with many variations. The repository's `CLAUDE.md` and accepted RFCs may
   define seams of their own. Give each proposed seam one line on what it
   catches and what it misses. Confirm the seams with the user.

5. **Write the draft** in `<rfcs>` (missing → stop and ask):
   - Pull `main` there, create `dev/<feature>`, copy `000-template.md` to
     `rfcs/NNN-<feature>.md` with the next free number, `status: draft`, today's
     date, the user's GitHub handle as author.
   - Fill every section; leave the template's comments out. The notes map onto
     it: Problem and User stories → Motivation, Agreed → Detailed design,
     Alternatives rejected → Alternatives, and so on. The seams go under
     `### Testing` in the Detailed design. No file paths or code in the Detailed
     design: name modules, routes, commands and types instead.
   - Delete the grill notes in the same change: the RFC replaces them.
   - Run `nix develop -c rumdl fmt .` then `nix develop -c rumdl check .` there.
   - New terms the grill settled are already in `CONTEXT.md` (committed with
     the notes): name them in the summary for the user.

6. **Hand it over for review.** Show the RFC's path and a 3-line summary.
   Propose the commit (`docs(rfc): propose <feature>`) and, on the user's
   approval, commit it. Then offer to push the branch and open the PR against
   `main` (pushing needs the user's yes); once it exists, put its link in
   `related-issues`.

7. **Acceptance is the user's.** The RFC is accepted when the user merges the PR
   with `status: accepted` (RFC 001). Don't flip the status yourself unless the
   user tells you to, and don't cut issues from a draft.

## Output

- `<rfcs>/rfcs/NNN-<feature>.md` on `dev/<feature>`, `status: draft`, formatted,
  and its PR once the user approves pushing; the grill notes it came from
  deleted on that branch
- Its path plus a 3-line summary for the user
