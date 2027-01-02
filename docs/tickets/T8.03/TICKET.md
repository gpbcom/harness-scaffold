# 🎫 T8.03: Scenarios of a release

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.03](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S21](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21), no fixed dates: from the specifications to a run in isolation.
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay.

## 🔭 What it delivers

- The scenario compiler: from a release manifest and the previous one, the delta of delivered items, as [UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md).
- One scenario per rule the specifications state, positive and negative where a rule forbids, each citing its specification, as [E-F8-02](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).
- An item the manifest does not list is "not yet delivered" and never a bug.
- An ambiguous specification is recorded as a finding of kind ambiguity, never guessed.
- The code lives in `src/hscaffold/module/qa/scenario/`, with its tests in `tests/module/qa/scenario/`, as [Repository layout](../../specs/03-technical/repository-layout.md#tree).

## 📚 Features, use cases and business rules

- [📝 UC-F8-02: Plan the scenarios of a release](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
- [🗃️ E-F8-02: Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-01: QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📏 BR-F8-03: Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📏 BR-F8-01: The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F4-04: Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📜 D14: The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [📜 D21: Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `qa/` is the module of the QA persona fleet (F8), where the scenario package sits.

## 🖥️ Screens touched

- ➖ No screen: the command prints a plain table of scenarios, and the coverage is shown by the run report of T8.06 (UC-F8-02, "Terminal screens").

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the same input and engine version give the same bytes, with sorted lists, so a scenario compiled twice is byte-identical.

## ☑️ Acceptance criteria

1. **Given** two sample release manifests, **when** the scenarios are compiled, **then** they cover exactly the delta and no item the manifest does not list. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
2. **Given** a scenario with a `then` that cites no specification, **when** it is validated, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
3. **Given** the same manifests and specifications, **when** the compiler runs twice, **then** the written scenarios are byte-identical. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
4. **Given** a specification item the manifest does not list, **when** the delta is computed, **then** no scenario is written for it and no bug is raised for it. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
5. **Given** an ambiguous specification, **when** it is compiled, **then** a finding of kind ambiguity is recorded and the scenario stays `draft`, never guessed. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
6. **Given** a rule that forbids an action, **when** it is compiled, **then** a negative scenario exists beside the positive one. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
7. **Given** a compiler agent, **when** it is started, **then** it gets the rule, the specification text and the persona, and nothing from the code. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))

## 🚫 Out of scope

- The personas, see [T8.02](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The contracts and models of the fleet, see [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The isolated run of the scenarios, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- Verdicts, reports and filing of bugs, see [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22) and [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).

## 🧐 Assumptions

- The command name `hscaffold qa scenarios --release <id>`, the `qa.*` configuration keys and the file paths are Proposed in UC-F8-02, so the ticket takes them as proposed, not settled.
- The roadmap row places the code in `src/hscaffold/module/qa/scenario/` and gives no command file for this ticket, so none is delivered here unless the plan finds the proposed command needed.
- The release manifest contract belongs to T8.01 and the compiler reads it from there.
- The 20 per cent compile-failure share (`qa.compile-failure-max-pct`) is Proposed and is kept as a default.
- Cost limits of agent runs wait for open question Q11 and are not applied.
