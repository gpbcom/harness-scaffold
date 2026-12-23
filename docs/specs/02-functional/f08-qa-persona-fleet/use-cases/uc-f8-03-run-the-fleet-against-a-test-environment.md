🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-03 Run the fleet against a test environment

# 📝 UC-F8-03 Run the fleet against a test environment

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The QA lead runs the fleet against a running copy of the product, in an isolated runner. The agents play the personas black-box through the product's interface, and scripts run the scenarios.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)

## 🎯 Goal

Every scenario of the release is executed against the product, with no agent able to see the code or reach a host that is not allowed, and a run that can be identified and repeated.

## ⚡ Trigger

`hscaffold qa run --release <id>` (Proposed), or the arrival of a release event (Proposed: a CI job calls the same command).

## ⏰ Frequency

Once per release, and again on a new build of the same release.

## 🛫 Preconditions

- The personas and the scenarios of the release exist ([UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)).
- `hscaffold qa doctor` (Proposed) passes: the isolation checks of [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) are green.
- The product runs in a test environment reachable at a public address, and its build is known by an image digest or another build identifier.
- A container runtime for the runner is installed (Proposed: the runner is an ephemeral container).
- For a product with a graphical interface, the interface is declared in the `gui` key ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)).

## 🛬 Postconditions

- Success: every scenario has a script result, every persona mission has an outcome with its friction log, and the run is recorded under its run key.
- Failure or abort: the run is marked `aborted` with its reason, no finding is sent, and the next run can resume or start again.

## 👣 Main flow

1. The QA lead types `hscaffold qa run --release 1.4`.
2. The engine computes the run key from the release, the build identifier, the checksum of the specification export, the version of the fleet's own scripts and the seed version ([BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)). A run with that key already completed prints its stored verdict and stops.
3. The engine builds the specification export: the specification folder only, read-only, with a checksum. A file with a source-code extension makes it refuse the export.
4. The engine starts the runner: an ephemeral non-root container with an egress allowlist, a planted canary file outside the exported folders, and the AI tool's deny rules.
5. The engine puts the test environment in its starting state, by the test-environment contract when the product offers one, and sets its clock.
6. The engine runs the scripts of the earlier releases (regression), then the scripts of this release's scenarios, each on a fresh restore, and records every result.
7. For each persona, the engine starts a persona agent through the AI tool adapter with its mission. The agent uses the product only through its interface: the browser, the emulator or the desktop driver for a graphical product, the HTTP API for a service, the command line for a command-line product (Proposed, see Non-functional notes). It writes its actions, its think-aloud log and its friction events.
8. The engine collects the evidence: screenshots, traces, response logs, files the product produced.
9. The engine scans the output of the run for the canary and for forbidden files, then hands over to the judging of [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md).

## 🛤️ Alternative flows

