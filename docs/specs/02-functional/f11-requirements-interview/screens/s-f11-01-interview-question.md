🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F11-01 Interview question

# 🖥️ S-F11-01 Interview question

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🧭 Purpose

One screen, one question: it shows a topic's question with its two to four options, the recommended one first, and a free answer, so that the person decides in one move ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)). The same screen serves every topic, functional or technical, and shows a proposal "(Proposed)" ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 📍 Entry points

Every question of [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) and [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), and the questions of [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) and [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md). In Claude Code it is the structured question of the AskUserQuestion tool. In a tool with no structured questions it is printed as numbered options in plain text (Proposed).

## 🖼️ Mock-up

A structured question in a tool that supports it (the way Claude Code shows it, Proposed):

```text
 🎤 Technical 3 of 14   TT-02 Git host                                     INTERVIEW.md: draft
 ----------------------------------------------------------------------------------------
 Which Git host will the project use?

   (o) GitHub (Recommended)    pull requests, projects and automerge
   ( ) GitLab                  merge requests, issues and boards
   ( ) Bitbucket               pull requests, Jira
   ( ) Other                   type your own answer

   Used for: harness.yaml key git.host. Not asked again by hscaffold init.

 Up Down move   Enter choose   l later   n not applicable   b back   ? help   Ctrl+C pause
```

The same question in plain text, with a proposal from the adoption scan:

```text
Technical 3 of 14. TT-02 Git host.
Which Git host will the project use?
  1. GitLab (Proposed, from .git/config)
  2. GitHub
  3. Bitbucket
  0. Other: type your own answer
Type a number, or "later", "not applicable" or "back".
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Header | text | Part, position, topic ID and title | Position is the topic's rank in its part; the state of the record is on the right |
| Question | text | The catalogue's text | One question, in one or two lines ([E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)) |
| Options | single choice | The first, marked "(Recommended)" | Two to four, then a free answer ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)) |
| Proposal | single choice | The option marked "(Proposed)" | Shown first on an existing project, with its source ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)) |
| Free answer | text | none | Not empty, stripped, never a secret ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) |
| Key line | text | The `harness.yaml` key, or none | Shown only when the topic sets a key ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)) |
| Later, not applicable | action | none | A reason is asked ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)) |

## 🕹️ Actions

- **Up, Down:** move. **Enter:** choose the option, or accept the typed text and write it to the record.
- **l:** later. The tool asks a reason in one line, and the topic becomes `open`. **n:** not applicable, with a reason.
- **b:** back to the previous answer, which is shown for change ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), alternative 5a).
- **?:** a longer help with an example. **p:** propose, the tool offers an answer marked "(Proposed)" (Proposed key).
- **Ctrl+C:** pause. The record keeps every answer and the interview resumes later ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).
- A typed answer is checked when it is accepted. A refusal prints the rule under the field and keeps the cursor on it.

## ♻️ States

- **Asking:** as in the mock-ups.
- **Proposed:** the first option reads `(Proposed, from <source>)` and a line says it counts as an answer only when chosen.
- **Error:** the line under the field, for example `Invalid git.main-branch: "my branch". Use no spaces.`
- **Not available:** an option whose adapter or pack is not built is dimmed with `(not available yet)` and cannot be chosen.
- **Saved:** a line `Saved: TT-02.1 = GitLab` stays above the next question, so that each answer is visible once written.
- **Several independent questions:** shown one after the other on one screen, up to four, each with its own options ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).

## ⌨️ Non-interactive mode

The screen is never shown without a person: there is no replay of an interview, and `hscaffold interview` without a terminal exits with code 2 and asks nothing ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)). The harness answers it wrote can be replayed with `hscaffold init --config harness.yaml` ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).

## 📟 Narrow terminals and plain output

Under 80 columns the option descriptions wrap under their option and the header drops the state of the record ([REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). With `NO_COLOR` or without a TTY the screen prints as the plain-text mock-up, with no colour and no cursor movement ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)). The marks "(Recommended)" and "(Proposed)" are words, never colours. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

The selected option is marked by the `(o)` symbol and by the word of its line, not by colour alone. Every action has a key and a word. The plain-text form can be read by a screen reader line by line, and the question is the first line after the header.

## 🔗 Shown in

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [FL-F11-01](../../../02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md).

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor has no confirmed headless mode: how this screen is shown in Cursor is not decided, and it falls back to the plain-text form).

---

⬆️ [Up](README.md) · ➡️ [S-F11-02 Interview coverage report](s-f11-02-interview-coverage-report.md)
