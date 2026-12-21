<p align="center">
  <h1 align="center">🕵️ <code>qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Status: personas and scenario compiler built" src="https://img.shields.io/badge/status-personas%20and%20scenario%20compiler%20built-yellow">
  <img alt="Phase P8" src="https://img.shields.io/badge/roadmap-P8-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The QA module</b> will run a <b>fleet of AI personas</b> against a running copy of a product, <b>black box</b>, and
  report only the bugs that a <b>script reproduces</b> and that <b>cite the specification</b> they contradict.
  <b>Its contracts, its personas and its scenario compiler are built</b>: the seven <b>JSON Schema</b> files, their
  examples and the models that read them, the <b>personas</b> drawn from the specifications by a <b>read-only
  agent</b>, and the compiler that turns a release's delta into scenarios, each citing its specification.
  The runner, the verdicts and the reports are still to come.
</p>

> [!NOTE]
> **Status: contracts, personas and scenario compiler built, the rest to come, in phase [P8](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md).**
> T8.01 built the [`contract/`](contract/contract.py) package and the models of
> [`model/module/qa/`](../../model/module/qa/enums.py). T8.02 built the [`persona/`](persona/flow.py) package and the
> `hscaffold qa personas` command, which draws the personas. T8.03 built the scenario compiler of
> [`scenario/`](scenario/). The tickets T8.04 to T8.07 build the rest, in the sprints S21 and S22. The
> `hscaffold qa scenarios` command, the `qa.*` keys of `harness.yaml`, the script writer and its lint, and the
> `candidate` status are not built yet. The test-environment contract below is documentation only: nothing calls it
> before T8.04.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧬 How the personas are drawn](#-how-the-personas-are-drawn)
- [📜 The contracts](#-the-contracts)
- [🧩 The scenario compiler](#-the-scenario-compiler)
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

T8.01 and T8.03 are built: the contracts of the fleet, which every other ticket of the module reads and writes, and
the scenario compiler, which plans the scenarios of a release. The planned paths
are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Place under `src/hscaffold/` | Status | Specification |
| --- | --- | --- | --- | --- |
| T8.01 | The contracts of the fleet as JSON Schema files, examples and models: persona, scenario, verdict, bug report, release manifest, release event, release verdict | `module/qa/contract/`, `model/module/qa/`, `tests/contract/qa/` | Built, its tests to come | [E-F8-01 to E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md) and the roadmap row |
| T8.02 | The personas, drawn from the specifications by a read-only agent started through an AI tool adapter | `module/qa/persona/`, `command/qa/personas.py` | Built | [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| T8.03 | The scenarios of a release: what the manifest declares delivered must work, the rest is "not yet delivered" and never a bug | `module/qa/scenario/` | Built, its tests and the command to come | [UC-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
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
2. **Personas and scenarios.** A read-only agent reads the specifications, and the compiler, built by T8.03, turns the
   delta of two release manifests into scenarios, each citing its specification ([details](#-the-scenario-compiler)).
3. **Run.** The runner starts the scenarios in isolation and hands the product only to the persona agents.
4. **Verdict.** Scripts run on a fresh restore of the test environment decide, and a failure is re-run before it counts.
5. **Report and replay.** The report counts coverage, findings and cost by stage and model, files each bug through the
   adapter, and names the command that replays it.

## 🧬 How the personas are drawn

`hscaffold qa personas` ([UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
draws the personas of the product from its specifications, and never from its code
([BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
Each persona is a record of [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md),
and each one cites the specification IDs it comes from, never an ID it has not read
([BR-F4-04](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
The agent is started through an AI tool adapter ([REQ-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)),
as [D14](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md) builds the fleet with the harness.

```mermaid
flowchart TD
    cmd[hscaffold qa personas] --> off{modules.qa on?}
    off -- no --> refused[SEPersonaModuleOff, exit 1]
    off -- yes --> ids[SpecBundle: IDs and checksum of docs/specs]
    ids --> same{index.yaml has the same checksum, and personas exist?}
    same -- yes --> keep[Print the table, write nothing, exit 0]
    same -- no --> export[Export the specifications to a temporary folder]
    export --> agent[PersonaAgent: read-only headless run, one retry]
    agent -- invalid twice --> invalid[agent-output-invalid]
    agent -- valid --> roster[PersonaRoster: validate, refuse, merge with the previous records]
    roster --> dry{--dry-run?}
    dry -- yes --> print[Print the table and the refusals, write nothing]
    dry -- no --> store[PersonaStore: write the changed files and index.yaml]
    store --> print2[Print the table and the refusals]
```

1. **The module is on.** `PersonaFlow` reads `harness.yaml`, and refuses with `SEPersonaModuleOff` when `modules.qa` is
   false, so the command names the line to add. Nothing is read or written before that check.
2. **The specifications are indexed.** [`SpecBundle`](persona/bundle/bundle.py) lists the IDs of `docs/specs/` and
   computes their SHA-256 checksum over the files of the bundle. The IDs are the only input the roster checks citations
   against, and the checksum is what the index records.
3. **The unchanged path.** When `index.yaml` holds the same checksum and at least one persona is on disk, the command
   prints the current table and exits with `0` without drawing, without writing and without starting an agent.
4. **The export.** `SpecBundle.export` copies the specifications to a temporary folder outside the project, so the agent
   reads a copy, and that folder is removed afterwards.
5. **The read-only agent.** [`PersonaAgent`](persona/agent/agent.py) runs the adapter's headless mode with the read and
   search tools only. Its answer is one YAML mapping: a `personas` list, and a `denied` list of the reads the tool refused.
   Every denied read is logged at `WARNING`. Neither the prompt nor the answer is logged or quoted.
6. **One retry.** An answer that is not YAML, has no `personas` list, has a `denied` key that is not a list of strings,
   or comes from a run that did not end `done` is refused, and the agent runs once more with the refusal in its prompt.
   After the second refusal the agent raises `SEPersonaOutputInvalid` with the report `agent-output-invalid`, and the
   command writes nothing.
7. **The roster.** [`PersonaRoster`](persona/roster/roster.py) refuses each record that is not a mapping, that fails the
   [`QaPersona`](../../model/module/qa/persona/persona.py) model, or whose ID is already drawn. Each refusal names the
   persona and is logged at `WARNING`, and the other records are kept.
8. **Stable IDs.** A drawn persona that has the same name as a record on disk keeps that record's ID. A new one is a
   draft. A record already on disk and not drawn again is kept as `retired`, and is listed as retired only the first time.
   A persona that was `approved` stays `approved` when it is drawn again; every other drawn record is a `draft`.
9. **The dry run.** `--dry-run` prints the table, the added and retired IDs and the refusals, and writes nothing.
10. **The write.** [`PersonaStore`](persona/store/store.py) writes each `qa/personas/<id>.yaml` and `index.yaml` as
    UTF-8 bytes, so the same records give the same files on every system. A file whose bytes are unchanged is not
    rewritten. The index holds the checksum and the sorted IDs ([`PersonaInventory`](../../model/module/qa/persona/inventory/inventory.py)).
11. **The table.** [`PersonaTable`](persona/table/table.py) prints each persona with its specification counts.

### Exit codes

| Code | When |
| --- | --- |
| `0` | The personas are written or unchanged, or the dry run ends, with every record accepted |
| `1` | The module is off, or a record was refused |
| `2` | A missing or invalid `harness.yaml`, or a usage error |

### Proposed, not yet settled

The following are Proposed in this page and not yet fixed by the specifications:

- the command name `hscaffold qa personas`, in the roadmap row of T8.02;
- the configuration key `qa.personas-dir`, which defaults to `qa/personas`; the code uses this folder as a constant
  for now, and it is not read from `harness.yaml`;
- the index file `index.yaml` beside the persona records;
- the report `agent-output-invalid`, given when the agent gives no valid answer after its retry.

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

## 🧩 The scenario compiler

`ScenarioCompileRun` in [`scenario/run/run.py`](scenario/run/run.py) compiles the scenarios of one release, as
[UC-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
describes. [`ScenarioCompileRunFactory`](scenario/run/factory/factory.py) builds it, and it is an `AsyncRunnable`
of [`core/runnable/`](../../core/runnable/README.md), so it is initialised, run and closed like every job.

### Its inputs

| Input | Read by | Role |
| --- | --- | --- |
| The specifications of the release | [`SpecSource`](scenario/source/source.py) | The known IDs, and the text of each item of the delta |
| The release manifest, and the previous one | `ReleaseManifest` through the contract | The items the build delivers, and those it lists as later |
| The previous specifications | `SpecSource` | Tells which delivered items changed text |
| The personas | [`ScenarioPersonas`](scenario/persona/persona.py) | The personas that cite an item, offered to its agent |
| The accepted scenarios of the previous release | [`ScenarioStore`](scenario/store/store.py) | Kept as they are, when their items did not change |

### How a compilation runs

1. **Initialise.** The run reads the manifests and the personas, and computes the delta with
   [`ReleaseDeltaBuilder`](scenario/delta/delta.py). An item is *added* when a manifest delivers it and the previous one did
   not, *changed* when its text differs, and *unchanged* otherwise. An item the manifest lists as later is *not yet
   delivered*: it gets no scenario and is never a bug. Windows line endings are normalised before the comparison.
2. **One agent per item.** Each item of the delta is asked of a [`ScenarioCompilerAgent`](scenario/agent/agent.py). The
   agent gets no tool, and it sees only the item's text and the personas that cite it (BR-F8-01). Agents run in parallel,
   at most `max_agents` at once, and the output is ordered by ID.
3. **Positive and negative scenarios.** The answer lists rules. For each rule, sorted, the run writes a positive scenario
   and, where the rule forbids something, a negative one. Every scenario starts as `draft`, its engine fields are set by
   the run, and its script is dropped, as the script writer is not built yet.
4. **Check.** Each scenario goes through [`ScenarioCheck`](scenario/check/check.py) and the contract of
   [`QaScenario`](../../model/module/qa/scenario/scenario.py). It is refused when the contract refuses it, when its clock
   is missing, when its persona is unknown, or when the item it was written for is not among its `spec-refs` (BR-F8-03).
5. **Retry.** A refused answer is asked again, up to `RETRIES` times (two), so an item is asked at most three times. An
   item whose answers are all refused is **compile-failed**, and no scenario of it is written.
6. **Ambiguity.** When the agent cannot settle the expected result, its answer carries an ambiguity instead of a guess
   (BR-F4-04). Its scenarios are written as `draft`, each carrying the question, and the run records a finding of kind
   `ambiguity` for the product owner.
7. **Write.** The valid scenarios are sorted by ID and written by the store, one file per scenario, in the
   `<release>/<id>.yaml` layout of [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).
8. **Limit.** The result is a `ScenarioCompilation`: the items attempted, the scenarios written, the scenarios kept, the
   items failed, the not-yet-delivered items and the findings. When the compile-failed share is above
   `FAILURE_LIMIT_PCT`, which is 20 per cent, the run raises `SEScenarioCompileFailed` and the command must run again.

**Byte-identical output.** The store dumps each scenario as UTF-8 YAML with LF line ends, sorted keys, and sorted
`fixtures`, `rule-refs` and `spec-refs` lists. It leaves a file with the same bytes untouched, so compiling twice from the
same inputs writes the same files.

### Example

This snippet runs the compile of one release from Python. It assumes a validated `HarnessConfig` in `config`, and the
folders of a sample project:

```python
import asyncio
from pathlib import Path

from hscaffold.module.qa.scenario.run.factory.factory import ScenarioCompileRunFactory

factory = ScenarioCompileRunFactory(
    config,
    Path("docs/specs"),
    Path("qa/manifests/1.4.yaml"),
    Path("qa/personas"),
    Path("qa/scenarios"),
    previous_manifest=Path("qa/manifests/1.3.yaml"),
    previous_spec_folder=Path("qa/specs/1.3"),
)


async def compile_release() -> None:
    run = factory.create()
    await run.initialize()
    try:
        await run.run()
    finally:
        await run.close()
    print(run.compilation.failure_pct, run.compilation.written)


asyncio.run(compile_release())
```

The run raises `SEScenarioCompileFailed` when the compile-failed share is above the limit, and the `finally` still closes
it.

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

The most connected nodes are `FleetContract`, the class that reads each contract, then `ScenarioCompileRun`, the run
that compiles a release, `PersonaFlow`, which runs `hscaffold qa personas`, `SpecBundle`, which indexes and hashes the
specifications, `PersonaRoster` and `PersonaStore`, which validate and write the personas, and `ScenarioCompilerAgent`,
the agent of one item. `SEScenarioError` is the base of the compiler's refusals, and `SEPersonaError` the base of the
persona refusals. The graph is drawn from the code without the tests, and is redrawn with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/qa`.

## 📁 Structure

```text
qa/
├── .graphify/       # The graph of this folder, drawn from its code
├── contract/        # The seven contracts: contract.py reads them
│   ├── example/     # One example per contract, valid against its schema
│   └── schema/      # One JSON Schema per contract
├── exception/       # SEQaError and its refusals, qa_errors.py
├── persona/         # The personas drawn from the specifications (T8.02)
│   ├── agent/       # PersonaAgent: the read-only headless run, its retry and its denied reads
│   ├── bundle/      # SpecBundle: the IDs, the checksum and the export of docs/specs
│   ├── exception/   # SEPersona errors: the module off, the missing specifications, the invalid output
│   ├── roster/      # PersonaRoster: the validation, the refusals and the stable IDs
│   ├── store/       # PersonaStore: the byte-identical writes of the records and index.yaml
│   ├── table/       # PersonaTable: the plain table of the personas
│   └── flow.py      # PersonaFlow: the whole run of hscaffold qa personas
├── README.md        # This page
├── scenario/        # The scenario compiler of T8.03
│   ├── agent/       # ScenarioCompilerAgent: one agent with no tool per item
│   ├── check/       # ScenarioCheck: the checks of each scenario
│   ├── delta/       # ReleaseDeltaBuilder: added, changed, unchanged, not yet delivered
│   ├── exception/   # SEScenarioError and its refusals, scenario_errors.py
│   ├── persona/     # ScenarioPersonas: the personas that cite an item
│   ├── run/         # ScenarioCompileRun and its factory
│   ├── source/      # SpecSource: the items and their texts
│   └── store/       # ScenarioStore: the scenario files, byte-identical
└── __init__.py      # The package, with no code of its own
```

## 📖 Related documentation

- [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) and
  [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md): the draw of the personas, and the record of a persona.
- [BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and
  [BR-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): the fleet never sees the code,
  and every bug cites the specification it contradicts.
- [BR-F4-04](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): nothing is invented.
- [REQ-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md):
  one interface for every AI coding tool.
- [D14](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md): the QA fleet module built with the harness.

- [P8, QA persona fleet](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) and
  [F8, QA persona fleet](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md).
- [D14, the QA fleet module built with the harness](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).
- [The modules](../README.md), [the orchestrator](../../engine/orchestrator/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).
- [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md),
  [BR-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md):
  the draw of the personas and the citations they carry.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