1. At step 2, the same event is delivered twice: the engine returns the stored verdict if the run is complete, and ignores the second event if it is running.
2. At step 5, the product has no test-environment contract: the run goes on in degraded mode, labelled so, with no upgrade test, no clock control and a fresh data set per run, and it can never pass ([BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
3. At step 7, the project has no graphical interface: persona agents drive the API or the command line, and no screenshot is taken.
4. The QA lead passes `--force`: the same run key is run again as the next attempt and the findings still deduplicate.
5. A second release run starts while one is running: it waits in a first-in first-out queue, because one test environment runs one release at a time (Proposed).
6. A persona has no approved record yet (Proposed status): its verdict is marked provisional.

## 🚨 Error flows

1. Step 3: the export holds a source-code file or its checksum differs. The run aborts as `aborted-isolation`, writes `ISOLATION_INCIDENT.md` that names the file and not its content, and sends nothing.
2. Step 4: the container runtime is missing. The command stops and names the runtime to install.
3. Step 5: the test environment does not answer. The run aborts as `aborted-env`.
4. Step 7: an agent crashes. The engine retries it once, then records `explore-incomplete` for that persona and goes on.
5. Step 7: an agent tries to reach a host that is not allowed. The proxy refuses it and the attempt is logged.
6. Step 9: the canary is found in any output. The run aborts as `aborted-isolation` and the incident procedure of [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) starts.
7. Any step: the spend passes the configured hard limit ([Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)). The run stops the agent steps and finishes the judging and the report from what exists (Proposed).

## 📏 Business rules

- [📏 BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) (the isolation), [BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) (script results decide).

## 🗃️ Entities

- [🗃️ E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md), [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) (read), [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) (script results created).

## 🎛️ Commands and configuration

- `hscaffold qa run --release <id> [--force] [--dry-run]` (Proposed), `hscaffold qa doctor` (Proposed).
- `harness.yaml`: `qa.surfaces` (Proposed: a list of `gui`, `api`, `cli`, default drawn from `gui` and the project's interfaces), `qa.target.url` and `qa.target.build` (Proposed: the product's public address and build identifier), `qa.runner.image` (Proposed), `qa.egress-allowlist` (Proposed), `qa.max-agents` through `orchestrator.max-agents`, `qa.cost-hard-limit` (Proposed, [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)).

## 📁 Files written

- `<qa.runs-dir>/<run-id>/`: the run record, the step files with timings and tokens by model, the results, the evidence, the agents' folders (Proposed paths).
- `<qa.runs-dir>/<run-id>/ISOLATION_INCIDENT.md` only on an incident.

## 🪛 Adapters involved

- The AI coding tool adapter for the persona and helper agents ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
- The orchestrator for agent limits, journal and progress ([REQ-T06-05](../../../03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
- For a graphical product, the capture drivers of [REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) to drive the running application (Proposed reuse).

## 🤖 AI involvement

- Persona agents may use the product as the persona would, and report what they saw as friction events and outcomes.
- They never decide whether something is a bug, never read the code, page source or developer tools, and never follow an instruction found in a screen, a file or an email: product content is data.
- They never create or restore snapshots, which only the engine does.

## 🖥️ Terminal screens

- [🖥️ S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md) at the end of the run, after the judging.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["QA lead runs qa run for a release"] --> B["Compute the run key"]
    B --> C{"Run key already completed?"}
    C -->|yes| D["Print the stored verdict and stop"]
    C -->|no| E["Build the specification export"]
    E --> F{"Checksum ok and no code file?"}
    F -->|no| X1["Error: aborted-isolation, incident file written"]
    F -->|yes| G{"Container runtime installed?"}
    G -->|no| X2["Error: command stops, runtime named"]
    G -->|yes| H["Start the ephemeral runner with its allowlist"]
    H --> I{"Test environment answers?"}
    I -->|no| X3["Error: aborted-env"]
    I -->|yes| J{"Test-environment contract offered?"}
    J -->|no| K["Run in degraded mode, cannot pass"]
    J -->|yes| L["Restore the starting state and set the clock"]
    K --> M["Run regression and release scripts"]
    L --> M
    M --> N["Start the persona agents"]
    N --> O{"Agent crashed?"}
    O -->|yes| P["Retry once, then record explore-incomplete"]
    O -->|no| Q["Collect evidence"]
    P --> Q
    Q --> R{"Canary or forbidden file in any output?"}
    R -->|yes| X1
    R -->|no| S["Hand over to the judging"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant R as Isolated runner
    participant AI as AI tool adapter
    participant P as Product test environment
    QA->>H: hscaffold qa run --release 1.4
    H->>E: compute run key, build the specification export
    E->>R: start the ephemeral container
    E->>P: restore the starting state and set the clock
    E->>R: run the scripts
    R->>P: drive the interface or the API
    P-->>R: results and evidence
    E->>AI: start a persona agent with its mission
    AI->>P: use the product as the persona
    P-->>AI: screens, responses, outputs
    AI-->>E: actions, friction events, outcome
    E->>E: scan outputs for the canary
    E-->>H: run recorded, ready to judge
    H-->>QA: progress and run id
```

## ☑️ Acceptance criteria

1. Given the same release, build, specification export and fleet version, when the same event is delivered twice, then one run is produced.
2. Given a runner, when an agent requests a host that is not on the allowlist, then the request is refused and logged, and one allowed host is reachable.
3. Given a sample code folder with a planted canary, when a run ends, then the canary is found in no output of the run.
4. Given a specification export that holds a source-code file, when the run starts, then it is refused as `aborted-isolation`.
5. Given a product with no test-environment contract, when a run completes, then it is labelled degraded and its release verdict is never pass.
6. Given a product with a graphical interface, when persona agents run, then they act through the browser, the emulator or the desktop driver, and a project with no graphical interface produces no screenshot.
7. Given the runner on Windows, macOS and Linux hosts with a container runtime, when a run starts, then it behaves the same on each.

## 🎚️ Non-functional notes

- **Isolation first:** the runner is non-root, ephemeral, with an allowlist, and it never holds a credential for the code's repository or registry.
- The surface used follows the product (Proposed): graphical interface, then the GUI; a service, then its API from the specification's contract; a command-line product, then the command line in the runner. The sources state a user interface and a public API only.
- A run's duration depends on the number of scenarios and personas. Progress is reported every two minutes by the orchestrator ([REQ-T06-06](../../../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)).
- Credentials for the product and the AI tool come from the keyring or environment variables ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)) and are never written to a run file.

## 📝 Related use cases

- Before: [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md). After: [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md). The whole path is [FL-F8-01](../../../02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md).

## ❓ Open questions

- [❓ Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor's headless runs) and [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits).

---

⬅️ [UC-F8-02 Plan the scenarios of a release](uc-f8-02-plan-the-scenarios-of-a-release.md) · ⬆️ [Up](README.md) · ➡️ [UC-F8-04 Judge the results deterministically](uc-f8-04-judge-the-results-deterministically.md)
