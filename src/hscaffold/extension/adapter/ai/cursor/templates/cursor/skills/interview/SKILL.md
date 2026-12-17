---
name: interview
description: Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.
---

# Requirements interview

Run the requirements interview of {{ project.name }}.
Write every answer to `docs/INTERVIEW.md`.
Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing.

## How to ask

- Ask one question at a time, in the order of the topics of `docs/INTERVIEW.md`.
- Give two to four options, the recommended one first and marked `(Recommended)`, and always a free answer.
- Group independent questions only, at most four.
- Cursor has no structured questions: print the options numbered, with `0` for a free answer.
- Accept `later`, `not applicable` and `back` at any question.

## Proposals

- Mark a proposal made by you, by a scan or by a pack as `(Proposed)`, with its source.
- A proposal stays a proposal until the person chooses it.

## Topics left open or not applicable

- A topic the person cannot answer yet is left open.
- A topic that does not apply is marked not applicable: ask the reason in one line and record it.
- Without a reason, record nothing.

## Recording

- Write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`.
- Keep its machine-readable record in step with that table.

## Limit

Never start the generation of the specifications.
