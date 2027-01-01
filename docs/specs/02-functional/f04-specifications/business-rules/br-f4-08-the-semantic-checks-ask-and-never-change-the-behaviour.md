🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-08 The semantic checks ask, and never change the behaviour

# 📏 BR-F4-08 The semantic checks ask, and never change the behaviour

**Status:** ✅ specified

**Built:** ⬜ not yet: `specs.checks`, `specs.glossary`, `specs.wording`.

## 🗣️ Statement

The wording, glossary, drift, contradiction and measurability checks add safety to every change of the specifications and never change the behaviour of `hscaffold spec check`: they never refuse a change, never rewrite a page and never change its exit code. Their only effect is a clarification question to the person, with the options and the recommended one first. With no terminal, the question is a warning in the report. The person's answer is applied only with their approval.

## 💭 Why

The owner stated it on 2026-12-11 ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)): the checks "MUST add safety during any specification modification BUT MUST NOT MODIFY the overall behaviour. The only modification is asking for clarification when there is something fishy." A word that looks vague to a script may be right for the team, so a script that refuses would block work on a guess. A question costs a minute and keeps the decision with the person ([BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A tree with only wording, glossary, drift, contradiction or measure findings | `spec check` exits `0`, and the questions are listed apart from the failures |
| A tree with one broken link and three wording findings | `spec check` exits `1`, as for the link alone |
| A requirement says "quickly" | One question: the options (a duration, keep the word, add it to the glossary), the recommended one first. No page is changed |
| No terminal | Each question is a warning line of the report, and the exit code is unchanged |
| `--format json` | The questions are a list apart from the findings |
| The person answers with a choice | The edit is shown first and written only after the person approves it ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)) |
| The person answers "keep as it is" | The answer is recorded, and the same finding on the same text is not asked again |
| A project turns a semantic check off in `specs.checks` | It does not run. No key makes a semantic check fail |
| An agent confirms a contradiction | The finding is still only a question. The agent never decides |

## 📍 Applies to

[UC-F4-03](../use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](../use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md), [BR-F4-09](br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), [BR-F4-10](br-f4-10-one-term-one-word.md), [BR-F4-13](br-f4-13-every-persona-and-every-entity-is-used.md), [BR-F4-14](br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [E-F4-06](../data/e-f4-06-clarification-question.md), [S-F4-01](../screens/s-f4-01-specification-check-report.md), [S-F4-02](../screens/s-f4-02-clarification-questions.md), [FL-F4-03](../flows/fl-f4-03-from-a-change-to-its-clarifications.md).

## 🚧 Exceptions

None. The structural checks of [UC-F4-03](../use-cases/uc-f4-03-check-the-specifications.md) (sections, IDs, links, navigation, flowcharts, coverage and the gate) keep refusing as before: they are not semantic checks, and this rule does not touch them. The one deliberate exception of V2 to [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the verified assignee of [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), is not a check of the specifications. The persona and entity usage and duplicate checks ([BR-F4-13](br-f4-13-every-persona-and-every-entity-is-used.md), [BR-F4-14](br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)) are the owner's second exception ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)): they ask first, as this rule says, and refuse the change while no option is picked.

## 🎛️ Configurable

A project may switch a semantic check off, or set its vague words, its length limit and its glossary (`specs.checks`, `specs.wording`, `specs.glossary`). No setting makes a semantic check refuse, rewrite or change the exit code.

## ❓ Open questions

None.

---

⬅️ [BR-F4-07 Every use case and every flow has its flowchart](br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-09 A quality requirement gives its measure and its target](br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
