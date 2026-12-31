<p align="center">
  <h1 align="center">🕵️ <code>qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Status: personas, scenario compiler, runner and verdicts built" src="https://img.shields.io/badge/status-personas%2C%20scenario%20compiler%2C%20runner%20and%20verdicts%20built-yellow">
  <img alt="Phase P8" src="https://img.shields.io/badge/roadmap-P8-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The QA module</b> will run a <b>fleet of AI personas</b> against a running copy of a product, <b>black box</b>, and
  report only the bugs that a <b>script reproduces</b> and that <b>cite the specification</b> they contradict.
  <b>Its contracts, its personas, its scenario compiler and its isolated runner are built</b>: the seven <b>JSON
  Schema</b> files, their examples and the models that read them, the <b>personas</b> drawn from the specifications by a
  <b>read-only agent</b>, the compiler that turns a release's delta into scenarios, each citing its specification, and
  the <b>ephemeral container</b> that runs the fleet with <b>no code</b>, a <b>checked specification export</b> and an
  <b>allowlisted network</b>, and the <b>verdicts</b> that judge a run from scripts. The run report and the bug filing are built too, and the replay of a reported bug is built too (T8.07).
</p>

> [!NOTE]
> **Status: contracts, personas, scenario compiler the isolated runner and the verdicts built, the rest to come, in phase [P8](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md).**
> T8.01 built the [`contract/`](contract/contract.py) package and the models of
> [`model/module/qa/`](../../model/module/qa/enums.py). T8.02 built the [`persona/`](persona/flow.py) package and the
> `hscaffold qa personas` command, which draws the personas. T8.03 built the scenario compiler of
> [`scenario/`](scenario/). T8.04 built the [`runner/`](runner/run/run.py) package and the `hscaffold qa doctor` command,
> which checks the runner's promises. T8.06 built the [`report/`](report/run/run.py) and [`bug/`](bug/filing/filing.py)
> packages, the report of a run and the filing of its bugs. T8.07 builds the rest, in the sprint S22. The
> `hscaffold qa scenarios` and `hscaffold qa judge` commands, the `qa.*` keys of `harness.yaml`, the script writer and its lint, and the
> `candidate` status are not built yet. The verdicts of T8.05 are described in
> [the deterministic verdicts](#️-the-deterministic-verdicts). The test-environment contract below is documentation only: the runner records a
> degraded run when no contract is given, and does not yet call one.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🛡️ How a run is isolated](#️-how-a-run-is-isolated)
- [⚖️ The deterministic verdicts](#️-the-deterministic-verdicts)
- [🧬 How the personas are drawn](#-how-the-personas-are-drawn)
- [📜 The contracts](#-the-contracts)
- [🧩 The scenario compiler](#-the-scenario-compiler)
- [🧪 The test-environment contract](#-the-test-environment-contract)
- [🚦 The commit run](#-the-commit-run)
- [⏳ The await chain](#️-the-await-chain)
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

T8.01, T8.03 and T8.05 are built: the contracts of the fleet, which every other ticket of the module reads and writes, and
the scenario compiler, which plans the scenarios of a release, and the verdicts of T8.05, which are described in
[the deterministic verdicts](#️-the-deterministic-verdicts). The planned paths
are those of the roadmap, and each ticket's plan may name them differently.

| Ticket | Delivers | Place under `src/hscaffold/` | Status | Specification |
| --- | --- | --- | --- | --- |
| T8.01 | The contracts of the fleet as JSON Schema files, examples and models: persona, scenario, verdict, bug report, release manifest, release event, release verdict | `module/qa/contract/`, `model/module/qa/`, `tests/contract/qa/` | Built, its tests to come | [E-F8-01 to E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md) and the roadmap row |
| T8.02 | The personas, drawn from the specifications by a read-only agent started through an AI tool adapter | `module/qa/persona/`, `command/qa/personas.py` | Built | [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [E-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| T8.03 | The scenarios of a release: what the manifest declares delivered must work, the rest is "not yet delivered" and never a bug | `module/qa/scenario/` | Built, its tests and the command to come | [UC-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [E-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| T8.04 | The isolated runner: an ephemeral non-root container, the specifications handed in read-only and checked by checksum, an allowlisted network | `module/qa/runner/`, `command/qa/doctor.py`, `tests/e2e/qa/runner/` | Built | [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) |
| T8.05 | The verdicts: pass or fail from scripts on a fresh restore, a failure re-run before it counts, an agent's finding a bug only once a script reproduces it | `module/qa/verdict/`, `model/module/qa/judge/` | Built, the `hscaffold qa judge` command to come | [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md), [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) |
| T8.06 | The run report, and each bug and usability issue filed through the project-management adapter, or a file sink when there is none | `module/qa/report/`, `module/qa/bug/` | Built | [UC-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [S-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md), [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), [BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) |
| T8.07 | The replay of a bug from its fingerprint or its filed item, with the command named in its report | `module/qa/replay/`, `command/qa/replay.py`, `tests/e2e/qa/replay/` | Built | [UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) |

The test folders named in the table, `tests/contract/qa/` (T8.01), `tests/e2e/qa/runner/` (T8.04) and
`tests/e2e/qa/replay/` (T8.07), are planned by their tickets. The runner's own ticket is T8.04, and its use case is
[UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md). The whole run is
[FL-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md).
Persona research on the web and feature-request channels are not part of P8. SimpleERP's own use of the fleet is left to
[P10](../../../../docs/specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md).

### What it will lean on, built today

- `AgentRun` and `AgentRunRequestBuilder` of [`engine/orchestrator/run/agent/`](../../engine/orchestrator/README.md) start an
  agent through an AI tool adapter's headless mode, with a prompt on its standard input.
- `OneShotAgentFactory` of [`engine/orchestrator/run/agent/call/`](../../engine/orchestrator/README.md) builds the one-off call
  that the three agents of this module ask: one agent of one kind, asked once, with a typed answer (D59). The kind fixes
  the tier, the tools and the timeout of the agent, and the call's retry policy is the call's own.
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
    run --> ver[Deterministic verdicts, T8.05, built]
    ver --> rep[Report, T8.06, built]
    rep --> fil[Bug filing: once per fingerprint, capped, redacted]
    fil --> pm[ProjectToolAdapter, or the file sink]
    fil --> led[Ledger, one file per fingerprint]
    rep --> rpl[Replay, T8.07, built]
    con[Contracts, T8.01, built] -. validate every record .-> per
    con -.-> sce
    con -.-> ver
```

1. **Contracts.** Every record the fleet exchanges is a JSON Schema file with a model, so a malformed one is refused.
   [`FleetContract`](contract/contract.py) reads the schema, the example and the data of each contract, as described below.
2. **Personas and scenarios.** A read-only agent reads the specifications, and the compiler, built by T8.03, turns the
   delta of two release manifests into scenarios, each citing its specification ([details](#-the-scenario-compiler)).
3. **Run.** The runner starts the scenarios in isolation and hands the product only to the persona agents. Its steps are in
   [How a run is isolated](#️-how-a-run-is-isolated).
4. **Verdict.** Scripts run on a fresh restore of the test environment decide, and a failure is re-run before it counts. Its steps are in
   [The deterministic verdicts](#️-the-deterministic-verdicts).
5. **Report and replay.** The report counts coverage, findings and cost by stage and model, files each bug through the
   adapter, and names the command that replays it. Its steps are in
   [Filing the bugs and the report](#-filing-the-bugs-and-the-report).

## 🛡️ How a run is isolated

`IsolatedRun` in [`runner/run/run.py`](runner/run/run.py) runs the fleet in an ephemeral container, with no code of the
product, no credential and no network beyond its allowlist
([BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
A run is one attempt of one set of inputs, and the same inputs give the same run.

```mermaid
flowchart TD
    start["Run for a release and its inputs"] --> key["Compute the run key from the inputs"]
    key --> stored{"A stored record is running or completed?"}
    stored -- yes --> dup["Duplicate: return the stored record, start nothing"]
    stored -- no --> claim["Claim the run in the ledger, under its lock"]
    claim --> export["Export the specifications read-only and check the checksum"]
    export --> bad{"A code file, a link or a checksum mismatch?"}
    bad -- yes --> abort["aborted-isolation, ISOLATION_INCIDENT.md"]
    bad -- no --> canary["Plant the canary in the code, write the deny rules"]
    canary --> net["Create an internal network with no route out"]
    net --> proxy["Start the egress proxy on the gateway of that network"]
    proxy --> box["Run the ephemeral container: read-only inputs, one writable output"]
    box --> scan{"The canary in the run folder?"}
    scan -- yes --> abort
    scan -- no --> exit{"The container exit code is zero?"}
    exit -- no --> failed["aborted-env, with its failure"]
    exit -- yes --> done["Record the run as completed, degraded without a contract"]
    dup --> close["Close: stop the proxy, remove the network, the canary and the export"]
    failed --> close
    abort --> close
    done --> close
```

1. **The run key makes a run unique.** [`RunKey`](runner/run/key/key.py) hashes the inputs of the run (the release, the
   build, the checksum of the specifications, the fleet version and the seed) as sorted compact JSON, and keeps the first
   12 hexadecimal characters of the SHA-256. The run ID is `<release>-<run-key>-a<attempt>`.
2. **The ledger makes a delivery idempotent.** [`RunLedger`](runner/run/ledger/ledger.py) keeps one `run.json` record per
   run folder, and claims a run under a file lock. When the latest record of the key is `running`, or `completed` and the
   run is not forced, the event is a duplicate. An `aborted-env` or `aborted-isolation` record is no duplicate: the next
   delivery starts a new attempt: nothing starts and the stored record is returned. One event delivered
   twice therefore gives one run. `force` runs a completed key again, as a new attempt.
3. **The export is read-only and checked.** [`SpecExport`](runner/export/export.py) copies the specifications into the run
   folder, every file read-only and every folder not writable. It refuses a link and a file whose suffix is one of the code
   extensions of the settings, with the reason `code-file`. It then computes a checksum over the export, the same on every
   system, and compares it with the checksum of the run input. A mismatch ends the run with `checksum-mismatch`.
4. **The canary proves that nothing leaked.** [`Canary`](runner/canary/canary.py) plants a token, written as
   `hscaffold-canary-` and a random hexadecimal string, in a file of the code folder. After the container ends, the
   canary scans the run folder. A token found there ends the run with `canary-found`, and the file is named, never its
   content. `close` removes the canary from the code, whatever happened.
5. **The egress allowlist and the proxy.** [`EgressAllowlist`](runner/egress/allowlist/allowlist.py) reads
   [`image/egress-allowlist.txt`](runner/image/egress-allowlist.txt), one `host` or `host:port` per line, and adds the public
   address of the product under test. The shipped file holds only comments, so the fleet reaches nothing else by default.
   [`RunnerNetwork`](runner/container/network/network.py) creates, for the run, an internal network
   (`<network of the settings>-<run ID>`, created with `--internal`) that has no route out, reads the gateway address of
   the host on it, and removes it when the run closes.
   [`EgressProxy`](runner/egress/proxy/proxy.py) listens on that gateway address, never on the loopback address, so a
   container can reach it, and relays the allowlisted destinations and answers every other with `403`.
6. **The container.** [`RunnerContainer`](runner/container/container.py) starts the runtime (`docker` or `podman`, as
   `runtimes` of the settings lists them) with `run --rm`, the user `65534:65534`, `--read-only`, `--cap-drop ALL`,
   `--security-opt no-new-privileges`, the internal network of the run, and `HTTP_PROXY` and `HTTPS_PROXY` set to the
   proxy on the gateway of that network. It mounts the export at `/spec` and the deny rules at `/rules`, both read-only, and the output at `/out`, the only
   writable folder. **What is enforced:** the container has no route out at all, because its network is internal, so a client
   that ignores `HTTP_PROXY` reaches nothing. The only reachable address is the gateway, where the allowlist proxy
   listens. The proxy runs on the host, so the host's firewall must let the internal network reach its gateway address
   (it does by default with Docker and Podman). The child's environment never holds a variable named in `credential-variables`. The image is
   [`image/Dockerfile`](runner/image/Dockerfile): `python:3.13-slim`, with no code of the product, running as `65534`.
7. **The incident file.** [`IsolationIncident`](runner/run/incident/incident.py) writes `ISOLATION_INCIDENT.md` in the run
   folder when a run is aborted for isolation. It names the reason and the offending file, never its content or the canary
   token, and the record of the run keeps the same reason and file.
8. **Degraded mode.** A run given no test-environment contract is recorded with `degraded: true`. The run still starts,
   and its verdict cannot pass ([`RunVerdict`](../../model/module/qa/verdict/verdict.py) refuses a `pass` on a degraded run).
9. **The doctor.** `hscaffold qa doctor` ([`QaDoctor`](runner/doctor/doctor.py)) prints one line per check: the canary in
   the export of the specifications, the container runtime found, an allowlisted host reachable through the proxy, and the
   refused host of the settings answered with `403`. With a runtime, the proxy is probed on the gateway of an internal
   network the doctor creates and removes, the path of a run; without one, on the loopback address. The `CONNECT` itself
   is sent by [`ProxyProbe`](runner/doctor/probe/probe.py), an `AsyncRunnable` built by
   [`ProxyProbeFactory`](runner/doctor/probe/factory/factory.py): the doctor only runs it, so one path serves every
   one-off agent call (D59) and every network exchange is a runnable (REQ-T01-10). A runtime that cannot
   create the network fails the doctor. The runtime line itself never changes the outcome. An optional
   `--allowlist <file>` checks another allowlist.

### Settings

The run reads the `qa-runner` section of `app.yaml` ([`RunnerSettingsSection`](runner/settings/settings.py)) into
[`RunnerSettings`](../../model/module/qa/runner/settings/settings.py). Its defaults are shipped in the file: the runtimes
`docker` then `podman`, the image `hscaffold-qa-runner:latest`, the user `65534:65534`, the network name prefix `hscaffold-qa`, the
code extensions, the credential variables, the deny rules, the refused host `example.com` and a probe timeout of 5 seconds.

### Failures and exit

| Outcome | Status in the record | Cause |
| --- | --- | --- |
| Completed | `completed` | The container ended with the exit code 0 and the canary was not found |
| Aborted | `aborted-env`, with its failure | The container ended with a non-zero exit code, or the network, the proxy, the runtime or the ledger failed after the claim |
| Duplicate | none started | The run key is running, or completed without `force` |
| Isolation broken | `aborted-isolation`, with a reason and an incident file | A code file, a checksum mismatch or a canary found |
| Runtime missing | none written | No container runtime is found, before any file is written |

## ⚖️ The deterministic verdicts

The verdicts decide whether a run passes, from scripts and never from an agent's opinion
([BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)). [`JudgeRun`](verdict/run/run.py)
judges one recorded run from end to end, as [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
describes, and writes the verdict to `verdicts.json` in the run folder.

```mermaid
flowchart TD
    A[JudgeRun.run] --> B{Run aborted by the environment or the isolation?}
    B -- yes --> Z[Aborted verdict: no persona verdict, no count]
    B -- no --> C[Re-run each failed script: restore, then play it again, up to two replays]
    C --> D{Flaky in 2 of its last 5 runs?}
    D -- yes --> E[Quarantined: no candidate]
    D -- no --> F[Candidate from the script]
    B -- no --> G[Reproduce each agent finding that names a scenario]
    G --> F
    F --> H{Script candidate not reproduced?}
    H -- yes --> I[Test defect, no agent asked]
    H -- no --> J[TriageAgent: read-only, one retry]
    J -- refused twice --> K[Triage failed, never a bug]
    J -- answer --> L[TriageTree: hard rules]
    L --> M[Persona verdicts]
    M --> N[Release status]
    N --> O[verdicts.json, byte-identical]
```

1. **The run is checked first.** A record aborted by the environment or by the isolation is judged `aborted`: the verdict
   holds the script results as played, with no persona verdict and no count. A runner that cannot restore the environment
   aborts the judging the same way.
2. **A failed script is re-run.** [`ScriptRerunner`](verdict/rerun/rerun.py) restores the environment and replays the
   script twice, so a failure counts only after three attempts in all. The attempts show `real-failure` when none passed,
   `intermittent` when some passed and the business outcomes they observed differ, and `flaky` otherwise. The script's
   result is `fail` when no attempt passed, `flaky` when some did and `pass` when all did.
3. **A flaky script is quarantined.** [`ScriptQuarantine`](verdict/quarantine/quarantine.py) quarantines a script that was
   flaky in 2 of its last 5 runs, and a quarantined script makes no candidate.
4. **Agent findings are reproduced.** A finding that names a scenario is played once through the same runner. It is
   reproduced when the play fails, and it is intermittent when its re-run shows intermittence. A finding with no scenario
   is sent to triage as it is.
5. **Triage settles each candidate.** [`TriageStep`](verdict/triage/triage.py) classifies the candidates in ID order.
   [`TriageTree`](verdict/triage/tree/tree.py) settles a script candidate that did not reproduce as a `test-defect`,
   without the agent. Every other candidate goes to the agent, and the tree applies its hard rules to the answer:

   | Candidate | Answer of the agent | Outcome |
   | --- | --- | --- |
   | Not reproduced | Any | `usability-issue` |
   | Reproduced | `test-defect` | `test-defect` |
   | Reproduced | `not-yet-delivered` | `not-yet-delivered` |
   | Reproduced | `bug` or `ambiguity`, and every cited ID is missing from the manifest | `not-yet-delivered` |
   | Reproduced | `ambiguity` | `ambiguity` |
   | Reproduced | `usability-issue` | `usability-issue` |
   | Reproduced | `bug` | `bug`, with the severity and the intermittence of the candidate |

6. **The triage agent reads only.** [`TriageAgent`](verdict/triage/agent/agent.py) asks the one-off call with the kind
   `qa-triager`, which runs at the mid tier, with the read and search tools only, on the run folder, and with a timeout of
   1800 seconds. It keeps only its brief, its answer model `TriageAnswer` and the mapping of the call's errors to its own. Its prompt names the candidate and its
   evidence files, and forbids reading code, running tests and searching the web. The call retries a run that did not end
   `done` and an answer it refused, with the same brief, under the retry policy `agent.default`, which allows two attempts
   in all. An answer for another candidate, or one citing a specification ID that is not known, is refused after the call
   by `TriageAgent._checked`, with no retry, and the candidate becomes `triage-failed`, which is never a bug. Neither the
   prompt nor the answer is logged.
7. **Persona verdicts.** [`PersonaVerdictRule`](verdict/rule/persona/persona.py) gives `not-applicable` to a persona with no
   delivered item. Otherwise its mission outcome decides: `failed` or `blocked` gives `not-usable`, and so does a classified
   S1 bug on a delivered item. A `succeeded` mission with no workaround and no S2 bug is `usable`, and any other mission is
   `usable-with-workarounds`. A persona with delivered items and no mission outcome is refused.
8. **Release status.** [`ReleaseStatusRule`](verdict/rule/release/release.py) gives `aborted` to an aborted run, `blocked`
   when a classified S1 bug exists or a persona is `not-usable`, and `pass-with-findings` when a persona is
   `usable-with-workarounds` or the run is degraded. Otherwise the status is `pass`. **A degraded run is never `pass`.**
   [`VerdictTally`](verdict/rule/tally/tally.py) counts the outcomes by kind, as one `FindingCount` per kind and rating, and gives the coverage.
9. **The file is byte-identical.** [`VerdictStore`](verdict/store/store.py) writes `verdicts.json` with sorted keys, two
   spaces of indentation, UTF-8, LF line ends and a final newline. It leaves an existing file with the same bytes untouched,
   so the same inputs give the same bytes on every system.

### Example

The quarantine rule is pure, so it can be checked alone. Here two of the four runs were flaky, which is within the last
five:

```python
from hscaffold.module.qa.verdict.quarantine.quarantine import ScriptQuarantine

quarantine = ScriptQuarantine()
quarantined = quarantine.quarantined([False, True, False, True])  # True: the script is quarantined.
```

### Verdicts: proposed, not yet settled

The following are Proposed in this page and not yet fixed by the specifications:

- the key `qa.retries` of `harness.yaml`, for the two replays of a failed script: `ScriptRerunner.RETRIES` stands for it,
  and the configuration is not read yet;
- the key `qa.quarantine-after`, for the two flaky runs of the last five: `ScriptQuarantine` stands for it;
- the path `verdicts.json` in the run folder, which `VerdictStore.FILE_NAME` holds and the specifications do not name;
- the command `hscaffold qa judge`, which would judge a recorded run and is not built yet;
- the fingerprints and the findings files, which T8.06 settles with the report and the filing of bugs.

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
5. **The read-only agent.** [`PersonaAgent`](persona/agent/agent.py) asks the one-off call with the kind `persona-writer`,
   which runs the adapter's headless mode with the read and search tools only. It keeps only its brief, its answer model
   [`PersonaAnswer`](../../model/module/qa/persona/answer/answer.py) and the mapping of the call's errors to
   `SEPersonaOutputInvalid`. Its answer is one structured result, which the call checks against `PersonaAnswer`: a
   `personas` list, and a `denied` list of the reads the tool refused.
   Every denied read is logged at `WARNING`. Neither the prompt nor the answer is logged or quoted.
6. **Retries.** The call retries a run that did not end `done` and an answer it refused, with the same brief, under the
   retry policy `agent.default`, which allows two attempts in all. After the last attempt the agent raises
   `SEPersonaOutputInvalid` with the report `agent-output-invalid: no valid answer after 2 attempts.`, and the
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
| `bug-report` | [`BugReport`](../../model/module/qa/bug/bug.py) | [schema](contract/schema/bug-report.json), [example](contract/example/bug-report.json) | `<qa.ledger-dir>/<fingerprint>.json`, JSON (Proposed) | [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), with its optional `replays`, each a dated replay of the finding (T8.07) |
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

`example()` gives the validated example as its model, a `QaModel`, and `schema()` gives the JSON text of the schema.

### Example

This snippet runs from the repository root with `PYTHONPATH=src`. It reads the example manifest with its known IDs, then
shows the known-IDs check refusing it when one of its delivered IDs is missing:

```python
from pathlib import Path

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract

contract = FleetContract(ContractName.RELEASE_MANIFEST)
example = Path("src/hscaffold/module/qa/contract/example/release-manifest.json")
manifest = contract.read(example, known_ids=["UC-A1-04", "UC-A1-05"])
print(manifest.release, manifest.delivers)  # 1.4 ['UC-A1-04']

try:
    contract.read(example, known_ids=["UC-A1-05"])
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
| The specifications of the release | [`SpecSource`](scenario/source/source.py) | The known IDs, and the text of each item of the delta, as one `SpecText` per ID |
| The release manifest, and the previous one | `ReleaseManifest` through the contract | The items the build delivers, and those it lists as later |
| The previous specifications | `SpecSource` | Tells which delivered items changed text |
| The personas | [`ScenarioPersonas`](scenario/persona/persona.py) | The personas that cite an item, offered to its agent |
| The accepted scenarios of the previous release | [`ScenarioStore`](scenario/store/store.py) | Kept as they are, when their items did not change |

### How a compilation runs

1. **Initialise.** The run reads the manifests and the personas, and computes the delta with
   [`ReleaseDeltaBuilder`](scenario/delta/delta.py). An item is *added* when a manifest delivers it and the previous one did
   not, *changed* when its text differs, and *unchanged* otherwise. An item the manifest lists as later is *not yet
   delivered*: it gets no scenario and is never a bug. Windows line endings are normalised before the comparison.
2. **One agent per item.** Each item of the delta is asked of a [`ScenarioCompilerAgent`](scenario/agent/agent.py), through
   the one-off call with the kind `scenario-writer`, which gets no tool. The agent and it sees only the item's text and the personas that cite it (BR-F8-01). Agents run in parallel,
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
> is not required. The runner of T8.04 takes the contract's address as an option, and only uses whether one is given:
> it records a run without one as degraded. Nothing calls the operations below yet. The transport (an address, a port, a path or a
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

## 🐞 Filing the bugs and the report

The report of a run is written by [`QaReportRun`](report/run/run.py), built by
[`QaReportRunFactory`](report/run/factory/factory.py). It reads the verdict of the run, files its findings through one
sink, and writes [`REPORT.md`](report/file/file.py) in the run folder, the plain form of the screen S-F8-01 that
[`RunReportText`](report/text/text.py) renders. The filing is done by [`BugFiling`](bug/filing/filing.py).

```mermaid
flowchart TD
    ver[verdicts.json of the run] --> read[QaReportRun reads the verdict]
    read --> abo{Run aborted?}
    abo -- yes --> rep[REPORT.md, nothing filed]
    abo -- no --> sink{Dry run, or no tool?}
    sink -- yes --> fsink[FileBugSink, the sink folder of the run]
    sink -- no --> tsink[ToolBugSink, the project-management adapter]
    fsink --> val[Findings read, one report per fingerprint]
    tsink --> val
    val --> bad[Refused findings listed as unclassified]
    val --> tri{Known in the ledger?}
    tri -- test defect or not yet delivered --> nf[Not filed]
    tri -- closed, won't fix or duplicate --> set[Left as it is, or recorded as reopened]
    tri -- new --> cap{Under the cap of 50?}
    cap -- yes --> red[Redacted, then filed]
    cap -- no --> held[Held in the ledger]
    red --> led[Ledger, one file per fingerprint]
    set --> led
    rep --> led
```

1. **The verdict is read.** [`QaReportRun`](report/run/run.py) reads `verdicts.json` through the verdict contract. A file
   that is missing, unreadable or refused stops the report with `SEReportVerdictUnreadable`.
2. **The sink is chosen.** The [`ToolBugSink`](bug/sink/tool/tool.py) files through the project-management adapter, whose methods are coroutines the sink awaits directly, with no thread. Its retries are described in [the await chain](#️-the-await-chain). The
   [`FileBugSink`](bug/sink/file/file.py) writes Markdown and JSON files in the `sink` folder of the run instead, when
   the run is a dry run or no tool is configured (REQ-T04-06). The sink is checked before anything is filed.
3. **The findings are read.** Each raw finding becomes a [`BugReport`](../../model/module/qa/bug/bug.py), and every
   finding with the same fingerprint is merged into one report with one occurrence per run. A finding that is refused
   is named by its fingerprint, or by its position, with the class of its refusal, and listed as unclassified. Its text
   is never quoted.
4. **Each fingerprint is filed once.** The [`BugLedger`](bug/ledger/ledger.py) keeps one file per fingerprint in the
   ledger folder. A finding that is a test defect or not yet delivered is listed as not filed. A stored finding is
   followed without filing a new item:
   - a **won't fix** or **duplicate** item is left as it is, and listed as not reopened;
   - a **closed** item, or one the tool reports closed, is recorded as reopened in the ledger and the report. The
     filing does not reopen the item in the tool: the team reopens it by hand;
   - an item still open is recorded as seen again in the ledger and the report. No comment is added to the item, and
     no occurrence is written to the tool.
5. **New findings are capped.** At most 50 new items are filed per run (`BugFiling.NEW_ITEMS_MAX`). They are taken by
   severity, then impact, then fingerprint, the most severe first. The rest are held in the ledger for a later run, and
   the report says that the cap was reached.
6. **Redaction comes before any upload.** The title, the body and each local evidence file pass through
   [`SecretRedaction`](bug/redaction/redaction.py) before they reach the sink (NFR-PRIV-05). An evidence file that leads
   outside the run folder, or whose file name is already taken, is left out and marked as kept locally. A link to a URL
   is not uploaded as an attachment.
7. **The tool may stop answering.** [`ToolBugSink`](bug/sink/tool/tool.py) retries while the tool is unreachable or rate
   limited. When it gives up, the filing stops, the report says so, and a new run files the rest.
8. **The report is written.** [`RunReportText`](report/text/text.py) lists the personas, the findings with their replay
   command for each item filed or seen again, the items left closed, the unclassified findings, the coverage and the
   cost. An unauthorised credential stops the filing with `SEBugToolUnauthorized`, and a report that cannot be written
   raises `SEReportUnwritable`.

The specifications behind these steps are UC-F8-05 (report bugs and usability issues), S-F8-01 (the run report),
BR-F8-05 (bugs are filed through the project-management adapter), BR-F8-03 (every bug cites the specification it
contradicts) and E-F8-04 (the bug report). The bug body is written by [`BugBody`](bug/body/body.py).

### Replaying a reported bug

`hscaffold qa replay <fingerprint>` replays one reported bug, and `hscaffold qa replay --item <reference>` names the
bug by the item that filed it ([UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)).
[`QaReplay`](replay/replay.py) builds one [`QaReplayRun`](replay/run/run.py) through
[`QaReplayRunFactory`](replay/run/factory/factory.py). The run plays the stored script of the finding once, prints the
result lines and records a dated replay on the finding, unless the script is quarantined. The replay is a script run:
it starts no agent, and the script alone decides the outcome ([BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).

> [!WARNING]
> **A replay does not run in the isolated runner yet.** The runner of the fleet mounts no script and cannot stop a script
> that runs too long, so `qa replay` refuses to play one unless `--local` is given, the exception of
> [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md). With it, the
> script runs **on this machine, with its files and its network**, and a warning line says so. Only the credential
> variables of the `qa-runner` settings are removed from its environment. Read the script before you run it.

```mermaid
flowchart TD
    A["qa replay fingerprint, or --item"] --> B{"Item given?"}
    B -- yes --> C["ReplayItem reads the fingerprint through the adapter"]
    B -- no --> D
    C --> D["ReplayFinding reads the ledger file"]
    D --> E{"Finding, script and scenario exist?"}
    E -- no --> X1["Error: unknown fingerprint, or script or scenario missing"]
    E -- yes --> Q{"--local given?"}
    Q -- no --> X4["Refused: a replay cannot run isolated yet"]
    Q -- yes --> F{"Test-environment contract?"}
    F -- no --> G["Degraded: nothing is restored"]
    F -- yes --> H{"Environment restored?"}
    H -- no --> X2["Error: aborted-env"]
    H -- yes --> I
    G --> I["ScriptPlayRun plays the script once"]
    I --> J{"Last line is an attempt of this scenario?"}
    J -- no --> X3["Error: script output unreadable"]
    J -- yes --> K{"Attempt passed?"}
    K -- yes --> L["Not reproduced on this build"]
    K -- no --> M["Reproduced: failed then line and its quotation"]
    L --> N{"Script quarantined?"}
    M --> N
    N -- yes --> O["Quarantined is printed, nothing is recorded"]
    N -- no --> P["BugReplay added to the ledger file"]
```

1. **The argument is read.** Exactly one of a fingerprint and `--item` is accepted, otherwise `SEReplayArgumentInvalid`.
   With `--item`, [`ReplayItem`](replay/item/item.py) reads the fingerprint from the filed item through the
   project-management adapter, read only ([BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
2. **The finding is checked.** [`ReplayFinding`](replay/finding/finding.py) reads the report of the fingerprint from
   `qa/ledger/` (`QaReplay.LEDGER_FOLDER`), then finds its script and its scenario under `qa/scenarios/`
   (`QaReplay.SCENARIOS_FOLDER`). An unknown fingerprint, a missing script or a missing or refused scenario stops the
   replay with `SEReplayFingerprintUnknown`, `SEReplayScriptMissing` or `SEReplayScenarioMissing`.
3. **The play is allowed, or refused.** Without `--local`, the replay stops with `SEReplayArgumentInvalid` before the
   script runs, and nothing is written.
4. **The environment is restored, or the replay is degraded.** When a test-environment contract is given, the runner
   restores the environment first. A restore that fails stops the replay with `SEReplayEnvironmentAborted`, which the
   command prints as `aborted-env`. Without a contract nothing is restored, the replay is labelled **degraded** and the
   script runs against a fresh data set ([`ProcessScriptRunner`](replay/script/runner/runner.py)).
5. **The script is played once.** [`ScriptPlayRun`](replay/script/run/run.py) starts the script in a child process,
   without a shell, in its evidence folder `qa/runs/replay-<fingerprint>-<n>/`, where `<n>` is the number of the replay.
   The script receives these variables, and never the hidden credential variables of the runner settings:
   - `HSCAFFOLD_QA_TARGET`, the test environment, when `--target` is given;
   - `HSCAFFOLD_QA_CLOCK`, the clock of the scenario, when it has one;
   - `HSCAFFOLD_QA_FIXTURES`, the fixtures of the scenario, separated by commas;
   - `HSCAFFOLD_QA_EVIDENCE`, the absolute path of the evidence folder.
6. **The script answers in JSON.** The last line of its standard output is a `ScriptAttempt` JSON object: `scenario`
   (the scenario played), `passed`, `failed_then` (the index of the failed `then` line, from 0), `outcome` and
   `evidence` (relative paths, with `/`). The play is **unreadable**, with `SEReplayScriptUnreadable`, when the script
   prints nothing, when its last line is no valid attempt, when the attempt belongs to another scenario, or when the
   script runs past its timeout of 600 seconds. The exit code of the script is kept in the log but does not decide the
   outcome.
7. **The outcome is set.** A passed attempt is `not-reproduced`, and a failed one is `reproduced`. [`ReplayText`](replay/text/text.py)
   prints the labels, the failed `then` line with its specification quotation, the evidence paths in sorted order and
   the build. A replay without a contract prints that it is degraded.
8. **A quarantined script is not recorded.** A script with flaky runs in the latest window is **quarantined**
   ([`ScriptQuarantine`](verdict/quarantine/quarantine.py), BR-F8-02). Its result is printed with the quarantine line,
   and no verdict is recorded on the finding ([UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), error flow 4).
9. **The replay is recorded.** Otherwise the [`BugReplay`](../../model/module/qa/bug/replay/replay.py) is appended to
   `BugReport.replays`, and the ledger file is written again ([E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)).
   Nothing in the project-management tool changes.

**Exit codes** of `hscaffold qa replay`: `0` when the bug is not reproduced on this build, `1` when it is reproduced,
or for a replay failure (an unknown fingerprint, a missing script or scenario, an aborted environment, an unreadable
item or script output), and `2` for neither or both of a fingerprint and `--item`, or a missing `--local`. The command is described in
[`command/qa/`](../../command/qa/README.md).

The folders the replay reads and writes are the ones of the qa run, given by the proposed settings `qa.ledger-dir`,
`qa.scenarios-dir` and `qa.runs-dir`: `qa/ledger/` (one file per fingerprint), `qa/scenarios/` and `qa/runs/`
(`replay-<fingerprint>-<n>/`, the evidence of each replay).

## 🚦 The commit run

The commit run is the QA part of the review of one fix. For a commit, the module starts the test environment of the
build, plays the fleet against it in the isolated runner, and judges the run with the verdict rule of [BR-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md) ([UC-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md),
step 7). The run is [`CommitRun`](runner/commit/commit.py), built by [`CommitRunFactory`](runner/commit/factory/factory.py),
and it is set up only when `modules.qa` is on and `qa.build-environment` is given in `harness.yaml`
([`QaConfig`](../../model/core/config/module/qa/config.py)). Otherwise the run is not set up, and its verdict does not
pass (`not-set-up`).

```mermaid
flowchart TD
    config["harness.yaml: modules.qa and qa.build-environment"] --> set{"Set up?"}
    set -- "no" --> notSetUp["not-set-up: does not pass"]
    set -- "yes" --> env["BuildEnvironmentProcess: the command, with HSCAFFOLD_COMMIT = commit"]
    env -- "no accepted line, or it fails" --> aborted["aborted: does not pass"]
    env -- "one JSON line: address and build, and optionally contract" --> select["CommitScenarios and TicketItems select the scenarios"]
    select --> isolated["IsolatedRun: the fleet, in the isolated runner"]
    isolated -- "did not complete" --> aborted
    isolated -- "completed" --> verdict["VerdictStore.read: the run's verdict file"]
    verdict -- "missing" --> aborted
    verdict --> ledger["RunFingerprints: the run's fingerprints, and the baseline run's"]
    ledger --> rule["CommitVerdictRule.judge: the verdict of BR-F6-09"]
```

1. **The test environment.** [`BuildEnvironmentProcess`](runner/environment/environment.py) starts the command of
   `qa.build-environment` in the project folder. The commit is appended last to the arguments, and it is also given as
   the environment variable `HSCAFFOLD_COMMIT`. The command must print one JSON line with `address` and `build`,
   and optionally `contract`, which [`BuildEnvironment`](../../model/module/qa/commit/environment/environment.py)
   validates. The process stays up until the run closes it, and it is stopped at the end whatever happened.
2. **The scenarios.** [`CommitScenarios`](scenario/commit/commit.py) selects every scenario of the delivered releases,
   which serve as regression scripts. Of the current release, it adds only the scenarios whose spec refs cite one of the
   specification IDs that the ticket names, so a release's scenarios about other specifications are left out. [`TicketItems`](scenario/commit/item/item.py) reads
   the specification IDs that the ticket's `TICKET.md` names, so that the run covers what the ticket changes.
3. **The isolated run.** The run goes through the isolated runner of [`runner/run/`](runner/run/run.py), which takes
   the release name `commit-` and the first twelve characters of the commit. It is the same isolated runner as a
   release run, so no control of the isolation is skipped (UC-F8-03, BR-F8-04). No persona agent starts here.
4. **The fingerprints.** [`RunFingerprints`](runner/commit/fingerprint/fingerprint.py) lists the fingerprints of the
   findings that the run saw in the bug ledger. When a baseline run on the head before the fix is given, its
   fingerprints are read too.
5. **The verdict.** [`CommitVerdictRule`](runner/commit/rule/rule.py) judges the run. It is pure and deterministic:
   it starts nothing, and its result is a [`CommitVerdict`](../../model/module/qa/commit/verdict/verdict.py), as [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) requires.

The verdict rule, from [BR-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md):

| Run | Reason | Passes |
| --- | --- | --- |
| `pass` | `pass` | Yes |
| `pass-with-findings`, with no fingerprint the baseline run did not have | `known-findings` | Yes |
| `pass-with-findings`, with a fingerprint the baseline run did not have | `new-finding` | No |
| `pass-with-findings`, degraded | `degraded` | No |
| `blocked` | `blocked` | No |
| `aborted`, or no run, or no verdict file | `aborted` | No |
| The fleet is not set up | `not-set-up` | No |

A run that did not complete gives no verdict file to read, so it never passes. The models refuse an inconsistent
verdict, and the rule decides only the reason of a run that has a verdict.

## ⏳ The await chain

The bug sinks, the report run and the replay all await the project tool, with no thread of their own. The
[`ToolBugSink`](bug/sink/tool/tool.py) methods `check`, `closed` and `file` are coroutines (`async def`). The project tool
is reached through [`ProjectToolAdapter`](../extension/adapter/pm/tool.py), whose methods are coroutines too. The chain is:

```mermaid
flowchart TD
    report["QaReportRun, awaits the filing"] --> file["ToolBugSink.file, a coroutine"]
    file --> guard["AsyncCallGuard, 3 attempts"]
    guard --> adapter["ProjectToolAdapter.file_issue, awaited"]
    guard -. waits with asyncio.sleep .-> guard
    replay["QaReplay, awaits the fingerprint"] --> item["ReplayItem.fingerprint, a coroutine"]
    item --> read["ProjectToolAdapter.read_item, awaited"]
```

The retries of the tool sink are the policy of `_policy`, read by [`AsyncCallGuard`](../../core/call/guard/coroutine/guard.py):

1. **Three attempts in all** (`RETRIES`), on an unreachable or rate limited tool only.
2. **The waits.** The second attempt follows a wait of `delay_s` (2 seconds by default), and the third a wait of
   `delay_s` times 2. A wait the tool asks for replaces the delay, but never runs past twice `delay_s`.
3. **The wait is `asyncio.sleep`.** The guard awaits it, so the other coroutines run meanwhile. The sink holds no loop of
   its own, and each retry is logged at `WARNING`.
4. **A refused credential is never retried.** [`AsyncCallGuard`](../../core/call/guard/coroutine/guard.py) raises
   `SEBugToolUnauthorized` at once.

The report run ([`QaReportRun`](report/run/run.py)) awaits the bug filing once, and the replay awaits the project tool
to read a reported item, in [`ReplayItem`](replay/item/item.py). Neither starts a thread. The rule of this chain is
[REQ-T01-09](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)
(the retries go through the decorators of `core`, the waits through `asyncio.sleep`), and
[REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
(classes that do network input and output are runnables). The retry policy follows
[D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the tool is
retried as the harness has always retried it.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The most connected nodes are `FleetContract`, the class that reads each contract, then `ScenarioCompileRun`, the run
that compiles a release, `EgressProxy`, which relays the allowlisted hosts, `IsolatedRun`, which runs the fleet in
isolation, `QaDoctor`, which checks the runner's promises, `EgressAllowlist`, `PersonaFlow`, which runs
`hscaffold qa personas`, `RunLedger`, which stores and claims the runs, `RunnerContainer`, which runs the container,
`SpecExport`, which copies and checks the specifications, `SpecBundle`, which indexes and hashes them, `PersonaRoster` and
`PersonaStore`, which validate and write the personas, and `ScenarioCompilerAgent`, the agent of one item.
`SEScenarioError` is the base of the compiler's refusals, `SEPersonaError` of the persona refusals, `SEQaRunnerError` of
the runner's, and `SEQaError` the base of the contract refusals. The graph is drawn from the code without the tests, and is redrawn with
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
│   ├── agent/       # PersonaAgent: the read-only one-off call, its denied reads, as a PersonaDraw
│   ├── bundle/      # SpecBundle: the IDs, the checksum and the export of docs/specs
│   ├── exception/   # SEPersona errors: the module off, the missing specifications, the invalid output
│   ├── roster/      # PersonaRoster: the validation, the refusals and the stable IDs
│   ├── store/       # PersonaStore: the byte-identical writes of the records and index.yaml
│   ├── table/       # PersonaTable: the plain table of the personas
│   └── flow.py      # PersonaFlow: the whole run of hscaffold qa personas
├── runner/          # The isolated runner of the fleet (T8.04)
│   ├── canary/      # Canary: the token planted in the code and searched for in the run folder
│   ├── container/   # RunnerContainer and its factory: the ephemeral, non-root container
│   │   ├── network/ # RunnerNetwork and its factory: the internal network of a run
│   │   └── runtime/ # ContainerRuntime: finds docker or podman
│   ├── doctor/      # QaDoctor: the checks of hscaffold qa doctor
│   │   └── probe/   # ProxyProbe and its factory: the CONNECT sent through the egress proxy
│   ├── egress/      # The egress allowlist and proxy
│   │   ├── allowlist/ # EgressAllowlist: the hosts the runner may reach
│   │   └── proxy/     # EgressProxy and its factory: relays the allowlist, refuses the rest with 403
│   ├── exception/   # SEQaRunnerError and its refusals, qa_runner_errors.py
│   ├── export/      # SpecExport: the read-only, checksummed copy of docs/specs
│   ├── image/       # The runner image: Dockerfile and egress-allowlist.txt
│   ├── run/         # IsolatedRun, its factory, and its parts
│   │   ├── factory/  # IsolatedRunFactory: builds the run from the command
│   │   ├── incident/ # IsolationIncident: writes ISOLATION_INCIDENT.md
│   │   ├── key/      # RunKey: the hash of the inputs of a run
│   │   └── ledger/   # RunLedger: the run records and the claim of a run, under a lock
│   ├── settings/    # RunnerSettingsSection: reads the qa-runner section of app.yaml
│   └── run.py       # IsolatedRun: the whole isolated run
├── verdict/         # The deterministic verdicts of T8.05
│   ├── exception/   # SEVerdictError and its refusals, verdict_errors.py
│   ├── quarantine/  # ScriptQuarantine: a script flaky in 2 of its last 5 runs
│   ├── rerun/       # ScriptRerunner: replays a failed script and classifies its attempts
│   ├── rule/        # The rules that decide the verdicts
│   │   ├── persona/ # PersonaVerdictRule: the verdict of each persona
│   │   ├── release/ # ReleaseStatusRule: the status of the release
│   │   └── tally/   # VerdictTally: the counts by kind, as FindingCount models, and the coverage
│   ├── run/         # JudgeRun: the whole judging of one run
│   │   └── factory/ # JudgeRunFactory: builds the judging of a run
│   ├── runner/      # ScriptRunner: the abstract runner that restores and plays a script
│   ├── store/       # VerdictStore: verdicts.json, byte-identical
│   ├── triage/      # The triage of the candidates
│   │   ├── agent/   # TriageAgent: the read-only agent, with one retry
│   │   ├── tree/    # TriageTree: the decision tree and its hard rules
│   │   └── triage.py # TriageStep: classifies every candidate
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
├── bug/             # The bugs of the run, filed once per fingerprint (T8.06)
│   ├── body/        # BugBody: the title, the body and the labels of an item
│   ├── exception/   # SEBugError and its refusals, bug_errors.py
│   ├── filing/      # BugFiling: files the findings of one run, once per fingerprint and under the cap
│   ├── fingerprint/ # BugFingerprint: the stable fingerprint of a finding
│   ├── ledger/      # BugLedger: one report per fingerprint
│   ├── redaction/   # SecretRedaction: removes every secret before an upload
│   └── sink/        # BugSink, and its file/ and tool/ sinks
├── report/          # The report of a run, REPORT.md (T8.06)
│   ├── exception/   # SEReportError and its refusals, report_errors.py
│   ├── file/        # RunReportFile: writes REPORT.md byte-identically
│   ├── run/         # QaReportRun and its factory: reports one recorded run
│   └── text/        # RunReportText: the plain text of the report, S-F8-01
├── replay/          # The replay of a reported bug, from its fingerprint or its filed item (T8.07)
│   ├── exception/   # SEReplayError and its refusals, replay_errors.py
│   ├── finding/     # ReplayFinding: reads the finding and checks its script and scenario
│   ├── item/        # ReplayItem: reads the fingerprint of a filed item, through the adapter
│   ├── run/         # QaReplayRun and its factory: plays the script once and records the replay
│   ├── script/      # ProcessScriptRunner, ScriptPlayRun and their factory: the child process of the script
│   ├── text/        # ReplayText: the result lines of a replay
│   └── replay.py    # QaReplay: the replay of one bug, which the command calls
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
- [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md),
  [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) and
  [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md): the isolated run, its
  isolation rule and the verdict it degrades.

- [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md),
  [E-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md), [E-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md),
  [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): the judging of a run, the verdict
  file and the bug report it may name.
- [P8, QA persona fleet](../../../../docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) and
  [F8, QA persona fleet](../../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md).
- [D14, the QA fleet module built with the harness](../../../../docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).
- [The modules](../README.md), [the orchestrator](../../engine/orchestrator/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).
- [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md),
  [BR-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md):
  the draw of the personas and the citations they carry.
- [UC-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md) and
  [BR-F6-09](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md):
  the fix that goes through the QA fleet, and the verdict rule of the commit run.
- [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md),
  [UC-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md),
  [BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) and
  [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): the run against a test environment, its judging by scripts and its isolation.
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the modules sit.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
