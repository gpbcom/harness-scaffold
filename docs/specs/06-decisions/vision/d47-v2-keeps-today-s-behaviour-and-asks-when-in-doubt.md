🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D47 V2 keeps today's behaviour and asks when in doubt

# 📜 D47 V2 keeps today's behaviour and asks when in doubt

**Status:** ✅ decided by the owner on 2026-12-11

**Built:** ⬜ not yet: `specs.wording`.

## 🗺️ Context

[D46](d46-scope-of-v2-and-the-head-to-head.md) adds 21 things to Harness-Scaffold, and many are checks: wording rules, a glossary, drift, contradictions, measurable quality words, plan questions, a scan of skills. A check that refuses or rewrites can change what a project does today, and a team that adopted the tool for its present behaviour would find it different after an upgrade. The owner set the rule on 2026-12-11: the checks of V2 "MUST add safety during any specification modification BUT MUST NOT MODIFY the overall behavior. The only modification is asking for clarification when there is something fishy."

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Every new check only asks. Nothing it finds refuses, blocks or rewrites, and no exit code changes** | A project upgrades with no surprise. A finding that nobody answers is not enforced, so safety depends on the person reading the question |
| New checks refuse, with an opt-out | Stricter, but the first run after an upgrade can stop work that passed before |
| New checks refuse only in new projects | Two behaviours to explain and to test |

## 🔑 Choice

**V2 adds safety and choice. It never changes today's behaviour.** Four rules follow, for every page and every ticket of V2.

1. **Every new key is optional and defaults to today's behaviour.** A project with the `harness.yaml` it has today gets what it gets today. The keys named in V2 (`orchestrator.workflow`, `catalogues`, `rules.packs`, `specs.change-format`, `specs.wording` and the others, all Proposed names) change nothing until the team writes them.
2. **A new check never refuses, blocks or rewrites, and never changes an exit code that today's behaviour gives.** When it finds something fishy, its only effect is a **clarification question** to the person.
3. **The question is the engine's usual one** ([BR-F11-04](../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)): one at a time, two to four options, the recommended one first, and always a free answer and the option to keep things as they are. **The person's answer is applied only with their approval**: the engine shows the edit it would make, and writes it after a confirmation, never before ([BR-F3-07](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
4. **With no terminal, the question is printed as a warning in the report**, and the exit code is unchanged. Nothing waits for an answer that nobody can give.

**The one deliberate exception is [D44](../product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)**, a verified assignee before a ticket is planned or run, which the owner asked for. Even there the engine asks first: it proposes the assignee and waits for the confirmation, and it stops the ticket only when nobody can be asked or confirmed. The second, [D58](../product/d58-an-unclear-persona-or-entity-refuses-the-change.md) of 2026-12-22, is the persona and entity usage and duplicate checks: they ask first, and refuse the change while the answer picks no option.

### What counts as "fishy"

Something that the person may not have meant, which a script can see without judging it:

- an **ambiguous or vague word** in a requirement, from a configurable list ("fast", "easy", "etc.");
- a **term not in the glossary**, or two words for one term ([BR-F4-10](../../02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md));
- a **contradiction**: pages citing the same IDs with different values, limits or rules ([UC-F4-09](../../02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md));
- a **requirement no plan task covers**, a plan that changes storage without its data model page, or an image or a chart changed without the one Compose file ([BR-F5-14](../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md));
- a **quality word with no measure** ([BR-F4-09](../../02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md));
- a **drift** of the corpus, and a **skill or hook** that runs commands, reaches the network or holds a secret ([REQ-T08-06](../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md));
- an **overlap** when a team's change and the engine's change to a managed file meet ([BR-F3-10](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)).

### What a question looks like

In a terminal, the semantic checks of [BR-F4-08](../../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) show, for example:

```text
Clarification (wording) in docs/specs/05-non-functional/performance.md, line 14
"The report opens quickly." What does "quickly" mean here?
  1. (Recommended) State a measure and a target, for example "in under 2 seconds for 95 percent of runs"
  2. Keep it as written
  3. Another answer (type it)
```

The page and line, the check that raised it, what looks fishy, the options and the recommended one first. The answer is recorded ([E-F4-06](../../02-functional/f04-specifications/data/e-f4-06-clarification-question.md)), and a chosen edit is shown and written only after the person approves it. "Keep it as written" ends the question, and the same question is not asked again for the same text.

With no terminal (CI, a hook, a script), the same finding is one warning line of the report:

```text
warning: clarification (wording) docs/specs/05-non-functional/performance.md:14 "quickly" has no measure. Options: state a measure (recommended), keep as written.
```

The exit code is the one the run had without the check.

### What this means for each kind of check

| Check | Today's behaviour that must not change | What the new check does instead |
|---|---|---|
| `spec check` (wording, glossary, drift, contradictions, measures) | It fails on a broken page and passes on a good one, with the same exit codes | Adds questions, listed apart from the failures. A page that passed still passes |
| The plan check | It refuses a plan that fails today's checks | Adds questions shown with the plan for the person's approval, never a refusal |
| `rule check` and a new rule on existing code | The rules a project has keep their severity | A new rule starts as a warning with a shrinking backlog |
| `upgrade` and a managed file with an override | The override is kept, the preview shown, nothing written unconfirmed | An overlap in a three-way merge is asked about, never resolved silently |
| The scan of skills and hooks | A skill or a hook is written as today, once approved | Findings are asked about before writing |
| Workflow packs | `default` is today's flow with today's models | A pack is chosen, never imposed. No pack removes a control of the person |
| Interview facilitation, deltas, importers | The interview, in-place editing and adoption as today | Opt-in. Their proposals stay proposals until the person chooses ([BR-F11-03](../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)) |

### How it is proved

- **The existing tests pass unchanged** after each V2 ticket ([NFR-MAINT-10](../../05-non-functional/maintainability.md)).
- Each new check has a test that runs it on an input that today passes and finds the same exit code and the same files, with the questions added.
- Each ticket of V2 states "today's behaviour unchanged" in its Done when, and for a check, "a finding is a clarification question, the exit code unchanged".

## 🖋️ Decided by

The owner, on 2026-12-11, in the words quoted above.

## 🌱 Consequences

- Every page of V2 is written to this rule, and the reviewer of a V2 ticket checks it (TKT-8, TKT-12).
- [📏 BR-F4-08](../../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) applies it to the specification checks, [BR-F5-14](../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) to the plan check, and [BR-F7-08](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md) to new rules. [S-F4-02](../../02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md) is the screen of the questions.
- [🎚️ NFR-MAINT-10](../../05-non-functional/maintainability.md) states the requirement, measured by the existing tests.
- A fishy finding that nobody answers stays a warning. The person, not the engine, decides what a requirement means.
- It rules out a new check that refuses, that rewrites a page on its own, that changes an exit code, or that asks nothing and guesses. The exception of D44 is the only one.

## 🔗 Related

[D43](../technical/d43-workflows-as-provider-neutral-data.md), [D44](../product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D45](../product/d45-rules-in-any-language-and-rule-packs.md), [D46](d46-scope-of-v2-and-the-head-to-head.md), [D49](../product/d49-nothing-written-without-the-person-s-approval.md), [F4 Specifications](../../02-functional/f04-specifications/README.md)

---

⬅️ [D46 The scope of V2 and the head-to-head](d46-scope-of-v2-and-the-head-to-head.md) · ⬆️ [Up](README.md)
