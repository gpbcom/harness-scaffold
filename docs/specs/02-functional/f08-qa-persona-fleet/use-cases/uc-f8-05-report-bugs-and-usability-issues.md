🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F8-05 Report bugs and usability issues

# 📝 UC-F8-05 Report bugs and usability issues

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The engine writes the run report and files each bug, usability issue and ambiguity through the project-management adapter, deduplicated by fingerprint, each citing its specification and carrying the command that replays it.

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

The product team finds, in its own project-management tool, one item per distinct problem with its specification line, its steps and its evidence, and the same problem seen again adds an occurrence and files nothing new.

## ⚡ Trigger

The end of the judging ([UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)), or `hscaffold qa report --run <run-id> [--dry-run]` (Proposed, named as in the design this module is drawn from).

## ⏰ Frequency

Once per run.

## 🛫 Preconditions

- The findings of the run are classified and fingerprinted ([UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)).
- A project-management adapter is configured and its credentials are in the keyring or the environment ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)), or the file sink is chosen.
- For a bug, its specification citation exists ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)).

## 🛬 Postconditions

- Success: each new finding is a filed item with its fingerprint stored, each known finding has one more occurrence, the ledger and the report are written, and nothing carries a secret.
- Failure: the report and the ledger are written, the items not filed are listed, and a re-run files only what is missing.

## 👣 Main flow

