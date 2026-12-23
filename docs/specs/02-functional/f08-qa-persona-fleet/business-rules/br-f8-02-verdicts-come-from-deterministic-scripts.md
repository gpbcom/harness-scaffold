🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F8-02 Verdicts come from deterministic scripts

# 📏 BR-F8-02 Verdicts come from deterministic scripts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Pass and fail come from deterministic scripts: an agent never decides a verdict, and an agent's finding becomes a bug only once a script reproduces it.

## 💭 Why

Agents explore and judge well but are not repeatable. A bug that a person cannot replay costs more than it is worth. The design this module generalises sets the same line: scripts decide, agents explore, and a judge that did not run the test classifies the result.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A script fails three times out of three on fresh restores | Real failure, sent to triage |
| A script fails once in three and the business outcome differs | Bug marked intermittent |
| A script fails once in three and only timing differs | Test defect, quarantined after two such events in five runs |
| A persona agent reports an unexpected result and no script reproduces it | Usability candidate, never a bug |
| A usability judge says a message is unclear | Usability issue, never a bug |
| The agent that ran the test says "this is a bug" | Ignored: a separate triage step classifies |
| The same inputs are judged twice | Same verdicts |

## 📍 Applies to

- [📝 UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md) (scripts written for each scenario), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
- [🗃️ E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md), [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md), [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

## 🚧 Exceptions

A usability scenario with a written rubric may be judged by an agent, and its only possible result is a usability issue.

## 🎛️ Configurable

The number of re-runs and the quarantine threshold are configurable: `qa.retries` (Proposed, default 2) and `qa.quarantine-after` (Proposed, default twice in five runs). The rule that no verdict comes from an agent alone is not.

## ❓ Open questions

None.

---

⬅️ [BR-F8-01 The fleet never sees the code](br-f8-01-the-fleet-never-sees-the-code.md) · ⬆️ [Up](README.md) · ➡️ [BR-F8-03 Every bug cites the specification it contradicts](br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
