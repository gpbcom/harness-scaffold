🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-06 Gate the code a change adds

# 📝 UC-F4-06 Gate the code a change adds

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The done check of a change, or a person, gates the code a change adds: every route, job, event, state or screen the change adds must be specified, and the check refuses it, with its file and line, when it is not. It never fails on code the change leaves alone.

## 👤 Personas

[U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U05](../../../01-users/personas/u05-product-owner.md).

## 🎯 Goal

No change adds an unspecified item. The legacy code, specified or not, never blocks a change.

## ⚡ Trigger

The command `hscaffold spec retro gate --base <ref> [<file>...]` (Proposed name), run by the done check of a ticket ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), wired in the phase P5 by T5.08), by a hook, by CI, or by hand.

## ⏰ Frequency

On every ticket and every pull request that changes source files.

## 🛫 Preconditions

- The specifications folder exists, and the coverage files of the owners already specified are present.
- The base, the development branch of the project, is readable by Git (`git.development-branch`, Proposed key; for a project on plain Git, the local branch).
- The language packs of the changed files declare their scanners.

## 🛬 Postconditions

- **Success:** exit code 0 and no output: every added item is specified.
- **Failure:** exit code 1 and one line per added item that is not specified, with its kind, name, file and line. A base that cannot be read stops the gate with exit code 2, and never passes it.

## 👣 Main flow

1. The persona, or the done check, runs `hscaffold spec retro gate --base <ref>` on the changed source files.
2. The engine reads the changed files from Git (or the files named).
3. For each file, it asks the pack of its language to scan the file in the working tree and the same file at the base.
4. An item is **added** when the file at the base does not define an item of the same kind and name.
5. For each added item the engine checks that it is specified: its code cites an ID that resolves, or the coverage file of its owner has its row with a valid **Covered by** cell ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
6. The engine prints one finding per added item that is not specified.
7. The engine exits 0 when none, 1 otherwise.

## 🛤️ Alternative flows

- **3a. A file is new.** Every item of the file counts as added.
- **3b. A file moved.** Its items count as added in the new place, so the new place is checked.
- **3c. A file no pack scans.** It is skipped, and the report says "no scanner for this file", so the gap is visible.
- **5a. An item is not specified yet but the change adds its page.** The page and its coverage row count when they are in the same change.

## 🚨 Error flows

- **2a. The base cannot be read** (no remote, shallow checkout, no network). The gate stops with a message naming the base and exit code 2: it never passes by default.
- **3d. A changed file cannot be parsed.** The finding says so with the file, and the change fails until it parses.
- **5b. The cell is invalid or the ID does not exist.** The item counts as not specified, and the finding names the reason.

## 📏 Business rules

[BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md).

## 🗃️ Entities

[E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md).

## 🎛️ Commands and configuration

- `hscaffold spec retro gate [--base <ref>] [<file>...]` (Proposed).
- `harness.yaml`: `specs.retro.gate` (on or off, on by default, Proposed), `git` (the development branch used as the base).

## 📁 Files written

None: the gate only reads the working tree, the base and the coverage files.

## 🪛 Adapters involved

- The language packs' scanners. The Git host adapter is not called: the base is read with Git only, so the gate works on plain Git.

## 🤖 AI involvement

None: the gate is deterministic, and no agent judges an item. An agent that is refused runs [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) for the item.

## 🖥️ Terminal screens

[S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), with the gate's findings in the same report.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run the gate on the changed files"] --> B{"Base readable?"}
    B -->|no| B1["Error: name the base"]
    B1 --> X1["Exit code 2, never passes"]
    B -->|yes| C["For each changed file"]
    C --> D{"A pack scans it?"}
    D -->|no| D1["Report: no scanner for this file"]
    D1 --> J
    D -->|yes| E{"File parses?"}
    E -->|no| E1["Finding: file cannot be parsed"]
    E1 --> J
    E -->|yes| F["Scan the file now and at the base"]
    F --> G["Items added: kind and name not at the base"]
    G --> H{"Added item specified?"}
    H -->|yes| J["Next file"]
    H -->|no| I["Finding: kind, name, file and line"]
    I --> J
    J --> K{"More files?"}
    K -->|yes| C
    K -->|no| L{"Any finding?"}
    L -->|no| M["Print nothing, exit code 0"]
    L -->|yes| N["Print the findings, exit code 1"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant G as Git
    participant K as Language pack
    Persona->>H: hscaffold spec retro gate --base origin/develop
    H->>E: gate
    E->>G: changed files, and each file at the base
    G-->>E: files
    E->>K: scan the file now and at the base
    K-->>E: items of each
    E->>E: added items, coverage and cited IDs
    E-->>H: findings
    H-->>Persona: findings and exit code
```

## ☑️ Acceptance criteria

1. Given a change that adds a route with no cited ID and no coverage row, when the gate runs, then it exits 1 and prints the route's kind, name, file and line.
2. Given a change that adds a route whose code cites an existing ID, when the gate runs, then it exits 0.
3. Given a change that leaves an unspecified legacy route alone, when the gate runs, then it exits 0.
4. Given a change that adds the route and its coverage row with a valid cell, when the gate runs, then it exits 0.
5. Given a base the gate cannot read, when it runs, then it exits 2 and names the base.
6. Given a file moved to another folder, when the gate runs, then its items are judged in the new place.
7. Given a changed file no pack scans, when the gate runs, then the report names it and the exit code is not changed by it.
8. Given the same change on Windows, macOS and Linux, when the gate runs, then the findings are the same.

## 🎚️ Non-functional notes

- Reads the changed files only: the cost grows with the change, not with the project.
- The gate runs without a Git host, so it works on plain Git.

## 📝 Related use cases

[UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (specify what the gate refuses), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (the done check that calls it), [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md).

## ❓ Open questions

None for the gate. In P3 it is a command; the done check calls it only once P5 builds it (T5.08).

---

⬅️ [UC-F4-05 Specify existing code from the code](uc-f4-05-specify-existing-code-from-the-code.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-07 Collect the findings of a retro-spec run](uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)
