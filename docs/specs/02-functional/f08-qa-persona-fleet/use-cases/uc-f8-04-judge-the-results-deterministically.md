🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-04 Judge the results deterministically

# 📝 UC-F8-04 Judge the results deterministically

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The engine turns the results of a run into verdicts with scripts and fixed rules. A separate triage step classifies each failure, and an agent's finding becomes a bug only once a script reproduces it.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

Per-persona verdicts and a release verdict that are the same for the same inputs, and a list of classified findings, none of them decided by the agent that ran the test.

## ⚡ Trigger

The end of `hscaffold qa run` ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)), or `hscaffold qa judge --run <run-id>` (Proposed) to judge a recorded run again.

## ⏰ Frequency

Once per run, and again when a rule of the triage changes.

## 🛫 Preconditions

- A run is recorded with its script results, outcomes, friction events and evidence ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)).
- The test environment is available to restore, or the run is degraded.

## 🛬 Postconditions

- Success: each failure has a class, a severity and a fingerprint, each persona has a verdict, the release has a status, and all are written to the run folder.
- Failure: the judging is repeatable. A step that fails leaves the recorded results untouched.

## 👣 Main flow

1. The engine reads the script results of the run.
2. For each failed script, the engine restores the starting state and runs it again, at most twice. A script that fails three times out of three is a real failure ([BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).
3. For each persona agent finding (an `unexpected-result` friction event, for example), the engine asks for a script that reproduces it, or a deterministic check of the same expectation, and runs it on a fresh restore. A finding with no reproducing script stays a usability candidate.
4. A triage agent that ran no test reads the evidence files and classifies each failure with the decision tree below. The engine applies the hard rules to its answer.
5. The engine computes the fingerprint of each finding ([E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)) and the severity from the table of the rules.
6. The engine computes the per-persona verdicts and the release status from the findings ([E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)).
7. The engine writes the verdicts and the classified findings, then continues with the reports of [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).

The classification follows these questions in order:

1. Reproduced by a script on a fresh restore? If not, a script failure that disappears is flaky and an exploration-only observation is a usability candidate.
2. Is our own script, simulator or fixture wrong? Then it is a test defect.
3. Is the specification item in the release manifest? If not, it is "not yet delivered".
4. Is the specification clear about the expected result? If not, it is an ambiguity.
5. Is the rule from a specification or decision? Then it is a bug. A baseline rule (good practice the specifications do not state) is a usability issue.

## 🛤️ Alternative flows

1. At step 2, a script passes on the second run only: the engine looks at whether the business outcome differed between the attempts. If it did, it is a bug with `intermittent: true`. If only timing or rendering differed, it is a test defect, and a script flaky twice in five runs is quarantined: it still runs and can create no finding until it is fixed.
2. At step 3, a saved journey script breaks but the specifications did not change: the engine asks a persona agent to do the mission again. If it succeeds another way, the script is stale (test defect). If it fails, the failure goes on as a candidate bug.
3. At step 6, the run is degraded: the status cannot be pass.
4. At step 6, a persona has no delivered specification item: its verdict is `not-applicable`.

## 🚨 Error flows

1. Step 2: the product cannot be restored. The run is `aborted-env` and keeps its results.
2. Step 4: the triage agent output is not valid. The engine retries once with the errors, then records the failure as `triage-failed` and leaves it unclassified (it never defaults to a bug).
3. Step 4: the agent answers "bug" with no specification citation, or cites code. The engine refuses it: a bug without a specification line is not a bug ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)).
4. Step 4: the agent classifies on the strength of its own judgement alone, with no script. The engine downgrades it to a usability issue ([BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).
5. Step 6: a verdict rule input is missing. The engine reports it and does not guess a verdict.

## 📏 Business rules

- [📏 BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) (verdicts come from scripts), [BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) (a bug cites its specification), [BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) (the triage reads evidence files only).

## 🗃️ Entities

- [🗃️ E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) (created), [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) (created), [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) (read).

## 🎛️ Commands and configuration

- `hscaffold qa judge --run <run-id>` (Proposed); the same step runs inside `hscaffold qa run`.
- `harness.yaml`: `qa.retries` (Proposed, default 2), `qa.quarantine-after` (Proposed, default flaky twice in five runs), `qa.step-budget-ratio` (Proposed, default 1.5, the share of steps over a persona's expectation that records extra steps).

## 📁 Files written

- `<qa.runs-dir>/<run-id>/verdicts.json` and `<qa.runs-dir>/<run-id>/findings/<fingerprint>.json` (Proposed paths).
- The findings ledger `<qa.ledger-dir>/<fingerprint>.json`, written only by the engine (Proposed).

## 🪛 Adapters involved

- The AI coding tool adapter for the triage agent and, for graphical products, a judge of the usability rubric (Proposed).
- No project-management call yet: filing is [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).

## 🤖 AI involvement

- The triage agent may classify and propose a severity from evidence files.
- It never ran the test it classifies, never creates a bug on judgement alone, never names code, and never decides a verdict.
- An agent that judges usability may only produce usability issues, never bugs.

## 🖥️ Terminal screens

- [🖥️ S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md), whose verdict lines come from this step.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Read the script results of the run"] --> B{"A script failed?"}
    B -->|no| H
    B -->|yes| C["Restore and run again, at most twice"]
    C --> D{"Fails three times out of three?"}
    D -->|yes| F["Real failure, send to triage"]
    D -->|no| E{"Business outcome differs between attempts?"}
    E -->|yes| G["Bug marked intermittent"]
    E -->|no| T1["Test defect, quarantine rule applied"]
    A --> I{"Agent finding with a reproducing script?"}
    I -->|no| U["Usability candidate only"]
    I -->|yes| F
    F --> J["Triage agent classifies from evidence"]
    J --> K{"Output valid?"}
    K -->|no| X1["Error: triage-failed, left unclassified"]
    K -->|yes| L{"Bug cites a specification line?"}
    L -->|no| X2["Error: refused, not a bug"]
    L -->|yes| M["Fingerprint and severity"]
    G --> M
    T1 --> M
    U --> M
    M --> H["Compute persona verdicts and release status"]
    H --> N{"Run degraded?"}
    N -->|yes| O["Status cannot be pass"]
    N -->|no| P["Write verdicts and findings"]
    O --> P
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant P as Product test environment
    participant AI as AI tool adapter
    QA->>H: hscaffold qa run (judging step)
    H->>E: read the results
    loop each failed script
        E->>P: restore the starting state
        E->>P: run the script again
        P-->>E: result
    end
    E->>AI: classify the failures from the evidence files
    AI-->>E: classes and severities
    E->>E: apply the hard rules and fingerprint
    E->>E: compute persona verdicts and release status
    E-->>H: verdicts and findings
    H-->>QA: run report
```

## ☑️ Acceptance criteria

1. Given labelled sample failures, when they are triaged, then each is classified as the decision tree says.
2. Given the same inputs, when the judging runs twice, then the verdicts are identical.
3. Given a finding from an agent with no reproducing script, when it is judged, then it is a usability candidate and never a bug.
4. Given a bug answer with no specification line, when it is checked, then it is refused.
5. Given a script that fails three times out of three, when it is judged, then it is a real failure sent to triage.
6. Given a degraded run, when its status is computed, then it is never pass.
7. Given an open critical bug on a delivered item, when the release status is computed, then it is blocked.

## 🎚️ Non-functional notes

- Judging is plain code with a bounded number of agent calls, the same on the three systems. Re-running the judging on a recorded run needs no product when no failure needs a restore.
- No secret is quoted in a finding: redaction happens in [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md) before any upload, and logs hold no typed value.

## 📝 Related use cases

- Before: [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md). After: [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md).

## ❓ Open questions

None.

---

⬅️ [UC-F8-03 Run the fleet against a test environment](uc-f8-03-run-the-fleet-against-a-test-environment.md) · ⬆️ [Up](README.md) · ➡️ [UC-F8-05 Report bugs and usability issues](uc-f8-05-report-bugs-and-usability-issues.md)
