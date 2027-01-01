🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-02 Plan the scenarios of a release

# 📝 UC-F8-02 Plan the scenarios of a release

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold qa run`, `hscaffold qa scenarios`, `qa.compile-failure-max-pct`, `qa.manifests-dir`, `qa.scenarios-dir`.

## 📑 Summary

For one release, the QA lead has the engine compile the scenarios that test exactly what the release declares delivered, each citing the specification it checks. What the release does not declare is "not yet delivered" and is never a bug.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

A set of scenarios that covers exactly the delta between this release and the previous one, byte-identical when compiled twice from the same inputs.

## ⚡ Trigger

`hscaffold qa scenarios --release <id>`, or the first step of `hscaffold qa run` ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)).

## ⏰ Frequency

Once per release, and again when the specification text of a delivered item changes.

## 🛫 Preconditions

- The personas exist ([UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)).
- A release manifest exists for the release, listing the specification IDs the build delivers (a contract of the fleet beside [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md), T8.01). The previous release's manifest exists, or the release is the first.
- The specifications are in the project.

## 🛬 Postconditions

- Success: scenarios are written for the delta, each valid and citing its specification, and the items the manifest does not list are recorded as "not yet delivered" in the coverage view only.
- Failure: a scenario that fails its checks stays out, the specification ID is marked `compile-failed`, and the command fails if more than a configured share of the delta failed (Proposed: 20 per cent, `qa.compile-failure-max-pct`).

## 👣 Main flow

1. The QA lead types `hscaffold qa scenarios --release 1.4`.
2. The engine reads both manifests and computes the delta: the specification IDs delivered now and not before, and those whose text changed between the two specification bundles.
3. For each rule the specifications state about the delta, the engine finds the existing accepted scenarios. A scenario whose specification text is unchanged is kept for regression.
4. For each rule with no scenario, or whose text changed, the engine starts a scenario compiler agent through the AI tool adapter. It gets the rule, the specification text and the persona, and nothing from the code ([BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
5. The agent writes one positive scenario for the rule and, where the rule forbids something, one negative scenario. Each `then` line cites the specification it comes from ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)).
6. The engine validates each scenario against [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md): a schema that holds, a citation on every `then`, fixtures and a clock declared, no dependence on another scenario.
7. The engine has a second agent write the script of each valid scenario for the product's surface (see [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) for the surfaces), lints it, and stores it with status `candidate`.
8. The engine writes the scenarios in a stable order and prints the counts by persona and kind.

## 🛤️ Alternative flows

1. At step 4, the specification is ambiguous or silent on the expected result: the agent writes an `ambiguity` instead of a script, the engine records a finding of kind ambiguity for the product owner, and the affected scenarios stay `draft` ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
2. At step 2, the release is the first one: the delta is the whole manifest.
3. At step 5, the rule is a permission rule: the agent writes a role by action table and the script is a parameterised check over it.
4. A specification item is in the delta but the manifest lists a later release for it: it is "not yet delivered" and gets no scenario.

## 🚨 Error flows

1. Step 2: the manifest is invalid against its schema. The command stops and names the line.
2. Step 2: the manifest cites a specification ID that does not exist. The command stops and names the ID.
3. Step 6: a scenario has a `then` with no citation. The engine asks the agent again, at most twice, then marks the specification `compile-failed`.
4. Step 7: a script fails lint or collection. The engine retries the writer twice, then marks the scenario `compile-failed`.
5. Step 8: two compilations of the same inputs differ. The engine fails the command, because compilation must be reproducible ([BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) applies to the scripts it produces).

## 📏 Business rules

- [📏 BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): every scenario cites its specification.
- [📏 BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md): the agents read the specifications and the manifest only.
- [📏 BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): what a scenario checks is judged by a script.

## 🗃️ Entities

- [🗃️ E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) (created), [E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) (read).

## 🎛️ Commands and configuration

- `hscaffold qa scenarios --release <id> [--dry-run]`.
- `harness.yaml`: `qa.manifests-dir` (Proposed, where release manifests are kept), `qa.scenarios-dir` (Proposed), `qa.compile-failure-max-pct` (Proposed).

## 📁 Files written

- `<qa.scenarios-dir>/<release>/<scenario-id>.yaml`, and the script beside it under `<qa.scripts-dir>/<release>/`.
- Permission matrices as `permissions-<area>.yaml` in the same folder.

## 🪛 Adapters involved

- The AI coding tool adapter, headless, with a compiler agent and a writer agent.
- The language pack of the script's language, for the lint of generated scripts.

## 🤖 AI involvement

- The agents may compile scenarios and write scripts from the specifications.
- They must never guess an expected result: an ambiguity is reported, not decided.
- They use only the names the specifications give: screen names, field labels, command names, API paths. No selector, table or file of the code.

## 🖥️ Terminal screens

None: the command prints a plain table of scenarios by persona and kind. The run report ([S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md)) shows the coverage.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["QA lead runs qa scenarios for a release"] --> B{"Manifest valid and IDs exist?"}
    B -->|no| E1["Error: manifest refused, command stops"]
    B -->|yes| C["Compute the delta against the previous release"]
    C --> D{"Rule has an accepted scenario with unchanged text?"}
    D -->|yes| K["Keep it for regression"]
    D -->|no| F["Compiler agent writes the scenario"]
    F --> G{"Specification clear on the expected result?"}
    G -->|no| H["Record an ambiguity, scenario stays draft"]
    G -->|yes| I{"Valid, every then cites a specification?"}
    I -->|no| J{"Retries left?"}
    J -->|yes| F
    J -->|no| E2["Error: compile-failed for that item"]
    I -->|yes| L["Writer agent writes the script"]
    L --> M{"Script passes lint and collection?"}
    M -->|no| N{"Retries left?"}
    N -->|yes| L
    N -->|no| E2
    M -->|yes| O["Store scenario as candidate"]
    K --> P["Write scenarios in stable order"]
    H --> P
    O --> P
    P --> Q{"Two compilations identical?"}
    Q -->|no| E3["Error: not reproducible, command fails"]
    Q -->|yes| R["Print counts by persona and kind"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant AI as AI tool adapter
    QA->>H: hscaffold qa scenarios --release 1.4
    H->>E: read both manifests and the specifications
    E->>E: compute the delta
    loop each rule of the delta
        E->>AI: compile the scenario (specification text only)
        AI-->>E: scenario or ambiguity
        E->>E: validate schema and citations
        E->>AI: write the script
        AI-->>E: script
        E->>E: lint and collect
    end
    E->>E: write scenarios in stable order
    E-->>H: counts and failures
    H-->>QA: table of scenarios
```

