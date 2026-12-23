🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F11-02 Interview coverage report

# 🖥️ S-F11-02 Interview coverage report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🧭 Purpose

The coverage of the interview: how many topics are answered, proposed, open, not applicable or still to do, per part, which technical topics of the catalogue are covered, and what is needed before the record can be confirmed ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)). It is the first screen of a resume and of a review.

## 📍 Entry points

The end of the functional part and of the technical part ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)), a resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)), the review ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)), a revisit ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)), and `hscaffold interview --report` (Proposed option), which prints it and changes nothing.

## 🖼️ Mock-up

```text
 🎤 Interview coverage   acme-api   record: docs/INTERVIEW.md   status: in review
 ----------------------------------------------------------------------------------------
 Part         Topics  Answered  Proposed  Open  Not appl.  To do
 Functional       12        9         1     1          1      0
 Technical        24       17         2     2          3      0
 Total            36       26         3     3          4      0

 Proposals to confirm (3)
   FT-04.2  Primary users          (Proposed, from README.md:12)
   TT-01.1  Languages              (Proposed, from pyproject.toml:1)
   TT-02.1  Git host               (Proposed, from .git/config)

 ⏳ Open topics (3)
   FT-09    Reporting              waiting for the budget
   TT-11    Observability          to be decided
   TT-19    Data retention         to be decided

 Not applicable (4)   FT-07, TT-14 to TT-16: no graphical interface

 Keys written to harness.yaml: languages, git.host, ai-tools, modules, team, gui
 Technical coverage of the catalogue: 24 of 24 topics asked

 💡 To confirm: answer or accept the 3 proposals.   c confirm   r review   t topic   q quit
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Table of counts | table | per part | States of [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md); the totals add up to the topics of the catalogue |
| Proposals to confirm | list | all | Each with its source ([E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)) |
| Open topics | list | all | Each with its reason |
| Not applicable | list | grouped | Grouped when they share a reason |
| Keys written | list | the keys in `harness.yaml` | Names only, never values that could be secret |
| Coverage line | text | the catalogue's | Topics asked against topics of the catalogue ([E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md)) |
| Next action line | text | depends on the state | Says what blocks the confirmation, or that it can be confirmed |

## 🕹️ Actions

- **c:** confirm the record, allowed only when no topic is `pending`, `in-progress`, `to-review` or `proposed` ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- **r:** go through the proposals and open topics one by one ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- **t:** open one topic by its ID ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
- **q:** leave. Nothing changes.
- `--report` prints the screen once and exits with code 0, or 1 when the record cannot be confirmed (Proposed).

## ♻️ States

- **Loading:** "Reading INTERVIEW.md..." on one line.
- **Empty:** a record with no answer prints "No question answered yet. Start with `/interview`." and the counts at zero.
- **Partial:** topics `pending` or `in-progress` are counted in the "To do" column and listed (Proposed).
- **Complete:** "Every topic has a state. The record can be confirmed."
- **Confirmed:** the header shows `status: confirmed on <date> by <name>` and the next step line names the generation ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).
- **Error:** an unparsable record prints the line and the reason ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)) and no counts.

## ⌨️ Non-interactive mode

`hscaffold interview --report` runs with no terminal: it prints the same text with no colour and no keys line, and exits with the code above. This is the way a CI job checks that a record is confirmed (Proposed).

## 📟 Narrow terminals and plain output

Under 80 columns the table keeps its first two columns and prints the others as `answered 9, proposed 1...` lines ([REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). With `NO_COLOR` or without a TTY there are no colours or cursor movement ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)). Rows are never cut: a long reason wraps. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

The state of each topic is a word, never only a colour or a symbol. The table has a heading row and every list has its count in its title, so a screen reader announces how many items follow.

## 🔗 Shown in

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [S-F11-01 Interview question](s-f11-01-interview-question.md) · ⬆️ [Up](README.md)
