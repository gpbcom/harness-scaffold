<p align="center">
  <h1 align="center">🕵️ <code>qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Status: contracts built" src="https://img.shields.io/badge/status-contracts%20built-yellow">
  <img alt="Phase P8" src="https://img.shields.io/badge/roadmap-P8-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The QA module</b> will run a <b>fleet of AI personas</b> against a running copy of a product, <b>black box</b>, and
  report only the bugs that a <b>script reproduces</b> and that <b>cite the specification</b> they contradict.
  <b>Its contracts are built</b>: the seven <b>JSON Schema</b> files, their examples and the models that read them.
  The runner, the verdicts and the reports are still to come.
</p>

> [!NOTE]
> **Status: contracts built, the rest to come, in phase [P8](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md).**
> T8.01 built the [`contract/`](contract/contract.py) package and the models of
> [`model/module/qa/`](../../model/module/qa/enums.py). The tickets T8.02 to T8.07 build the rest, in the sprints S21 and
> S22. No `qa` command exists in the [command line](../../command/README.md). The test-environment contract below is
> documentation only: nothing calls it before T8.04.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [📜 The contracts](#-the-contracts)
- [🧪 The test-environment contract](#-the-test-environment-contract)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`qa/` is one of the eight [modules](../README.md), the feature of
[F8 QA persona fleet](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md), built with the harness under
[D14](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md). It is a generic version of the
fleet SimpleERP designed, made product-neutral. It sits in the `module/` layer: it may use
[`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md), [`core/`](../../core/README.md) and
[`model/`](../../model/README.md), and only [`command/`](../../command/README.md) will call it.

### What is built, and what the roadmap will deliver

T8.01 is built: the contracts of the fleet, which every other ticket of the module reads and writes. The planned paths
are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Place under `src/hscaffold/` | Status | Specification |
| --- | --- | --- | --- | --- |
| T8.01 | The contracts of the fleet as JSON Schema files, examples and models: persona, scenario, verdict, bug report, release manifest, release event, release verdict | `module/qa/contract/`, `model/module/qa/`, `tests/contract/qa/` | Built, its tests to come | [E-F8-01 to E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md) and the roadmap row |
| T8.02 | The personas, drawn from the specifications by a read-only agent started through an AI tool adapter | `module/qa/persona/`, `command/qa/personas.py` | To come | [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| T8.03 | The scenarios of a release: what the manifest declares delivered must work, the rest is "not yet delivered" and never a bug | `module/qa/scenario/` | To come | [UC-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| T8.04 | The isolated runner: an ephemeral non-root container, the specifications handed in read-only and checked by checksum, an allowlisted network | `module/qa/runner/`, `command/qa/doctor.py`, `tests/e2e/qa/runner/` | To come | [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) |
| T8.05 | The verdicts: pass or fail from scripts on a fresh restore, a failure re-run before it counts, an agent's finding a bug only once a script reproduces it | `module/qa/verdict/` | To come | [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md), [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) |
| T8.06 | The run report, and each bug and usability issue filed through the project-management adapter, or a file sink when there is none | `module/qa/report/`, `module/qa/bug/` | To come | [UC-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [S-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md), [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), [BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) |
| T8.07 | The replay of a bug from its fingerprint or its filed item, with the command named in its report | `module/qa/replay/`, `command/qa/replay.py`, `tests/e2e/qa/replay/` | To come | [UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) |

The test folders named in the table, `tests/contract/qa/` (T8.01), `tests/e2e/qa/runner/` (T8.04) and
`tests/e2e/qa/replay/` (T8.07), are planned by their tickets. The whole run is
[FL-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md).
Persona research on the web and feature-request channels are not part of P8. SimpleERP's own use of the fleet is left to
[P10](../../../../docs/specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md).

### What it will lean on, built today

- `AgentRun` and `AgentRunRequestBuilder` of [`engine/orchestrator/run/agent/`](../../engine/orchestrator/README.md) start an
  agent through an AI tool adapter's headless mode, with a prompt on its standard input.
- `ProjectToolAdapter.file_issue` of [`adapter/pm/tool.py`](../../extension/adapter/pm/tool.py) files a bug, one with the same
  fingerprint being returned and not created again, and the "no tool" adapter answers as a no-op. A file sink for the "no
  tool" case is still to come.
- `TicketAgent` of [`module/ticket/agent/`](../ticket/README.md) shows how a module asks one agent for a structured answer.

## 💼 Business logic

| Rule | Why it matters | Source |
| --- | --- | --- |
| The fleet never sees the code | A tester that read the code would test what the code does, not what was promised | [BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) |
| Verdicts come from deterministic scripts | A bug is a fact that can be replayed, not an agent's opinion | [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) |
| Every bug cites the specification it contradicts | A maintainer can tell a bug from a wish | [BR-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) |
| The fleet runs isolated | An agent testing a product cannot reach the code, the secrets or the network it should not | [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) |
| Bugs are filed through the project-management adapter | They land on the team's own board, whatever the tool | [BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) |
| Tokens and cookies are redacted from every report | A QA report is safe to share ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/README.md)) | [P8](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) |

## ⚙️ How it works

The contracts are built; the other steps are to come. The flow of FL-F8-01 is:

```mermaid
flowchart LR
    spec[Specifications] --> per[Personas, T8.02]
    man[Release manifest and the previous one] --> sce[Scenarios, T8.03]
    per --> sce
    sce --> run[Isolated runner, T8.04]
    run --> ver[Deterministic verdicts, T8.05]
    ver --> rep[Report and filed bugs, T8.06]
    rep --> pm[ProjectToolAdapter.file_issue]
    rep --> rpl[Replay, T8.07]
    con[Contracts, T8.01, built] -. validate every record .-> per
    con -.-> sce
    con -.-> ver
```

1. **Contracts.** Every record the fleet exchanges is a JSON Schema file with a model, so a malformed one is refused.
   [`FleetContract`](contract/contract.py) reads the schema, the example and the data of each contract, as described below.
2. **Personas and scenarios.** A read-only agent reads the specifications, and the compiler turns the delta of two release
   manifests into scenarios, each citing its specification.
3. **Run.** The runner starts the scenarios in isolation and hands the product only to the persona agents.
4. **Verdict.** Scripts run on a fresh restore of the test environment decide, and a failure is re-run before it counts.
5. **Report and replay.** The report counts coverage, findings and cost by stage and model, files each bug through the
   adapter, and names the command that replays it.

## 📜 The contracts

`FleetContract` in [`contract/contract.py`](contract/contract.py) holds one contract by its `ContractName`
([`model/module/qa/enums.py`](../../model/module/qa/enums.py)). Each of the seven has the same four parts:

| Contract | Model | Schema and example | Project file | Specification |
| --- | --- | --- | --- | --- |
| `persona` | [`QaPersona`](../../model/module/qa/persona/persona.py) | [schema](contract/schema/persona.json), [example](contract/example/persona.json) | `<qa.personas-dir>/<id>.yaml`, YAML (Proposed) | [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| `scenario` | [`QaScenario`](../../model/module/qa/scenario/scenario.py) | [schema](contract/schema/scenario.json), [example](contract/example/scenario.json) | `<qa.scenarios-dir>/<release>/<id>.yaml`, YAML (Proposed) | [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| `verdict` | [`RunVerdict`](../../model/module/qa/verdict/verdict.py) | [schema](contract/schema/verdict.json), [example](contract/example/verdict.json) | `<qa.runs-dir>/<run-id>/verdicts.json`, JSON (Proposed) | [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) |
| `bug-report` | [`BugReport`](../../model/module/qa/bug/bug.py) | [schema](contract/schema/bug-report.json), [example](contract/example/bug-report.json) | `<qa.ledger-dir>/<fingerprint>.json`, JSON (Proposed) | [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) |
| `release-manifest` | [`ReleaseManifest`](../../model/module/qa/release/manifest/manifest.py) | [schema](contract/schema/release-manifest.json), [example](contract/example/release-manifest.json) | Not set by the specifications | Roadmap row [T8.01](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) |
| `release-event` | [`ReleaseEvent`](../../model/module/qa/release/event/event.py) | [schema](contract/schema/release-event.json), [example](contract/example/release-event.json) | Not set by the specifications | Roadmap row T8.01 |
| `release-verdict` | [`ReleaseVerdict`](../../model/module/qa/release/verdict/verdict.py) | [schema](contract/schema/release-verdict.json), [example](contract/example/release-verdict.json) | Not set by the specifications | Roadmap row T8.01 |

The schemas and examples are JSON, and a contract's file is read as JSON when its suffix is `.json` and as YAML
otherwise. Every example validates against its schema and loads into its model.

### How a file is read and refused

1. `FleetContract.read(path, known_ids)` reads the file as UTF-8. A file that is missing, cannot be read or does not parse
   is refused with `SEQaContractUnreadable`, which names the file and the reason.
2. `FleetContract.load(data, source, known_ids)` validates the data with the model of the contract. A refused value raises
   `SEQaContractInvalid` with one entry per refused field, written as its location and its message, such as
   `delivers.0: ...`. The input value is never quoted.
3. When `known_ids` is given, every field that names a specification ID (`spec-refs`, `delivers`, `later`) is checked
   against it. An unknown ID is refused by the model, so a persona that cites a missing specification never loads.
   Without `known_ids`, the IDs are not checked.

### Example

This snippet runs from the repository root with `PYTHONPATH=src`. It loads the example manifest, then shows the known-IDs
check refusing it when one of its delivered IDs is missing:

```python
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract

contract = FleetContract(ContractName.RELEASE_MANIFEST)
manifest = contract.load(contract.example(), "example", known_ids=["UC-A1-04", "UC-A1-05"])
print(manifest.release, manifest.delivers)  # 1.4 ['UC-A1-04']

try:
    contract.load(contract.example(), "example", known_ids=["UC-A1-05"])
except Exception as error:  # the refused manifest raises SEQaContractInvalid
    print(type(error).__name__)  # SEQaContractInvalid
```

The refusals are the errors of [`exception/qa_errors.py`](exception/qa_errors.py): `SEQaError` is their base class.

## 🧪 The test-environment contract

> **Status: Proposed, optional per project, documentation only.** The product may expose this interface to the fleet. It
> is not required, and nothing calls it before T8.04 builds the runner. The transport (an address, a port, a path or a
> command) is not set here: the specifications give none, and T8.04 settles it.

A product that exposes the contract lets the fleet put its test environment in a known state, control its clock, and read
which release it runs. The roadmap names five operations:

| Operation | Does | Given | Answers | Who may call it |
| --- | --- | --- | --- | --- |
| Reset | Puts the environment in its starting state, with a fresh data set | The starting state the engine chose for the run | Done, or the reason it failed | The engine only |
| Snapshots | Creates a named snapshot of the environment, or restores one | The snapshot's name, and the action | The snapshot's name, or the restored state | The engine only: a persona agent never creates or restores one ([UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)) |
| Clock | Sets the product's test clock, as the `clock` of a scenario | A date and time with its offset, such as `2027-03-02T09:30:00+01:00` ([E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)) | The clock now set | The engine only |
| Manifest | Tells which release and build the environment runs | Nothing | A [release manifest](contract/schema/release-manifest.json), read by the fleet to decide the delta | The engine, and the fleet read it |
| Job control | Starts, waits for and stops the product's background jobs, so a run controls them | The job's name and the action | The job's state | The engine only |

The engine, and not a persona agent, is the only caller of the operations that change state, as
[UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)
requires. The "who" column of the reset, clock and job control rows follows that rule, and is the conservative reading
of the roadmap row (an assumption, to be checked by T8.04).

### What a run loses without the contract

A product with no test-environment contract still runs, but in degraded mode, as
[UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)
and [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) state:

- **No upgrade test**: the fleet cannot restore a previous state and check the upgrade from it.
- **No clock control**: a scenario's `clock` cannot be set, so a time-dependent rule is not tested at its date.
- **A fresh data set per run**: each run starts from new data, not from a state the engine chose.
- **Labelled degraded**: the verdict carries `degraded: true`, and the status is never `pass`
  ([E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)).

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The most connected nodes are `FleetContract`, the class that reads each contract, then the fields of the release manifest
(`delivers`, `later`, `release`, `build`, `manifest`, `target`) and `SEQaError`, the base of the refusals. The graph is
drawn from the code without the tests, and is redrawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/qa`.

## 📁 Structure

```text
qa/
├── .graphify/       # The graph of this folder, drawn from its code
├── contract/        # The seven contracts: contract.py reads them
│   ├── example/     # One example per contract, valid against its schema
│   └── schema/      # One JSON Schema per contract
├── exception/       # SEQaError and its refusals, qa_errors.py
├── README.md        # This page
└── __init__.py      # The package, with no code of its own
```

## 📖 Related documentation

- [P8, QA persona fleet](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) and
  [F8, QA persona fleet](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md).
- [D14, the QA fleet module built with the harness](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).
- [The modules](../README.md), [the orchestrator](../../engine/orchestrator/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
