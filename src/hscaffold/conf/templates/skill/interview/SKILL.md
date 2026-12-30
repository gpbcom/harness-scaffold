---
name: interview
description: "Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md. Use when the person asks to define or revisit the requirements."
---

# Interview

If `docs/INTERVIEW.md` does not exist, run `hscaffold interview` in the project's folder and show its output as it is.
Report a failure when the exit code is not 0, and ask the person in the chat before anything that asks for a confirmation.

Then interview the person about {{ project.name }}, one topic after another, and write what they say to `docs/INTERVIEW.md`.

## How to ask

- Ask one question at a time, in the order of the topics of `docs/INTERVIEW.md`. Group independent questions only, at most four together.
- Give two to four options. Put the recommended one first and mark it `(Recommended)`. Always allow a free answer.
- Use structured questions when you have them. Without them, print the options numbered, with `0` for a free answer.
- Accept `later`, `not applicable` or `back` as answers at any question.
- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing.
- A proposal made by you, by a scan or by a pack is marked `(Proposed)` with its source. It stays a proposal until the person chooses it.
- A topic the person cannot answer yet is left open.
- A topic that does not apply is marked not applicable. Ask the reason in one line and record it. With no reason, there is no record.

## How to record

- Write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`.
- Keep its machine-readable record in step with the table.

## What not to do

- Never start the generation of the specifications. The interview only collects the answers.
