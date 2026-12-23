🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-01 Draw the personas from the specifications

# 📝 UC-F8-01 Draw the personas from the specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The QA lead has the fleet draw one persona for each kind of user the product's specifications describe, each as a validated record that cites the specification items it uses. The personas are the product's own, never the tool's.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

A persona inventory of the product, every persona tied to existing specification items, ready to be played black-box by the agents of a run.

## ⚡ Trigger

`hscaffold qa personas` (Proposed command name), on a project whose `qa` module is switched on.

## ⏰ Frequency

Once when the fleet is first set up, then each time the user personas or the roles of the specifications change.

## 🛫 Preconditions

- The `qa` module is listed under `modules` in `harness.yaml`.
- The project has specifications in its `specs.root` folder, with its user personas in `01-users/personas/` ([BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- An AI coding tool is installed and signed in, and the person has its headless mode available ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## 🛬 Postconditions

- Success: one `E-F8-01` record per persona is written under the folder named by `qa.personas-dir`, each citing existing specification IDs, and the command prints the list.
- Failure: no persona is written for a refused record. The records that were valid are kept, and the command exits non-zero with the refused ones named.

## 👣 Main flow

1. The QA lead types `hscaffold qa personas`.
2. The engine reads `harness.yaml`, checks that the module is on, and indexes the specification IDs of the project ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) tells how the IDs are listed).
3. The engine starts a read-only agent through the AI coding tool adapter. It can read the specification folder only and cannot write outside its output folder ([BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
4. The agent reads the personas and every role the specifications mention, and writes one record per kind of user: its name in the specifications, the specification items it uses, how it reaches the product, its skill, its language, its device and its vocabulary.
5. The agent also lists the indirect personas: people or systems that never use the product's interface but receive its outputs or send it inputs. Each is marked `kind: indirect` and is played by a stand-in, not by an interface agent (Proposed).
6. The engine validates every record against [E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md): a persona with no specification reference, or citing an ID that does not exist, is refused.
7. The engine writes the valid records and prints the inventory with the count of specification items each persona uses.

## 🛤️ Alternative flows

1. At step 2, the project has no personas folder: the agent draws the personas from the roles named in the other specification pages, and says so in its output (Proposed).
2. At step 3, the AI coding tool has no headless mode (Cursor, [Q9](../../../07-questions/q9-cursor-headless-runs.md)): the command stops with the degradation reported, and the QA lead may write the records by hand, which the same validation checks.
3. At step 7, records already exist: the engine keeps each persona's `id`, updates its fields, and lists the added and the retired personas. An id never changes once written.
4. The QA lead passes `--dry-run`: the engine prints the inventory and writes nothing.

## 🚨 Error flows

1. Step 2: `qa` is not in `modules`. The command prints that the module is off and the line to add, and writes nothing.
2. Step 4: the agent returns text that is not valid YAML. The engine retries it once with the parse error, then reports `agent-output-invalid` and keeps the previous records.
3. Step 6: a record cites a specification ID that does not exist. The engine names the persona and the ID and refuses the record (the model raises `SEQaPersonaUnknownSpecRef`, Proposed name).
4. Step 6: a record cites no specification at all. The engine refuses it.
5. Step 3: the agent tries to read outside the specification folder. The tool's deny rules stop it and the engine records the attempt in the log.

## 📏 Business rules

- [📏 BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md): the agent sees the specifications only.
- [📏 BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): every item the fleet produces cites a specification, here the persona's `spec-refs`.
- [📏 BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): a role the specifications do not state is not invented.

## 🗃️ Entities

- [🗃️ E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) (created or updated).

## 🎛️ Commands and configuration

- `hscaffold qa personas [--dry-run]` (Proposed).
- `harness.yaml`: `modules` (the `qa` entry), `specs.root`, `qa.personas-dir` (Proposed, default `qa/personas`), `qa.surfaces` (Proposed, see [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)).

## 📁 Files written

- `<qa.personas-dir>/<persona-id>.yaml`, one per persona, in the project, versioned with it.
- `<qa.personas-dir>/index.yaml`, the inventory with the specification bundle checksum it was drawn from (Proposed).

## 🪛 Adapters involved

- The AI coding tool adapter, in headless read-only mode ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).
- No Git host or project-management call.

## 🤖 AI involvement

- The agent may read the specifications, and write the persona records and the inventory.
- It must never read the code, invent a role the specifications do not state, or search the web: web research on how such people work is left out of the first release (Proposed).
- Its output is validated by the engine and never trusted as it is.

## 🖥️ Terminal screens

None: the command prints a plain table of personas and specification counts, and the full run report is [S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["QA lead runs qa personas"] --> B{"qa module on?"}
    B -->|no| E1["Error: module off, nothing written"]
    B -->|yes| C["Index the specification IDs"]
    C --> D{"AI tool has a headless mode?"}
    D -->|no| E2["Error: degradation reported, records written by hand"]
    D -->|yes| F["Start the read-only agent"]
    F --> G["Agent writes persona records"]
    G --> H{"Valid YAML?"}
    H -->|no| I["Retry once with the parse error"]
    I --> J{"Valid now?"}
    J -->|no| E3["Error: agent-output-invalid, old records kept"]
    J -->|yes| K
    H -->|yes| K{"Every record cites existing specification IDs?"}
    K -->|no| E4["Error: record refused and named"]
    K -->|yes| L{"Dry run?"}
    L -->|yes| M["Print the inventory only"]
    L -->|no| N["Write records and index"]
    N --> O["Print the inventory"]
    E4 --> N
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant AI as AI tool adapter
    QA->>H: hscaffold qa personas
    H->>E: load harness.yaml and index specification IDs
    E->>AI: start a read-only agent on the specification folder
    AI-->>E: persona records
    E->>E: validate each record against E-F8-01
    alt a record is invalid
        E-->>H: refuse it and name the missing ID
    end
    E->>E: write valid records and the index
    E-->>H: inventory
    H-->>QA: table of personas
```

## ☑️ Acceptance criteria

1. Given a sample project with specifications and a personas folder, when `hscaffold qa personas` runs, then one record is written per persona and each cites at least one specification ID that exists, on Windows, macOS and Linux.
2. Given an agent output that cites the ID `UC-X9-99` which is not in the specifications, when it is validated, then that record is refused, its persona and the ID are named, and the valid records are still written.
3. Given a record with an empty `spec-refs`, when it is validated, then it is refused.
4. Given `--dry-run`, when the command runs, then nothing is written and the inventory is printed.
5. Given records already written, when the command runs again on unchanged specifications, then every `id` is unchanged and the files are byte-identical.
6. Given the agent attempts to read a file outside the specification folder, when it runs, then the read is denied and the run log names it.

## 🎚️ Non-functional notes

- Runs in minutes, as one agent call. The records are plain YAML, identical on the three systems (UTF-8, `\n` line ends).
- The command needs no product running and no credential beyond the AI tool's own sign-in.

## 📝 Related use cases

- Next: [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), which uses the personas.
- [📝 UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) checks the specifications the personas cite.

## ❓ Open questions

- [❓ Q9](../../../07-questions/q9-cursor-headless-runs.md) (a fleet run on Cursor).

---

⬆️ [Up](README.md) · ➡️ [UC-F8-02 Plan the scenarios of a release](uc-f8-02-plan-the-scenarios-of-a-release.md)
