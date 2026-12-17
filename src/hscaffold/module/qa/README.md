<p align="center">
  <h1 align="center">🕵️ <code>qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Status: to come" src="https://img.shields.io/badge/status-to%20come-lightgrey">
  <img alt="Phase P8" src="https://img.shields.io/badge/roadmap-P8-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The QA module</b> will run a <b>fleet of AI personas</b> against a running copy of a product, <b>black box</b>, and
  report only the bugs that a <b>script reproduces</b> and that <b>cite the specification</b> they contradict.
  <b>It is not built yet</b>: this folder holds its package file only.
</p>

> [!NOTE]
> **Status: to come, in phase [P8](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md).** The
> tickets T8.01 to T8.07 build it, in the sprints S21 and S22. No `qa` command exists in the
> [command line](../../command/README.md). Everything below the overview describes what the specifications and the
> roadmap say, not what the code does.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`qa/` is one of the eight [modules](../README.md), the feature of
[F8 QA persona fleet](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md), built with the harness under
[D14](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md). It is a generic version of the
fleet SimpleERP designed, made product-neutral. It will sit in the `module/` layer: it may use
[`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md), [`core/`](../../core/README.md) and
[`model/`](../../model/README.md), and only [`command/`](../../command/README.md) will call it.

### What the roadmap will deliver

The planned paths are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T8.01 | The contracts of the fleet as JSON Schema files, examples and models: finding, scenario, persona dossier, release manifest, release event, release verdict, feature request | `module/qa/contract/`, `model/qa/`, `tests/contract/qa/` | [E-F8-01 to E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md) |
| T8.02 | The personas, drawn from the specifications by a read-only agent started through an AI tool adapter | `module/qa/persona/`, `command/qa/personas.py` | [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| T8.03 | The scenarios of a release: what the manifest declares delivered must work, the rest is "not yet delivered" and never a bug | `module/qa/scenario/` | [UC-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| T8.04 | The isolated runner: an ephemeral non-root container, the specifications handed in read-only and checked by checksum, an allowlisted network | `module/qa/runner/`, `command/qa/doctor.py`, `tests/e2e/qa/runner/` | [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) |
| T8.05 | The verdicts: pass or fail from scripts on a fresh restore, a failure re-run before it counts, an agent's finding a bug only once a script reproduces it | `module/qa/verdict/` | [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md), [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) |
| T8.06 | The run report, and each bug and usability issue filed through the project-management adapter, or a file sink when there is none | `module/qa/report/`, `module/qa/bug/` | [UC-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [S-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md), [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), [BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) |
| T8.07 | The replay of a bug from its fingerprint or its filed item, with the command named in its report | `module/qa/replay/`, `command/qa/replay.py`, `tests/e2e/qa/replay/` | [UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) |

The test folders named in the table, `tests/contract/qa/` (T8.01), `tests/e2e/qa/runner/` (T8.04) and `tests/e2e/qa/replay/` (T8.07), are planned by their tickets and do not exist yet.

The whole run is [FL-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md).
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

Nothing runs yet. The flow of FL-F8-01 is:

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
    con[Contracts, T8.01] -. validate every record .-> per
    con -.-> sce
    con -.-> ver
```

1. **Contracts.** Every record the fleet exchanges is a JSON Schema file with a model, so a malformed one is refused.
2. **Personas and scenarios.** A read-only agent reads the specifications, and the compiler turns the delta of two release
   manifests into scenarios, each citing its specification.
3. **Run.** The runner starts the scenarios in isolation and hands the product only to the persona agents.
4. **Verdict.** Scripts run on a fresh restore of the test environment decide, and a failure is re-run before it counts.
5. **Report and replay.** The report counts coverage, findings and cost by stage and model, files each bug through the
   adapter, and names the command that replays it.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph is empty: this folder holds only its empty package file, so graphify finds no class to draw.

## 📁 Structure

```text
qa/
├── .graphify/       # The graph of this folder, which holds one node: the package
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
