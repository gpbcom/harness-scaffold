🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-05 Specify existing code from the code

# 📝 UC-F4-05 Specify existing code from the code

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) or a [U02](../../../01-users/personas/u02-developer.md) brings code written before its specification under the specifications: the engine inventories the code of one owner with the scanners of the project's language packs, writes a coverage file, and the pages the code lacks are created from the templates and drawn from the code, then checked.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

For one owner (a capability `F<n>` or `T<nn>`), every route, job, event, state and screen of its code is covered by pages, a technical design page, or a decision that leaves it out, every missing page exists in the specifications' shape marked "(Proposed)" and "drawn from the code", and `hscaffold spec retro check` prints nothing.

## ⚡ Trigger

The command `hscaffold spec retro inventory --owner <owner>` then `skeleton`, `new` and `check` (Proposed names), or the workflow that runs them for one or several owners; the gate of [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md) also points to it when it refuses an item.

## ⏰ Frequency

Once per owner when code predates its specification, then rarely: the gate keeps new code specified ([BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).

## 🛫 Preconditions

- The specifications folder exists ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)) and holds the owner's folder, with its README.
- The project lists at least one language pack, and each pack declares its retro-spec scanners ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
- Every code folder has an owner: by the IDs its items cite, or by `specs.owners` (Proposed key, a map from a folder to an owner), decided by a person. An item with no owner is `unowned`.

## 🛬 Postconditions

- **Success:** `docs/harness/retro-specs/coverage/<owner>.md` has one row per item, each with a valid **Covered by** cell ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)); every page created is marked `🔄 drawn from the code`; `check` prints nothing.
- **Failure or stop:** the pages and filled rows already written stay, and a second run continues without creating a second page for an action that has one.

## 👣 Main flow

1. The persona runs `hscaffold spec retro inventory --owner F3`.
2. The engine asks each language pack of the project for its scanners, reads the code folders of the pack, and lists one item per route, job, event, state or screen, with its file, its line and the specification IDs it cites.
3. The engine assigns each item its owner: the owner its citations name most, else the longest folder of `specs.owners` above it, else `unowned`.
4. The persona runs `hscaffold spec retro skeleton --owner F3`: the engine writes the coverage file once, one row per item with its evidence link and an empty **Covered by** cell. It never overwrites a file.
5. For each distinct action, the persona, or an agent following the owner brief, creates the missing pages with `hscaffold spec new` ([UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)), one business rule per validation or limit the code enforces, one entity per stored record, one use case per action.
6. The page is filled from the code, every section of its template. A fact the code shows but no specification or decision states is written "(Proposed)", and a point the code cannot settle goes to a question page ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
7. The persona fills each **Covered by** cell with the IDs of the pages, a technical design page with its anchor, or a decision that leaves the item out.
8. The persona runs `hscaffold spec retro check --owner F3` until it prints nothing.

## 🛤️ Alternative flows

