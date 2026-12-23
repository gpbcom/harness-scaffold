🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F8-03 Every bug cites the specification it contradicts

# 📏 BR-F8-03 Every bug cites the specification it contradicts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every bug cites the specification item it contradicts and quotes the line, in at most 25 words, and every scenario's expected result cites its specification.

## 💭 Why

The specifications are the oracle. A bug with no specification line is an opinion, and a team cannot act on opinions. The citation also tells the team which item to fix when the product or the specification is wrong. A thing the specifications do not state may be a usability issue or a request, never a bug ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A bug cites `BR-X-12` and quotes "a closed period refuses new entries" | Passes |
| A scenario `then` line ends with its specification item | Passes |
| A bug with no specification item | Refused |
| A bug citing an item the release manifest does not list | Classified "not yet delivered", never a bug |
| A bug citing an item whose text is silent on the expected result | Recorded as an ambiguity |
| A quotation of more than 25 words | Refused: shorten it |
| A good practice the specifications do not state is broken | Usability issue, not a bug |

## 📍 Applies to

- [📝 UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) (personas cite specifications), [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).
- [🗃️ E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md), [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md), [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

## 🚧 Exceptions

Usability issues and ambiguities cite the specification they touch when there is one, and may cite none for a baseline rule.

## 🎛️ Configurable

The 25 words limit is the design's default and is configurable (Proposed: `qa.quote-max-words`). The citation itself is not.

## ❓ Open questions

None.

---

⬅️ [BR-F8-02 Verdicts come from deterministic scripts](br-f8-02-verdicts-come-from-deterministic-scripts.md) · ⬆️ [Up](README.md) · ➡️ [BR-F8-04 The fleet runs isolated](br-f8-04-the-fleet-runs-isolated.md)
