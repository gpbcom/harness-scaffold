🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-10 List what a change touches

# 📝 UC-F4-10 List what a change touches

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md), a [U02](../../../01-users/personas/u02-developer.md) or an agent asks what cites one ID: `hscaffold spec impact <ID>` lists every page, ticket, task, test and file that cites it, from the ID graph. It only reads.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

Before changing an item, the person knows everything that depends on it.

## ⚡ Trigger

The command `hscaffold spec impact <ID>` (Proposed name). Phase P3 (T3.35).

## ⏰ Frequency

Before each change of an existing item, and by the contradiction search ([UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md)).

## 🛫 Preconditions

- The specifications folder exists.
- The ID is allocated ([E-F4-02](../data/e-f4-02-specification-id.md)).

## 🛬 Postconditions

- **Success:** the list is printed and nothing changed.
- **Failure:** an unknown ID is named with the closest IDs.

## 👣 Main flow

1. The person runs `hscaffold spec impact BR-F4-08`.
2. `hscaffold` builds the ID graph from the pages, the ticket folders, the plans, the tests and the code comments.
3. The engine resolves the ID, through the import map if it is a source ID of another tool ([UC-F2-08](../../f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)).
4. `hscaffold` prints the citing items, grouped by kind: pages, tickets, plan tasks, tests, files, with the line of each citation.
5. It exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: JSON.** `--format json` prints the same items as a list of objects.
- **A2, from step 4: nothing cites it.** `hscaffold` prints "Nothing cites BR-F4-08." and exits with `0`.
- **A3, from step 1: several IDs.** The ID may be repeated, and the union is printed.

## 🚨 Error flows

- **E1, step 3: the ID is not allocated.** The command names it, lists the closest IDs and exits with `2`.
- **E2, step 2: a ticket folder is unreadable.** It is named in a warning and the rest is listed.

## 📏 Business rules

[BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-01](../business-rules/br-f4-01-one-page-per-item-with-its-id.md).

## 🗃️ Entities

[E-F4-02](../data/e-f4-02-specification-id.md), [E-F4-01](../data/e-f4-01-specification-page.md).

## 🎛️ Commands and configuration

- `hscaffold spec impact <ID>... [--format text|json]` (Proposed).
- `harness.yaml`: `specs.folder`, `specs.owners` (Proposed).

## 📁 Files written

None.

## 🪛 Adapters involved

None. No network call is made.

## 🤖 AI involvement

None.

## 🖥️ Terminal screens

The list prints as plain lines, page then line then kind, with the layout of [S-F4-01](../screens/s-f4-01-specification-check-report.md) (Proposed).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec impact ID"] --> B["Build the ID graph"]
    B -->|"a folder unreadable"| E2["Warning: folder named"]
    B --> C{"ID allocated?"}
    E2 --> C
    C -->|no| E1["Error: closest IDs, exit 2"]
    C -->|yes| D["Collect pages, tickets, tasks, tests and files that cite it"]
    D --> F{"Anything cites it?"}
    F -->|no| G["Print: nothing cites it, exit 0"]
    F -->|yes| H["Print the items by kind with their lines, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Project files
    P->>H: hscaffold spec impact BR-F4-08
    H->>E: resolve and list
    E->>F: read pages, tickets, plans, tests, code
    F-->>E: citations with lines
    E-->>H: items by kind
    H-->>P: the list, exit 0
```

## ☑️ Acceptance criteria

1. Given an ID cited by two pages, one ticket and one test, when the command runs, then the four items are listed with their lines.
2. Given an ID nothing cites, when the command runs, then it prints "Nothing cites <ID>." and exits `0`.
3. Given an unallocated ID, when the command runs, then it exits `2` and lists the closest IDs.
4. Given `--format json`, when the command runs, then the output is valid JSON with the same items.
5. Given any run, when it ends, then no file changed.

## 🎚️ Non-functional notes

- About 1 000 pages and 500 tickets in under 10 seconds (Proposed).
- Items are sorted by kind, path and line, so two runs print the same text.

## 📝 Related use cases

[UC-F4-03](uc-f4-03-check-the-specifications.md), [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-11](uc-f4-11-propose-a-change-as-a-delta.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-09 Find contradictions across the specifications](uc-f4-09-find-contradictions-across-the-specifications.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-11 Propose a change as a delta](uc-f4-11-propose-a-change-as-a-delta.md)
