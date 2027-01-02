# 🎫 T8.01: Fleet contracts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S21](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21), no fixed dates (sprints are ordering groups): from the specifications to a run in isolation
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet as schemas and models, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay

## 🔭 What it delivers

- The contracts of the fleet as JSON Schema files, examples and models, generalised from the seven of the source project's design (finding, scenario, persona dossier, release manifest, release event, release verdict, feature request): the persona, scenario, verdict and bug report of E-F8-01 to E-F8-04, plus the release manifest, the release event and the release verdict, as the roadmap row says. The persona is [E-F8-01](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md), the scenario [E-F8-02](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md), the verdict [E-F8-03](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and the bug report [E-F8-04](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md); each page says a JSON Schema and an example ship with the module (T8.01).
- The release manifest, which lists the specification IDs a build delivers, as the roadmap row says.
- Models that refuse what each entity page says they refuse: a persona with no existing specification reference, a scenario `then` with no citation, a `pass` when `degraded` is true, a bug without `spec-refs`, `quote` or `script`.
- The test-environment contract the product may expose (reset, snapshots, clock, manifest, job control) as a documented interface, optional per project (Proposed in the roadmap row).
- The code is in `src/hscaffold/module/qa/contract/`, `src/hscaffold/model/qa/` and `tests/contract/qa/`, as the roadmap row says, in the layers of [🗂️ Repository layout](../../specs/03-technical/repository-layout.md).
- Models that follow the six model tests of `AGENT.md`, as [D21](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) states, and [D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) for the models.

## 📚 Features, use cases and business rules

- [🗃️ E-F8-01 QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [🗃️ E-F8-02 Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-03 Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📝 UC-F8-01 Draw the personas from the specifications](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- [📝 UC-F8-02 Plan the scenarios of a release](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
- [📝 UC-F8-04 Judge the results deterministically](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
- [📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [📜 D37 Pydantic models in one models package, in layers, with no class methods](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [📜 D14 The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/qa/` holds the QA persona fleet (F8), `model/` holds the Pydantic models in the same folders as the code that uses them, `tests/` has a `contract/` folder, and `model/` imports only `model/` and `core/exception/` and never logs.

## 🖥️ Screens touched

- ➖ No screen: the ticket delivers schemas, examples and models, and has no front end. The run report screen is T8.06's.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row asks that `pytest tests/contract` passes on the three systems, so the paths in the examples and tests must be right on each system.

## ☑️ Acceptance criteria

1. **Given** every example of the fleet contracts, **when** `pytest tests/contract` runs, **then** each example validates against its JSON Schema and loads into its model, on Windows, macOS and Linux. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
2. **Given** a contract file that breaks its schema, **when** `pytest tests/contract` runs, **then** the test fails. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
3. **Given** a persona with no specification reference, **when** its model loads it, **then** it is refused with the field named. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
4. **Given** a scenario whose `then` has no citation, or a `judge` oracle outside a `ux` scenario, **when** its model loads it, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
5. **Given** a verdict with `degraded` true and the status `pass`, or with no `run-key`, **when** its model loads it, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
6. **Given** a bug report without `spec-refs`, `quote` or `script`, with a quote of more than 25 words, or with a value that looks like a token, a cookie or an authorisation header, **when** its model loads it, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
7. **Given** a release manifest, **when** it is loaded, **then** it lists the specification IDs the build delivers. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md))
8. **Given** each model of the fleet, **when** its tests run, **then** they follow the six model tests of `AGENT.md`, and `tests/convention/` passes on `src/hscaffold/module/qa/` and `src/hscaffold/model/qa/`. ([📜 D21](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [📜 D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md))

## 🚫 Out of scope

- The persona inventory drawn from the specifications, see [T8.02](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The scenario compiler, see [T8.03](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The isolated runner and the test-environment contract's use at run time, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The verdict computation and the triage, see [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The run report, the fingerprint computation and the filing of bugs, see [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).

## 🧐 Assumptions

- The roadmap row names no business rule or use case for this ticket: its acceptance criteria cite BR-F8-03 and the use cases that create or read the entities, as the entity pages say, and take the criteria from the roadmap row's "Done when" and the entity pages' "Format and validation".
- The release manifest, the release event and the feature request have no entity page in F8: only their names and, for the manifest, its content (the specification IDs a build delivers) come from the roadmap row. Their fields are left to the plan and recorded there. The feature request is not delivered here, as the roadmap does not list it among the eight contracts of E-F8-01 to E-F8-04 plus manifest, event and verdict, and P8 builds no feature-request channel.
- The test-environment contract is Proposed and optional per project, so it is delivered as documentation only.
- The entity pages and the roadmap row are Proposed pages waiting for the owner's confirmation; their "(Proposed)" values (paths, skill patience, defaults) are not fixed by this ticket.
- Platforms is linked as a budget because the roadmap row demands the tests pass on the three systems; no measure beyond that is given for this ticket.
