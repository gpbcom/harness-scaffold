🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F4-01 Specification check report

# 🖥️ S-F4-01 Specification check report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🧭 Purpose

The report of `hscaffold spec check` ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) and of the retro-spec gate ([UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)): which pages break which rule, where, and what to do, in the order a person fixes them. When all is right, it prints nothing in plain mode.

## 📍 Entry points

`hscaffold spec check`, `hscaffold spec retro check`, `hscaffold spec retro gate`, and the same commands run by a hook, CI or the done check of a ticket ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## 🖼️ Mock-up

```text
$ hscaffold spec check
📚 Checking docs/specs  214 pages, 11 kinds

❌ FAIL  02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page.md
  line 41   sections    "## Error flows" is blank. Write the errors, or "None" with a reason.
  line 77   flowcharts  No mermaid flowchart under "## Flowchart". Every use case needs one.
❌ FAIL  02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md
  line 12   ids         BR-F1-99 resolves to no page.
  line 30   links       ../data/e-f1-09.md does not exist.
❌ FAIL  02-functional/f04-specifications/business-rules/README.md
  line 9    navigation  BR-F4-08 is not in the Contents.

Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1
❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.
```

When the semantic checks have something to ask, the questions are listed apart from the failures, after the result line, and never change it ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [S-F4-02](s-f4-02-clarification-questions.md)):

```text
✅ Result   ok: 214 pages, no breach. Exit code 0.

❓ 2 questions, 0 failures. They are asked one by one, or printed as warnings with no terminal.
  line 14   wording     "quickly" is on your vague-word list.   (S-F4-02, question 1)
  line 31   glossary    "install scope" is not a glossary term.  (S-F4-02, question 2)
```

## 🏷️ Prompts and fields

None: the report asks nothing. Its columns are:

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Status word | `FAIL` or `ok` | `FAIL` per page with a breach | A page with no breach is not printed |
| Line | Number | Line of the heading, link or ID | The first line of the breach |
| Check | `sections`, `ids`, `links`, `navigation`, `flowcharts`, `coverage`, `gate` | Name of the check | Fixed set ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) |
| Message | Text | Says what is wrong and how to fix it | One sentence ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)) |

## 🕹️ Actions

- None are accepted: the screen is a report.
- Options of the command: `--summary` (counts and the first 30 findings), `--format json` (the same findings, machine-readable), `--path <folder>` and `--changed --base <ref>` (Proposed).
- The exit code is 0 when there is no breach, 1 when there is one, and 2 when the check could not run. A question is never a breach: it does not change the exit code.

## ♻️ States

| State | What prints |
| --- | --- |
| Loading | A rich progress bar `Checking docs/specs ... 120/214 pages` on a terminal; nothing without one |
| Empty | Nothing in plain mode; on a terminal, `ok  214 pages, no breach` |
| Partial | `--changed`: `Checking 6 changed pages (the IDs and links resolve against the whole tree)` |
| Error | `Cannot check: docs/specs does not exist. Run hscaffold spec init.` and exit code 2 |
| Questions | The list of questions after the result line, or one `WARN` line each with no terminal; `--format json` holds them in a list of their own |
| Done | The summary line `Result  FAIL: 5 breaches in 3 pages. Exit code 1.` or `Result  ok` |

The retro-spec gate prints, in the same shape, `FAIL  src/api/imports.py  line 42  gate  route POST /v1/imports is added and not specified.`

## ⌨️ Non-interactive mode

Nothing is asked in any mode. Without a TTY, the progress bar is not drawn and only findings print; `--format json` replaces the text report for tools and hooks, and the exit code is the same.

## 📟 Narrow terminals and plain output

- Under 80 columns, each finding wraps with its page on a line of its own, then `line`, check and message on the next, indented by two spaces.
- With `NO_COLOR` or without a TTY, there is no colour and no box or bar characters; every line still starts with its word `FAIL`.
- Paths are printed with forward slashes on every system. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- Meaning is never carried by colour alone: each breach starts with the word `FAIL`, and the check's name is a word.
- A screen reader reads each finding in the order page, line, check, message, as plain lines with no table drawing.
- Symbols, when the terminal draws them, are always followed by their text.

## 🔗 Shown in

[UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [FL-F4-01](../../../02-functional/f04-specifications/flows/fl-f4-01-specify-a-project.md), [FL-F4-02](../../../02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F4-02 Clarification questions](s-f4-02-clarification-questions.md)
