🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F4-02 Clarification questions

# 🖥️ S-F4-02 Clarification questions

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🧭 Purpose

Asks the person about each finding of the semantic checks, one question at a time, with the options and the recommended one first ([BR-F11-04](../../f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)). It changes nothing by itself: an answer becomes a proposed edit the person approves ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)). With no terminal, the same questions print as warnings.

## 📍 Entry points

`hscaffold spec check`, `hscaffold spec contradictions`, and the same commands run by a hook, CI or the done check of a ticket ([UC-F5-05](../../f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## 🖼️ Mock-up

```text
$ hscaffold spec check
Result  ok. 2 questions about your change. They do not change this result.

❓ Question 1 of 2  ·  wording  ·  02-functional/f05-tickets/business-rules/br-f5-09-x.md  line 14
   "The board should update quickly." uses "quickly", a word of your vague-word list.
   What do you mean?
   1. Within 5 seconds (recommended: the other timings of this page are in seconds)
   2. Keep "quickly" and record why
   3. Something else, I will write it
   Your choice [1]:

   Proposed edit, line 14:
   - The board should update quickly.
   + The board SHALL update within 5 seconds.
   Write this edit? [y/N]
```

The wording is Proposed.

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Question header | Output | | Number, check, page and line |
| Finding | Output | | One sentence |
| Options | Output | | At least two, the recommended one first and marked |
| Your choice | Number | `1` | An option number, `s` to skip |
| Write this edit | Confirm | No | The edit is shown first, and written only on `y` ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)) |

## 🕹️ Actions

- A number chooses an option, `s` skips (the question is raised again at the next run), `k` keeps the text as it is (the finding is not asked again for the same text).
- `y` approves the shown edit, `n`, Enter or Ctrl-C declines it. Nothing is written without `y`.
- `--format json` prints the questions as data and asks nothing.

## ♻️ States

| State | What prints |
| --- | --- |
| Loading | Nothing apart from the report's progress bar |
| Empty | Nothing: no question line is printed |
| Partial | `Question 2 of 5` and the remaining count |
| Error | `Cannot read the glossary page. The glossary check was skipped.` as a warning |
| Done | `2 questions: 1 applied, 1 kept. Result ok. Exit code 0.` |

## ⌨️ Non-interactive mode

With no terminal, each question prints as one warning line and its options, and nothing is asked. The exit code is the one the structural checks give.

```text
WARN  wording  02-functional/f05-tickets/business-rules/br-f5-09-x.md:14  "quickly" is on the vague-word list.
      Options: 1 (recommended) within 5 seconds; 2 keep "quickly" and record why; 3 write something else.
      Nothing was changed.
```

## 📟 Narrow terminals and plain output

Under 80 columns the header, the finding and each option go on lines of their own. With `NO_COLOR` or without a TTY there is no colour and no box character, and every line starts with its word `WARN` or `Question`. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Meaning is never carried by colour alone: each question starts with a word, and the recommended option says "recommended" in text. A screen reader reads header, finding and options as plain lines in that order.

## 🔗 Shown in

[UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](../use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-03](../use-cases/uc-f4-03-check-the-specifications.md), [FL-F4-03](../flows/fl-f4-03-from-a-change-to-its-clarifications.md), [S-F4-01](s-f4-01-specification-check-report.md) (the report that lists the questions apart from the failures).

## ❓ Open questions

None.

---

⬅️ [S-F4-01 Specification check report](s-f4-01-specification-check-report.md) · ⬆️ [Up](README.md)
