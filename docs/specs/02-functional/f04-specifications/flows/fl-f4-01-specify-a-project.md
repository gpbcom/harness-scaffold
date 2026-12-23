🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F4-01 Specify a project

# 🔀 FL-F4-01 Specify a project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A project is specified before it is built: the folder is created from the templates, the pages are created with their IDs and filled, the checks pass, and the owner confirms every "(Proposed)" item. The pages can also be generated from the record of the requirements interview ([F11](../../../02-functional/f11-requirements-interview/README.md), decided by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md), which answers [Q6](../../../07-questions/q6-specification-interview-module.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Start: a project to specify"] --> B["Create the specifications folder"]
    B --> B0{"Folder created?"}
    B0 -->|no| B1["Error: fix harness.yaml or the folder"]
    B1 --> B
    B0 -->|yes| C{"Interview record confirmed?"}
    C -->|yes| D["Generate the pages from INTERVIEW.md"]
    C -->|no| E["Persona writes the pages"]
    D --> F["Create each page with its next free ID"]
    E --> F
    F --> G["Fill every section, mark Proposed what the owner has not stated"]
    G --> H["Run hscaffold spec check"]
    H --> I{"Prints nothing?"}
    I -->|no| J["Fix the blank section, the ID, the link or the flowchart"]
    J --> H
    I -->|yes| K["Owner reviews the Proposed items"]
    K --> L{"Owner confirms?"}
    L -->|no| M["Change the page or open a question"]
    M --> G
    L -->|yes| N["Statuses become specified, specifications ready"]
    N --> O["Tickets are written from the specifications"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Owner as Product owner
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    Owner->>H: hscaffold spec init
    H->>F: folder and templates
    loop For each item of the project
        Owner->>H: hscaffold spec new kind --owner --title
        H->>F: page with its next free ID
        Owner->>F: fill the page
    end
    Owner->>H: hscaffold spec check
    H->>E: run the checks
    E-->>Owner: findings, or nothing
    Owner->>F: confirm the Proposed items
```

## 👣 Steps

1. **Create the folder.** The persona runs `hscaffold spec init` ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)). The folder holds the templates adapted to a developer tool, or the project's overrides ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
2. **Generate from the interview (optional, built in P5).** If the owner has run the interview ([F11](../../../02-functional/f11-requirements-interview/README.md)) and confirmed `INTERVIEW.md`, agents generate the pages from the record ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)). Otherwise this step is the persona writing the answers down.
3. **Create the pages.** For each capability, use case, rule, entity, flow and screen, `hscaffold spec new` creates the page with its next free ID ([UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
4. **Fill the pages.** Every section is filled, in the template's order, with a flowchart and a sequence diagram in every use case and flow; what the owner has not stated is "(Proposed)" or a question ([BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
5. **Check.** `hscaffold spec check` ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) prints nothing before the persona goes on.
6. **Confirm.** The owner reads the "(Proposed)" items and confirms or changes them. A confirmed page takes the status `✅ specified`.
7. **Build.** The tickets are written from the specifications, and nothing they do not state is built ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).

## 🚨 Errors

- **Step 1 fails** (invalid `harness.yaml`, foreign files in the folder, write error): the command names the cause and writes nothing, or lists what it wrote; the persona fixes it and runs it again.
- **Step 3 fails** (unknown kind, owner with no folder, lock held): no ID is taken; the persona fixes the command.
- **Step 5 prints findings:** the persona fixes each, and the loop repeats until the check prints nothing.
- **The owner disagrees at step 6:** the item is changed, or becomes a question page; the page stays "proposed" until confirmed.
- **No confirmed interview record:** the flow runs without step 2, and the persona writes the pages.

## ❓ Open questions

None: [Q6](../../../07-questions/q6-specification-interview-module.md) is answered yes by D30, and the interview is [F11](../../../02-functional/f11-requirements-interview/README.md).

---

⬆️ [Up](README.md) · ➡️ [FL-F4-02 Specify code from the code](fl-f4-02-specify-code-from-the-code.md)
