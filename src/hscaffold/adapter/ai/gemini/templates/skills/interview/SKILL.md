---
name: interview
description: Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.
---

# Requirements interview of {{ project.name }}

Interview the person about the requirements of {{ project.name }}, topic by topic, and record each answer in `docs/INTERVIEW.md`.

## How to ask

- Ask one question at a time, with two to four options. Put the recommended option first and mark it `(Recommended)`. Always allow a free answer.
- Group questions only when they are independent, and never more than four together.
- Without structured questions, print the options numbered, with `0` for a free answer, and accept `later`, `not applicable` or `back`.

## Who answers

- Only the person answers. Never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing.
- A proposal made by you, a scan or a pack is marked `(Proposed)` with its source. It stays a proposal until the person chooses it.

## Topics left open or not applicable

- A topic the person cannot answer yet is left open.
- A topic that does not apply is marked not applicable. Ask the reason in one line and record it. With no reason, there is no record.

## Recording

- Write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`.
- Keep its machine-readable record in step with that table.

## Limits

Never start the generation of the specifications. The interview only collects the answers.
