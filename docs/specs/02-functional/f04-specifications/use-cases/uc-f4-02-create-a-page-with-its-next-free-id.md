🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-02 Create a page with its next free ID

# 📝 UC-F4-02 Create a page with its next free ID

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U02](../../../01-users/personas/u02-developer.md) adds one specification page to the folder: the tool copies the template of its kind, gives the page the next free ID, writes its breadcrumb and footer, and adds its row to the Contents of its folder.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

A new page exists in the right folder, with the next free ID of its kind and owner, its template unchanged below its title, its navigation in place and its row in its folder's Contents, ready to be filled.

## ⚡ Trigger

The command `hscaffold spec new <kind> --owner <owner> --title "<title>"`, run by a person or by an agent (Proposed name, as in the phase P3).

## ⏰ Frequency

Many times a day while a project is specified. Agents also run it, one page at a time or in a batch file.

## 🛫 Preconditions

- The specifications folder exists ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- The kind is one of `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `nfr`, `d`, `q` (Proposed list, one per template of [D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)) and the owner is a capability `F<n>` or `T<nn>` whose folder exists.
- For `uc`, `fl`, `br`, `e` and `s` the owner is a functional capability; for `req` and `i` a technical one.

## 🛬 Postconditions

- **Success:** one new file exists whose ID is the highest one of its kind and owner plus one. Its previous page links to it, it links back, and its row is in the Contents of its folder README with the status `⬜`.
- **Failure:** no page, no navigation change and no Contents row is written, and the ID is not taken.

## 👣 Main flow

1. The persona runs `hscaffold spec new br --owner F4 --title "Copies are masked"`.
2. `hscaffold` reads `specs.folder` and finds the template of the kind: the project's override if there is one, else the shipped one ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
3. The engine locks the allocation of IDs for the folder.
4. It reads every ID in the folder, takes the highest number of the kind and owner, and adds one ([E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md)). The ID is never one a page held before ([BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
5. It builds the file name from the ID and the title (`br-f4-08-copies-are-masked.md`), in the folder of that kind.
6. It writes the page: the template unchanged below the title, the status `⬜ to specify`, the breadcrumb, and the footer ([BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)).
7. It links the previous page to the new one and adds its row to the Contents of the folder README.
8. It releases the lock and prints `<ID> <path>`.

## 🛤️ Alternative flows

- **1a. Several pages at once.** The persona gives `--batch <file.json>` with one object per page (kind, owner, title); the pages are created in order under one lock, and the command prints one line each.
- **2a. No title given in a non-interactive run.** The command stops with its usage and exit code 2 (Proposed).
- **4a. A page was deleted.** Its number stays a gap and the next page takes the number after the highest one still on disk or in the recorded IDs (see the open question).
- **6a. A page drawn from the code.** With `--from-code` (Proposed) the status is `🔄 drawn from the code` ([UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).

## 🚨 Error flows

- **2b. The kind is unknown.** The command lists the kinds and exits 2.
- **2c. The owner has no folder.** The command names the folder it expected and creates none: a new folder is a decision of the person ([BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- **3a. Another run holds the lock.** The command waits up to a timeout (`specs.lock-timeout-s`, Proposed), then stops and names the holder.
- **6b. The write fails.** The ID is not taken, nothing else is written, and the reason is printed.
- **7a. The Contents of the folder README cannot be parsed.** The page is not created, and the command names the line to fix.

## 📏 Business rules

[BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md).

## 🗃️ Entities

[E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md).

## 🎛️ Commands and configuration

- `hscaffold spec new <kind> --owner <owner> --title "<title>" [--flow <folder>] [--batch <file.json>]` (Proposed).
- `harness.yaml`: `specs.folder`, `specs.templates`, `specs.lock-timeout-s` (Proposed).

## 📁 Files written

- The new page, the previous page of its folder (its next link), the folder README (its Contents row). Nothing outside `specs.folder`.

## 🪛 Adapters involved

- None: the command is deterministic.

## 🤖 AI involvement

Agents may run the command to create pages, and then fill them. They never number a page or write a navigation link by hand, never rename or renumber a page, and never create a folder.

## 🖥️ Terminal screens

None: the command prints one line per page, `<ID> <path>`.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec new"] --> B{"Kind known?"}
    B -->|no| B1["Error: list the kinds"]
    B1 --> X1["Exit code 2"]
    B -->|yes| C{"Owner folder exists?"}
    C -->|no| C1["Error: name the folder expected"]
    C1 --> X2["Exit code 2, nothing created"]
    C -->|yes| D["Find the template: override or shipped"]
    D --> E{"Lock free?"}
    E -->|no| E1["Wait up to the timeout"]
    E1 --> E2{"Still held?"}
    E2 -->|yes| X3["Error: name the holder, stop"]
    E2 -->|no| F["Read the IDs of the folder"]
    E -->|yes| F
    F --> G["Next number of the kind and owner"]
    G --> H["Write the page from the template"]
    H --> I{"Write succeeds?"}
    I -->|no| I1["Error: reason, ID not taken"]
    I1 --> X4["Nothing else written"]
    I -->|yes| J["Link the previous page"]
    J --> K{"Contents parsed?"}
    K -->|no| K1["Error: name the line to fix"]
    K1 --> X5["Page not created"]
    K -->|yes| L["Add the Contents row"]
    L --> M["Release the lock, print ID and path"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    Persona->>H: hscaffold spec new br --owner F4 --title "..."
    H->>E: create page
    E->>F: lock IDs
    E->>F: read IDs and the template
    F-->>E: highest number, template
    E->>E: next ID, file name
    E->>F: write page, link previous page, add Contents row
    E->>F: unlock
    E-->>H: ID and path
    H-->>Persona: BR-F4-08 and its path
```

## ☑️ Acceptance criteria

1. Given a folder whose last business rule of F4 is `BR-F4-07`, when `hscaffold spec new br --owner F4 --title "X"` runs, then the new page is `BR-F4-08` and its file name starts `br-f4-08-`.
2. Given the page created in criterion 1, when `hscaffold spec check` runs, then it passes ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
3. Given two runs started at the same time for the same kind and owner, when both finish, then their IDs differ and neither is lost.
4. Given an unknown kind, when the command runs, then it creates nothing and exits with 2.
5. Given an owner with no folder, when the command runs, then it creates no folder and names the one expected.
6. Given a batch file of three pages, when the command runs, then three consecutive IDs are given in the file's order, on Windows, macOS and Linux.
7. Given the project overrides `business-rule.md`, when a rule is created, then the page has the override's sections.

## 🎚️ Non-functional notes

- Allocation is under a lock and is safe when several agents create pages at once.
- File names use forward-slash paths in the output and are valid on every system (no reserved Windows names, at most 100 characters, Proposed).

## 📝 Related use cases

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) (before), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) (after), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (pages drawn from the code), [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (a plan names the pages it creates).

## ❓ Open questions

None for the flow. The rule that an ID of a deleted page is not reused is [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md); how a deleted ID is remembered (the file system alone, or a record of retired IDs) is a choice of the ticket T3.06 (Proposed: a record kept beside the folder README).

---

⬅️ [UC-F4-01 Create the specifications folder](uc-f4-01-create-the-specifications-folder.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-03 Check the specifications](uc-f4-03-check-the-specifications.md)
