🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F8-01 QA run of a release

# 🔀 FL-F8-01 QA run of a release

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The QA run of a release, end to end: personas and scenarios from the specifications, an isolation check, the run against the product, the verdicts, the report with the filed bugs, and the replay of a bug once it is fixed.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Release declared: manifest and build"] --> B["Draw the personas"]
    B --> C{"Every persona cites existing specifications?"}
    C -->|no| X1["Error: persona refused, fix the records"]
    C -->|yes| D["Compile the scenarios of the delta"]
    D --> E{"Compilation valid and reproducible?"}
    E -->|no| X2["Error: compile-failed, command fails over the limit"]
    E -->|yes| F["Isolation check"]
    F --> G{"Allowlist, canary and export all ok?"}
    G -->|no| X3["Error: fix the runner, no run starts"]
    G -->|yes| H["Run key computed"]
    H --> I{"Run already completed for this key?"}
    I -->|yes| J["Print the stored verdict"]
    I -->|no| K["Run scripts and persona agents"]
    K --> L{"Environment, isolation ok during the run?"}
    L -->|no| X4["Error: run aborted, nothing filed"]
    L -->|yes| M["Judge: rerun failures, triage, fingerprints"]
    M --> N["Verdicts per persona and for the release"]
    N --> O["Render the report and file through the adapter"]
    O --> P{"Filing succeeded?"}
    P -->|no| X5["Error: resumable stop, report kept"]
    P -->|yes| Q["Team fixes a bug"]
    Q --> R["Replay the bug on the new build"]
    R --> S{"Script passes?"}
    S -->|yes| T["Proposal to close the item"]
    S -->|no| U["Item stays open with one more occurrence"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant AI as AI tool adapter
    participant R as Isolated runner
    participant P as Product test environment
    participant PM as Project-management adapter
    QA->>H: qa personas, then qa scenarios
    H->>E: specifications and manifests
    E->>AI: persona and scenario agents
    AI-->>E: personas, scenarios, scripts
    QA->>H: qa doctor
    H->>R: probe allowlist and canary
    QA->>H: qa run
    H->>E: compute the run key
    E->>R: start the runner
    R->>P: scripts and persona agents
    P-->>R: results and evidence
    E->>E: judge and fingerprint
    E->>PM: file and deduplicate
    E-->>QA: run report
    QA->>H: qa replay fingerprint
    H->>R: run the stored script
    R->>P: restore and run
    P-->>QA: fails or passes
```

## 👣 Steps

1. The QA lead draws the personas from the specifications: [UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
2. The engine compiles the scenarios of the release's delta from its manifest and the previous one: [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md).
3. The QA lead runs `hscaffold qa doctor` (Proposed) to prove the allowlist, the canary and the specification export ([BR-F8-04](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
4. The engine runs the fleet against the running product in its isolated runner: [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md).
5. The engine judges the results with scripts and a separate triage: [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md).
6. The engine renders the run report ([S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md)) and files each finding through the project-management adapter: [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).
7. Once a developer fixes a bug, anyone replays it from its fingerprint: [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
8. The next run of the release reports the replayed bug as passing and proposes to close its item.

## 🚨 Errors

- A persona or a scenario that cites no existing specification is refused at its step. The records that are valid are kept, so a fix is a small re-run.
- A failed isolation check stops the flow before any agent starts. The check names the control that failed.
- A run aborted for the environment or an isolation incident files nothing and sends no finding. A person fixes the cause and runs again, and the same run key makes it an attempt, not a duplicate.
- A filing that fails midway is resumable: the ledger knows what was filed, and running the report again files only the rest.
- The product has no test-environment contract: the run completes degraded and cannot pass.
- The spend reaches a configured hard limit ([Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)): agent steps stop, and the judging and report finish from what exists.

## ❓ Open questions

- [❓ Q9](../../../07-questions/q9-cursor-headless-runs.md) (a fleet run on Cursor) and [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (limits on tokens and money).

---

⬆️ [Up](README.md)
