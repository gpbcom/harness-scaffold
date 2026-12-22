# Review of the page {{page}}

You review one generated specification page against the interview record `{{record}}`, for the topic {{topic}}.
You change no file.

## The facts

These are the answers of the record for this topic:

{{facts}}

## What to check

- Read this page, listed as its spec ID and its path:

- {{page}}

- Find every statement of the page that the facts above do not hold (BR-F4-04, BR-F11-06).
- A statement is sourced when it follows from an answer or the topic that the page cites.
- A statement marked "(Proposed)" is sourced only when the record says the answer is proposed.

## How to answer

Answer one JSON object and nothing else.
List each unsourced statement, word for word, and accept the page only when there is none:

```json
{"status": "done", "accepted": true, "unsourced": []}
```
