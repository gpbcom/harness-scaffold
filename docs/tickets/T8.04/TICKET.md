# 🎫 T8.04: Isolated runner

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S21](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21), no fixed dates: from the specifications to a run in isolation.
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay.

## 🔭 What it delivers

- The runner that executes a release's scenarios in isolation: an ephemeral, non-root container, as [UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md).
- The specifications handed in as a read-only export checked by checksum, and the product known only by its image digest and its public address, as [BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).
- An egress allowlist, a canary file in the code that no output may contain, and deny rules for the AI coding tool, as [BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- A run identified by the hash of its inputs, so the same inputs make the same run and a second delivery of one event does nothing.
- The runner image and the allowlist file beside the module (Proposed in the roadmap).
- A run labelled degraded, which cannot pass, when the product has no test-environment contract.
- `hscaffold qa doctor` (command name proposed in the roadmap), which proves one allowed host reachable, one other host refused, and the canary found in no output.
- The code lives in `src/hscaffold/module/qa/runner/` and `src/hscaffold/command/qa/doctor.py`, with its tests in `tests/e2e/qa/runner/`, as [Repository layout](../../specs/03-technical/repository-layout.md#tree).

## 📚 Features, use cases and business rules

- [📝 UC-F8-03: Run the fleet against a test environment](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)
- [📏 BR-F8-01: The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-04: The fleet runs isolated](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [🗃️ E-F8-03: Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-02: Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-01: QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📜 D14: The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [📜 D21: Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `qa/` is the module of the QA persona fleet (F8), where the runner package sits.

## 🖥️ Screens touched

- ➖ No screen: the run ends on the run report of T8.06, and `hscaffold qa doctor` prints a plain result (UC-F8-03, "Terminal screens", linked above).

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the same inputs give the same run key, and a second delivery of one event does nothing.

## ☑️ Acceptance criteria

1. **Given** a runner with an allowlist, **when** `hscaffold qa doctor` runs, **then** one allowed host is reachable and one other host is refused and logged. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
2. **Given** a sample code folder with a planted canary, **when** a run ends, **then** the canary is found in no output of the run. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
3. **Given** a canary found in an output, **when** the outputs are scanned, **then** the run aborts as `aborted-isolation` and nothing is filed. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
4. **Given** a sample specification bundle that holds a source-code file, **when** the export is built, **then** it is refused as `aborted-isolation`. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
5. **Given** a specification export whose checksum differs from the recorded one, **when** the run starts, **then** it is refused as `aborted-isolation`. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
6. **Given** the same release, build, specification export, fleet version and seed, **when** the same event is delivered twice, **then** one run is produced. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
7. **Given** a new build of the same release, **when** a run is requested, **then** it has a new run key and is a full run. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
8. **Given** a product with no test-environment contract, **when** a run completes, **then** it is labelled degraded and its release verdict is never pass. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
9. **Given** a runner, **when** it starts, **then** it is ephemeral and non-root and holds no credential for the code's repository or registry. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
10. **Given** the container runtime is missing, **when** a run starts, **then** the command stops and names the runtime to install. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))

## 🚫 Out of scope

- The fleet contracts and models, see [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The personas and the scenarios, see [T8.02](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) and [T8.03](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- Deterministic verdicts and triage, see [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- Reports and bugs filed through the adapter, see [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The replay of a bug and its `--local` option, see [T8.07](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).

## 🧐 Assumptions

- The command names `hscaffold qa doctor` and `hscaffold qa run`, the `qa.*` configuration keys (`qa.runner.image`, `qa.egress-allowlist`) and the paths are Proposed in the roadmap and UC-F8-03, so the ticket takes them as proposed, not settled.
- The roadmap row places only `doctor.py` in `command/qa/`, so the `qa run` command is not delivered here unless the plan finds it needed.
- The runner is an ephemeral container (Proposed in UC-F8-03), and the runner image and allowlist file live beside the module (Proposed).
- The test-environment contract and the release manifest come from T8.01, and the runner reads them from there.
- Behaviour on Windows, macOS and Linux (UC-F8-03 criterion 7) is checked as far as the project's CI runs them; the ticket adds no host-specific code.
- Cost limits of agent runs wait for open question Q11 and are not applied.