1. The engine reads the ledger and asks the adapter for the current state of each item filed earlier, so that closed, "won't fix" and duplicate decisions of the team are followed.
2. For each finding, the engine looks up its fingerprint in the adapter ([BR-F8-05](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
3. A fingerprint with an item gets an occurrence added. A fingerprint seen passing on two consecutive builds gets a proposal to close. A fingerprint closed earlier that fails again is reopened, or a new item is linked to it.
4. A new fingerprint becomes a new item built from the bug report template ([E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)): the expectation with the quoted specification line, the actual behaviour, the steps with the script, the evidence links, the rule and the scenario, the fingerprint, and the replay command.
5. Before any upload, the engine redacts tokens, cookies, authorisation headers and passwords in text, traces and screenshots.
6. The engine counts the new items. When the cap is reached (default 50), it files the top ones by severity and impact and flags `report-cap-reached`.
7. The engine renders the run report ([S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md)) with the counts, the coverage, the findings, the verdicts, and the cost by stage and model, and writes the ledger.
8. The engine prints the report.

## 🛤️ Alternative flows

1. At step 2, no project-management adapter is configured: the engine files to the file sink, a folder of Markdown and JSON files in the run folder, and says so.
2. `--dry-run`: the engine files to the file sink and the project-management tool is not called.
3. At step 3, the item was closed by the team as "won't fix": the finding is not reopened and the report lists it.
4. At step 4, the finding is a test defect: it is listed in the report and never filed on the product's board (Proposed).
5. At step 4, the finding is an ambiguity: it is filed for the product owner, as a question, not as a bug.

## 🚨 Error flows

1. Step 2: the tool is unreachable. The engine retries with a growing delay, then stops the filing as resumable and keeps the report.
2. Step 2: the credential is missing or lacks the right to create items. The engine names the credential and how to set it ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)) and files nothing.
3. Step 4: the bug has no specification citation. The engine refuses to file it ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)) and lists it as unclassified.
4. Step 5: the redaction cannot be sure of a file. The engine leaves the file out of the upload and links its local path instead.
5. Step 6: more items than the cap. The extra ones stay in the ledger as unfiled and the report says so.
6. Any step: a write other than through the adapter or the file sink is attempted. It is refused ([BR-F8-05](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).

## 📏 Business rules

- [📏 BR-F8-05](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) (filing through the adapter), [BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) (the citation), [BR-F8-02](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) (only script-reproduced bugs).

## 🗃️ Entities

- [🗃️ E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) (created, updated), [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) (read).

## 🎛️ Commands and configuration

- `hscaffold qa report --run <run-id> [--dry-run]` (Proposed).
- `harness.yaml`: `project-management` (the adapter and its project), `qa.sink` (Proposed: `adapter` or `file`), `qa.max-new-items` (Proposed, default 50), `qa.labels` (Proposed, a prefix for the fingerprint label or field, default `qa-fp-`).

## 📁 Files written

- `<qa.runs-dir>/<run-id>/REPORT.md` and, for the file sink, `<qa.runs-dir>/<run-id>/sink/` (Proposed paths).
- `<qa.ledger-dir>/<fingerprint>.json`, committed with the project (Proposed).
- Items in the project-management tool.

## 🪛 Adapters involved

- The project-management adapter: [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [REQ-T04-01](../../../03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md). The fleet needs find by fingerprint, create, add an occurrence, propose a close, reopen and read the status of an item. Which of them the interface already has is for T4 to state (Proposed).
- The Git host adapter only if the file sink is committed by a person.

## 🤖 AI involvement

- An agent may write the summary text of the report from its numbers.
- It never changes a verdict, a severity or a count, never files an item itself, and never sees a credential.

## 🖥️ Terminal screens

- [🖥️ S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Read findings and the ledger"] --> B{"Adapter configured and not a dry run?"}
    B -->|no| C["Use the file sink"]
    B -->|yes| D{"Credential present with the right to create?"}
    D -->|no| X1["Error: credential named, nothing filed"]
    D -->|yes| E["Sync the state of earlier items"]
    C --> F
    E --> F["For each finding, look up its fingerprint"]
    F --> G{"Item exists?"}
    G -->|yes| H["Add an occurrence, propose close or reopen"]
    G -->|no| I{"Bug with a specification citation?"}
    I -->|no| X2["Error: refused and listed as unclassified"]
    I -->|yes| J{"New items under the cap?"}
    J -->|no| K["Keep in the ledger, flag report-cap-reached"]
    J -->|yes| L["Redact secrets"]
    L --> M{"Redaction sure?"}
    M -->|no| N["Leave the file out, link its local path"]
    M -->|yes| O["Create the item"]
    N --> O
    O --> P{"Tool reachable?"}
    P -->|no| X3["Error: retry, then resumable stop"]
    P -->|yes| Q["Store fingerprint in the ledger"]
    H --> Q
    K --> R
    Q --> R["Render the report"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor QA as QA lead
    participant H as hscaffold
    participant E as Engine
    participant PM as Project-management adapter
    QA->>H: hscaffold qa report --run id
    H->>E: load findings and ledger
    E->>PM: read the status of earlier items
    PM-->>E: statuses
    loop each finding
        E->>PM: find by fingerprint
        alt item found
            E->>PM: add an occurrence
        else new
            E->>E: redact secrets
            E->>PM: create the item with its specification line
            PM-->>E: reference
        end
    end
    E->>E: write the ledger and REPORT.md
    E-->>H: report
    H-->>QA: run report screen
```

## ☑️ Acceptance criteria

1. Given two runs on the same inputs, when both are reported, then the same items are filed once with the same fingerprints and the second run files nothing new.
2. Given a token planted in a sample evidence file, when the item is filed, then the token is absent from the filed text and the uploaded files.
3. Given the cap set to 2 and five failing scenarios, when the report is made, then two items are filed and the report says the cap was reached.
4. Given no project-management adapter, when the report is made, then the items are written to the file sink and the report says so.
5. Given a finding with no specification line, when it is filed, then it is refused.
6. Given an item the team closed as "won't fix", when the finding fails again, then it is not reopened.
7. Given each filed item, when it is read, then it names the command that replays it ([UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)).

## 🎚️ Non-functional notes

- The filing is resumable and does nothing twice, so it is safe to run again after a network failure.
- The token for the tool should only create and update the fleet's items (Proposed, the write-only credential of the design). No credential is written to the configuration, the ledger or a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- Filing speed follows the tool's rate limits, which the adapter respects.

## 📝 Related use cases

- Before: [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md). After: [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). The tool's side of the filing is covered by [UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) for customer issues.

## ❓ Open questions

None.

---

⬅️ [UC-F8-04 Judge the results deterministically](uc-f8-04-judge-the-results-deterministically.md) · ⬆️ [Up](README.md) · ➡️ [UC-F8-06 Replay a reported bug](uc-f8-06-replay-a-reported-bug.md)
