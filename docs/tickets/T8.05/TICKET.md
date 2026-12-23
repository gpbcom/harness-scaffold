# 🎫 T8.05: Deterministic verdicts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S22](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22), no fixed dates (sprints are ordering groups): verdicts, reports and replay
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay

## 🔭 What it delivers

- The script runner and the triage rules: pass or fail comes from scripts run on a fresh restore of the test environment, a failure is re-run before it counts, and a finding an agent made becomes a bug only once a script reproduces it, as [UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) and [BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) state. The code is in `src/hscaffold/module/qa/verdict/`, with its tests in `tests/module/qa/verdict/`.
- A separate triage step, never the agent that ran the test, classifies each failure as bug, usability issue, ambiguity, test defect or not yet delivered, following the decision tree of UC-F8-04. A bug without a specification citation is refused, as [BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) states.
- The per-persona verdicts (usable, usable with workarounds, not usable, not applicable) and the release verdicts (pass, pass with findings, blocked, aborted), computed by the rules of [E-F8-03](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md); a degraded run is never pass.
- The module is placed as [Repository layout](../../specs/03-technical/repository-layout.md) places the QA module.

## 📚 Features, use cases and business rules

- [📝 UC-F8-04 Judge the results deterministically](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
- [📏 BR-F8-02 Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [🗃️ E-F8-03 Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)

## 🏗️ Technical pages it builds on

- [📌 Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the `qa` module sits.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none; [S-F8-01](../../specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md) takes its verdict lines from this step but is built by T8.06.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the same inputs give the same verdicts on two runs.

## ☑️ Acceptance criteria

1. **Given** labelled sample failures, **when** they are triaged, **then** each is classified as the design's decision tree says. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
2. **Given** the same inputs, **when** the judging runs twice, **then** the verdicts are identical. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
3. **Given** a finding from an agent with no reproducing script, **when** it is judged, **then** it is a usability candidate and never a bug. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
4. **Given** a bug answer with no specification line, **when** it is checked, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
5. **Given** a script that fails three times out of three on fresh restores, **when** it is judged, **then** it is a real failure sent to triage. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
6. **Given** a degraded run, **when** its status is computed, **then** it is never pass. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
7. **Given** an open critical bug on a delivered item, **when** the release status is computed, **then** it is blocked. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))

## 🚫 Out of scope

- The run report and the filing of bugs through the project-management adapter, see [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The replay of a reported bug, see [T8.07](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The isolated runner that produces the results judged here, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).

## 🧐 Assumptions

- The names `qa.retries` (default 2) and `qa.quarantine-after` (default flaky twice in five runs) and the command `hscaffold qa judge` are Proposed in the specifications. The roadmap row builds no command, so none is built here; the defaults are used as written.
- The roadmap row lists only `module/qa/verdict/` and its tests; the models of E-F8-03 and E-F8-04 are built by [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) and used as they are.
- The triage agent is started through the AI coding tool adapter and is stood in for by a fixed fake in the tests; no real agent is called.
- The verdict rules of E-F8-03 are Proposed defaults from the design and are applied as written.
- No design page of `docs/technical/` describes the QA module; the repository layout page is the closest one.
