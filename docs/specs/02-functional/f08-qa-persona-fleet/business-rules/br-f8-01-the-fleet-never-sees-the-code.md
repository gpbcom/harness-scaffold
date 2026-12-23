🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F8-01 The fleet never sees the code

# 📏 BR-F8-01 The fleet never sees the code

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The fleet sees the specifications, the release manifest, the running product's public interface and its public API, and never the product's code.

## 💭 Why

A tester that has read the code tests the code, not what the product promises. The fleet is a black-box check that the specifications are true, and it is only worth anything if it cannot cheat. The design this module generalises names this as its first constraint, and a canary file is its proof.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The agent reads the specification folder export | Passes |
| The agent calls the product's public API from its OpenAPI contract in the specifications | Passes |
| The agent opens the product's repository, a build file or a database schema | Fails: denied by the runner and the tool's deny rules |
| A graphical agent opens the browser's developer tools or the page source | Fails: forbidden by its protocol, a finding that cites code is refused by triage |
| The specification export holds a source-code file | Fails: the run is refused as `aborted-isolation` |
| A planted canary string is found in a run output | Fails: isolation incident |
| A bug report describes behaviour and quotes the specification | Passes |
| A bug report guesses at the implementation | Fails: refused |

## 📍 Applies to

- [📝 UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
- [🗃️ E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md), [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md), [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

## 🚧 Exceptions

None for the fleet. A project may choose to put the fleet's configuration beside the code (as the design does for its own monorepo), and then the checkout and the deny rules, not the credentials, are the control ([BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).

## 🎛️ Configurable

No. A project may widen what the specifications include (for example its API contract) by what it puts in the specification folder. It cannot let the fleet read the code.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F8-02 Verdicts come from deterministic scripts](br-f8-02-verdicts-come-from-deterministic-scripts.md)
