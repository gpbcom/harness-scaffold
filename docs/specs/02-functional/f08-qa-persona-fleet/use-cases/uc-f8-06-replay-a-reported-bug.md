🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-06 Replay a reported bug

# 📝 UC-F8-06 Replay a reported bug

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Anyone on the team replays a reported bug from its fingerprint or its filed item: the stored script runs again against a restored environment and prints its result.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

To see the bug fail the same way as reported, or to see it pass on a fixed build, without reading the run again.

## ⚡ Trigger

`hscaffold qa replay <fingerprint>` (Proposed), or `hscaffold qa replay --item <reference>` (Proposed).

## ⏰ Frequency

Each time a developer or a tester wants to reproduce or confirm a bug, often after a fix.

## 🛫 Preconditions

- The finding is in the ledger with its script, its scenario and the build it was seen on.
- The product is running in a test environment, at the address given by `qa.target.url` or `--target <url>` (Proposed).
- The isolation checks pass, unless the replay is allowed outside the runner (Proposed: `--local`, with a warning).

## 🛬 Postconditions

- Success: the script's result is printed and recorded as a replay of the finding, with the build it ran against.
- Failure: nothing in the ledger changes, and the reason is printed.

## 👣 Main flow

1. The tester types `hscaffold qa replay bug-5c0d2f19a7e3b641`.
2. The engine reads the finding from the ledger and checks that its script and its scenario still exist.
3. The engine starts the runner as for a run ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)) with the same fixtures and the same clock as the scenario.
4. The engine restores the environment to the starting state of the scenario.
5. It runs the stored script once, against the target build.
6. It prints the result: the failed `then` line with its specification quotation, the evidence paths, and the build.
7. The engine adds the replay to the finding as a dated entry.

## 🛤️ Alternative flows

1. At step 1, the argument is a filed item reference: the engine reads the fingerprint from the item through the project-management adapter.
2. At step 5, the script passes on the build under test: the engine prints "not reproduced on this build" and records a passing replay, which counts towards proposing to close the item ([BR-F8-05](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
3. `--times 3`: the script is run three times, each on a fresh restore, and the engine prints how many failed (Proposed).
4. At step 3, the product has no test-environment contract: the replay is labelled degraded and runs the script against a fresh data set.

## 🚨 Error flows

1. Step 2: the fingerprint is unknown. The command lists the closest fingerprints (Proposed) and exits non-zero.
2. Step 2: the script is missing from the project. The command names the path and stops.
3. Step 4: the environment cannot be restored. The command stops with `aborted-env`.
4. Step 5: the script is in quarantine. The command runs it, prints that it is quarantined, and does not record a verdict on the finding.
5. Step 5: the target answers with a build older than the one the bug was seen on. The command warns and runs on, because the person asked for that address (Proposed).

## 📏 Business rules

- [📏 BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) (the script decides), [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) (the replay uses the same isolation), [BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).

## 🗃️ Entities

- [🗃️ E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) (read, a replay added), [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) (read).

## 🎛️ Commands and configuration

- `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--times <n>] [--local]` (Proposed).
- `harness.yaml`: `qa.target.url`, `qa.ledger-dir` (Proposed).

## 📁 Files written

- The replay entry in `<qa.ledger-dir>/<fingerprint>.json` and the evidence in `<qa.runs-dir>/replay-<fingerprint>-<n>/` (Proposed paths).

## 🪛 Adapters involved

- The project-management adapter, read only, when the argument is an item.
- No AI coding tool: a replay runs a script and starts no agent.

## 🤖 AI involvement

None: a replay is a script run. No agent classifies or reports it.

## 🖥️ Terminal screens

None: the command prints the result lines. The replay command is shown by [S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Tester runs qa replay"] --> B{"Argument is a fingerprint?"}
    B -->|no| C["Read the fingerprint from the filed item"]
    B -->|yes| D
    C --> D{"Finding in the ledger?"}
    D -->|no| X1["Error: unknown fingerprint, closest listed"]
    D -->|yes| E{"Script and scenario exist?"}
    E -->|no| X2["Error: script path named"]
    E -->|yes| F["Start the runner, same fixtures and clock"]
    F --> G{"Environment restored?"}
    G -->|no| X3["Error: aborted-env"]
    G -->|yes| H["Run the stored script"]
    H --> I{"Script fails?"}
    I -->|yes| J["Print the failed line and its specification quote"]
    I -->|no| K["Print not reproduced on this build"]
    J --> L["Record the replay on the finding"]
    K --> L
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor T as Tester
    participant H as hscaffold
    participant E as Engine
    participant PM as Project-management adapter
    participant R as Isolated runner
    participant P as Product test environment
    T->>H: hscaffold qa replay fingerprint
    opt argument is an item
        H->>PM: read the item
        PM-->>H: fingerprint
    end
    H->>E: load the finding and its script
    E->>R: start the runner
    E->>P: restore the starting state
    R->>P: run the stored script
    P-->>R: result
    E->>E: record the replay
    E-->>H: result lines
    H-->>T: failed line or not reproduced
```

## ☑️ Acceptance criteria

1. Given a sample bug, when `hscaffold qa replay <fingerprint>` runs twice on the same build, then it fails the same way both times.
2. Given a build where the sample bug is fixed, when the replay runs, then the script passes and the output says the bug was not reproduced.
3. Given an unknown fingerprint, when the command runs, then it exits non-zero and writes no entry.
4. Given a filed item reference, when it is replayed, then the fingerprint is read from the item and the same script runs.
5. Given a missing script, when the command runs, then it stops and names the path.
6. Given the three systems, when the replay runs, then its output lines are the same apart from paths.

## 🎚️ Non-functional notes

- A replay takes the time of one script plus the restore, usually under a few minutes. It starts no agent and costs no tokens.
- It never writes to the product's project-management tool: a passing replay is evidence for the next run's report, which proposes the close.

## 📝 Related use cases

- Before: [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).

## ❓ Open questions

None.

---

⬅️ [UC-F8-05 Report bugs and usability issues](uc-f8-05-report-bugs-and-usability-issues.md) · ⬆️ [Up](README.md)