- **2a. A pack scans a kind the project does not use.** The kind lists no item, and the coverage file says which kinds were scanned.
- **2b. A kind no pack scans.** The coverage file lists it as "not scanned", so that a missing scanner is never read as "all specified" ([BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).
- **4a. The coverage file exists.** `skeleton` keeps it and adds only the rows of items that are new.
- **5a. Whole owner by an agent run.** The orchestrator runs a writer agent, then a reviewer agent per owner ([UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)), and the person confirms the result.
- **7a. The item is no user or business action.** The cell holds `🛠️ technical: [page](link#anchor)`.
- **7b. A decision leaves the item out.** The cell holds `🚫 not specified: D<n>`.

## 🚨 Error flows

- **1a. The owner names no folder of the specifications.** The command refuses, names the folders it knows, and creates none (exit code 2, Proposed).
- **2c. A source file cannot be parsed.** The item is reported as "unreadable" with its file, the other files are scanned, and the coverage file keeps a row for the file.
- **5b. The page cannot be created.** See [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md); the row stays empty and `check` prints it.
- **8a. A cell names an ID that does not exist, or a row is stale.** `check` prints the file, the row and the reason.

## 📏 Business rules

[BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).

## 🗃️ Entities

[E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md), [E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

## 🎛️ Commands and configuration

- `hscaffold spec retro inventory [--owner <owner>] [--json]`, `skeleton --owner <owner>`, `check [--owner <owner>] [--summary]`, and `hscaffold spec new` for the pages (all Proposed names).
- `harness.yaml`: `specs.owners` (a map from a code folder to an owner), `specs.retro.folder` (default `docs/harness/retro-specs`), `languages` (each pack's scanners come from it), all Proposed keys.

## 📁 Files written

- `<specs.retro.folder>/coverage/<owner>.md`, the new pages with their navigation and Contents rows. The code is never changed.

## 🪛 Adapters involved

- **Language packs:** each pack supplies the scanners of its frameworks and the folders it scans ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)). The Python pack's scanners read Python routes (Proposed: FastAPI), jobs, events and state enumerations; the TypeScript pack's read routes and screens (Proposed: the router files of its framework). Which pack scans which kind is set in the ticket T3.08 (Proposed).
- No Git host or project-management adapter. Git is read only for the gate.

## 🤖 AI involvement

An agent may write and review the pages of an owner. It reads the code before each page, writes only in the specifications and the coverage file, never changes the code, never commits or pushes, and never treats the code as a decision: what the code shows and nothing states is "(Proposed)" ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🖥️ Terminal screens

[S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) for the final check. The inventory prints one tab-separated line per item.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run inventory for an owner"] --> B{"Owner has a folder?"}
    B -->|no| B1["Error: name the known folders"]
    B1 --> X1["Exit code 2"]
    B -->|yes| C["Each pack lists its scanners"]
    C --> D["Scan the code folders"]
    D --> E{"File parses?"}
    E -->|no| E1["Report the item as unreadable"]
    E -->|yes| F["List routes, jobs, events, states, screens"]
    E1 --> F
    F --> G{"A kind has no scanner?"}
    G -->|yes| G1["List the kind as not scanned"]
    G -->|no| H["Assign each item its owner"]
    G1 --> H
    H --> I{"Coverage file exists?"}
    I -->|no| I1["Write the skeleton"]
    I -->|yes| I2["Add rows of new items only"]
    I1 --> J["Create each missing page with spec new"]
    I2 --> J
    J --> K{"Page created?"}
    K -->|no| K1["Error: row stays empty"]
    K -->|yes| L["Fill the page from the code, Proposed where stated by none"]
    K1 --> M
    L --> M["Fill each Covered by cell"]
    M --> N["Run retro check"]
    N --> O{"Prints nothing?"}
    O -->|no| P["Fix the empty, invalid or stale rows"]
    P --> N
    O -->|yes| Q["Owner specified, wait for confirmation"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant K as Language packs
    participant F as Specifications folder
    Persona->>H: hscaffold spec retro inventory --owner F3
    H->>E: inventory
    E->>K: scanners of each pack
    K-->>E: items with file, line, cited IDs
    E-->>Persona: one line per item
    Persona->>H: hscaffold spec retro skeleton --owner F3
    H->>F: write coverage file once
    Persona->>H: hscaffold spec new and fill pages
    H->>F: pages drawn from the code
    Persona->>H: hscaffold spec retro check --owner F3
    H->>E: check coverage and pages
    E-->>Persona: findings, or nothing
```

## ☑️ Acceptance criteria

1. Given a sample Python project with three routes and no specification, when `inventory` runs, then it lists three items of kind route, each with its file and line.
2. Given a sample TypeScript project with two screens, when `inventory` runs, then it lists two items of kind screen.
3. Given an inventory, when `skeleton` runs twice, then the second run overwrites nothing and keeps the cells already filled.
4. Given a coverage row with an empty **Covered by** cell, when `check` runs, then it prints the file and the row.
5. Given a cell that names an ID no page holds, when `check` runs, then it prints the reason.
6. Given a page created for an item, when the page is opened, then its status is `🔄 drawn from the code` and it keeps every section of its template in order.
7. Given a kind no installed pack scans, when `skeleton` runs, then the coverage file lists it as not scanned.
8. Given an item whose owner is unknown, when `inventory` runs, then its owner is `unowned` until `specs.owners` names one, and paths with backslashes on Windows give the same items as on Linux.

## 🎚️ Non-functional notes

- The scanners only read: they run no project code and make no network call.
- 10 000 source files are scanned in under 60 seconds (Proposed).
- The coverage file keeps the code's evidence, so the pages cite IDs, never code lines.

## 📝 Related use cases

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md), [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (scanning an existing project at adoption), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) (screen specifications drawn from the code).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md): whether one project may combine several language packs; the inventory is written to work with several, each scanning its own folders (Proposed).

---

⬅️ [UC-F4-04 Generate the specifications from the interview record](uc-f4-04-generate-the-specifications-from-the-interview-record.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-06 Gate the code a change adds](uc-f4-06-gate-the-code-a-change-adds.md)
