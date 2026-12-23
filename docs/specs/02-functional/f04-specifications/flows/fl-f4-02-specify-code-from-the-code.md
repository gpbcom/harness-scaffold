🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F4-02 Specify code from the code

# 🔀 FL-F4-02 Specify code from the code

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Code written before its specification is specified from the code: each owner's items are inventoried by the language packs, mapped in a coverage file, the missing pages are drawn from the code and reviewed, the findings of the agents are collected, and from then on the gate refuses any change that adds an unspecified item.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Start: code with no or partial specification"] --> B["Name the owners of the code folders"]
    B --> C["Inventory the items of one owner"]
    C --> D{"Inventory ran?"}
    D -->|no| D1["Error: unknown owner or unreadable files"]
    D1 --> B
    D -->|yes| E["Write the coverage skeleton once"]
    E --> F["Create the missing pages from the templates"]
    F --> G["Draw each page from the code, Proposed where nothing states it"]
    G --> H["Fill every Covered by cell"]
    H --> I["Reviewer agent checks pages against the code"]
    I --> J["Run retro check"]
    J --> K{"Prints nothing?"}
    K -->|no| L["Fix the empty, invalid or stale rows"]
    L --> J
    K -->|yes| M["Collect the findings of the run"]
    M --> N["Person reads the pages and findings"]
    N --> O{"Person confirms?"}
    O -->|no| P["Change the pages, open questions or bugs"]
    P --> G
    O -->|yes| Q["Statuses become specified"]
    Q --> R["The gate refuses unspecified items from now on"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person as Maintainer
    participant H as hscaffold
    participant K as Language packs
    participant O as Orchestrator
    participant A as Writer and reviewer agents
    participant F as Specifications folder
    Person->>H: hscaffold spec retro inventory --owner F3
    H->>K: scanners of each pack
    K-->>H: items
    Person->>H: hscaffold spec retro skeleton --owner F3
    H->>F: coverage file
    Person->>O: run the retro-spec agents for the owner
    O->>A: writer then reviewer
    A->>F: pages drawn from the code
    A-->>O: reports
    O->>H: hscaffold spec retro check, then findings
    H-->>Person: findings page and coverage state
    Person->>F: confirm the pages
```

## 👣 Steps

1. **Name the owners.** A person maps each code folder to the capability that owns it (`specs.owners`, Proposed), as no agent guesses an owner.
2. **Inventory.** `hscaffold spec retro inventory --owner <owner>` lists the items ([UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).
3. **Coverage skeleton.** `skeleton` writes the coverage file once ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
4. **Pages.** The missing pages are created with `hscaffold spec new` ([UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)) and drawn from the code, a fact only the code shows being "(Proposed)" ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)); every use case and flow has its flowcharts ([BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
5. **Review.** A reviewer agent reads each page against the code, fixes it, and runs the check ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
6. **Findings.** The probable bugs, unsourced facts and open questions of the run are collected ([UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
7. **Confirm.** The person reads the pages and the findings, answers the questions and confirms the "(Proposed)" items.
8. **Gate.** From then on `hscaffold spec retro gate` refuses a change that adds an item no page covers ([UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).

## 🚨 Errors

- **An owner names no folder:** the command refuses and lists the known folders; the person decides whether a folder is created.
- **A source file cannot be parsed:** its item is reported "unreadable" and the others are scanned.
- **A kind has no scanner in the packs:** the coverage file lists it "not scanned", so the gap is visible.
- **The check keeps printing rows:** the run stops after the agents' tries and lists them for the person.
- **The agents invent a fact:** the reviewer rewrites it "(Proposed)" or removes it, and the findings list it as unsourced.
- **The gate cannot read its base:** it stops with exit code 2 and never passes.

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md): whether one project combines several language packs, each scanning its own folders.

---

⬅️ [FL-F4-01 Specify a project](fl-f4-01-specify-a-project.md) · ⬆️ [Up](README.md) · ➡️ [FL-F4-03 From a change to its clarifications](fl-f4-03-from-a-change-to-its-clarifications.md)