## ☑️ Acceptance criteria

1. Given two sample manifests, when the scenarios are compiled, then they cover exactly the delta and no item the manifest does not list.
2. Given a scenario with a `then` that cites no specification, when it is validated, then it is refused and the agent is asked again at most twice.
3. Given the same manifests and specifications, when the compiler runs twice, then the written scenarios are byte-identical, on Windows, macOS and Linux.
4. Given a specification item planned for a later release, when the delta is computed, then no scenario is written for it and a bug is never raised for it.
5. Given an ambiguous specification, when the agent reports it, then an ambiguity finding is recorded and the scenario stays `draft`.
6. Given a rule that forbids an action, when it is compiled, then a negative scenario exists beside the positive one.

## 🎚️ Non-functional notes

- Compilation is one agent call per rule, run in parallel under `orchestrator.max-agents` ([REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)). Cost limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).
- Scenario files are UTF-8 with `\n` line ends and sorted keys, so they are identical on the three systems.

## 📝 Related use cases

- Before: [UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). After: [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md).

## ❓ Open questions

- [❓ Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (limits on tokens and money of a fleet run).

---

⬅️ [UC-F8-01 Draw the personas from the specifications](uc-f8-01-draw-the-personas-from-the-specifications.md) · ⬆️ [Up](README.md) · ➡️ [UC-F8-03 Run the fleet against a test environment](uc-f8-03-run-the-fleet-against-a-test-environment.md)
