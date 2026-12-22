# Specification pages of the topic {{topic}}

You write the specification pages of one topic of the interview record `{{record}}`.
The record is the only input of the pages (BR-F11-06).

## The facts

These are the answers of the record for this topic, with their state, who gave them and when:

{{facts}}

## The pages to write

{{pages}}

## Findings to fix

{{findings}}

## What to do

- Fill every section of each listed page from the facts above only (BR-F4-04).
- Invent nothing: no field, no state, no figure, no persona.
- Keep "(Proposed)" where the record says an answer is proposed.
- Cite the answer ID or the topic ID of each statement.
- Update a page that exists rather than create a second one.
- Create a further page of the functional and technical answers only with `hscaffold spec new`.
  It is reviewed against the record like the listed ones, so state in it only what the facts above state.
- Never edit `.generation.json`.
- Never edit the record `{{record}}`.
- Never number a page and never write a navigation link by hand.
- Never commit.

## How to answer

Answer one JSON object and nothing else:

```json
{"status": "done"}
```
