🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-09 Convert existing specifications to the engine's format

# 📝 UC-F2-09 Convert existing specifications to the engine's format

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) or a [U01](../../../01-users/personas/u01-team-lead.md) whose project already has specifications, one page per item with an ID, in any layout, runs `hscaffold adopt --specs` (Proposed name). The layout is read through its [specification profile](../data/e-f2-05-specification-profile.md): a built-in one, such as the engine's own layout, or one the person confirmed ([BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)). The engine rewrites every page into the shape `hscaffold` would have given it had the project started with it: the folders, the templates' sections and their order, the icons, the status line, the breadcrumb, the Contents and the footer. Every ID, every sentence and every link is kept ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

`hscaffold spec check` passes on the whole folder with every check on, and nobody can tell from the format that the project did not start with the engine. Only the IDs keep their history.

## ⚡ Trigger

The command `hscaffold adopt --specs`, run after the engine is installed ([UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md)). Phase P9 (T9.79), used again in P10 (T10.06).

## ⏰ Frequency

Once per project, and again whenever a branch begun before the conversion brings a page in the old format. A page already converted is left as it is ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🛫 Preconditions

- The specifications folder exists, and its pages hold one item each, with an ID ([BR-F4-01](../../f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- The layout is described by a built-in spec profile or by a profile of the project the person confirmed, in the mode `convert` ([E-F2-05](../data/e-f2-05-specification-profile.md)). None matches: [UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) drafts one first.
- Each page kind the engine has no template for has one in the folder of `specs.templates`, with its ID prefix ([BR-F4-06](../../f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- The specifications folder has no uncommitted change. A ticket's uncommitted page is converted in that ticket's own change, never by this run.

## 🛬 Postconditions

- **Succeeded:** every page is in the engine's format or listed with its reason, the conversion map (`.hscaffold/imports/specs.json`, Proposed) gives each old path its new path, every link of the repository to a moved page is rewritten, and the report is written.
- **Failed or refused:** no file changed.

## 👣 Main flow

1. The person runs `hscaffold adopt --specs`.
2. The engine reads every page through the spec profile and finds its kind from the profile's kinds: the path pattern and the ID pattern of each.
3. It matches each section of the page with the template's: by its heading, without its icon and its case, then by the section map of the spec profile, which names the headings worded differently.
4. It renders each page from its template, moving each section's text unchanged. A section of the template the source does not fill reads "To be specified" (Proposed) and is listed in the report: nothing is invented ([BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
5. It works out each page's path in the engine's layout, and every link of the repository to a moved page, in the specifications, the tickets, the documentation and the code.
6. It compares source and result: the same set of IDs, and every sentence, table row and diagram of the source present in the result.
7. `hscaffold` shows the preview: the counts per kind, the pages it cannot convert, the sections left to specify, and the files whose links change ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
8. The person confirms.
9. The engine backs up every file it replaces, writes the pages, the map and the links, and runs `hscaffold spec check` ([UC-F4-03](../../f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
10. `hscaffold` prints the report and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: dry run.** `--dry-run` stops after the preview and exits with `0`.
- **A2, from step 1: one folder.** `--path <folder>` converts one folder, so that a large project can be reviewed in parts. The links to it are rewritten in the whole repository.
- **A3, from step 3: a section fits no section of the template.** It is kept whole, in its place, and listed. It is never dropped. The person adds it to the project's template or to the section map of the spec profile.
- **A4, from step 2: a branch brings old pages later.** The command converts only those, with the same map, so the branch merges with no conflict of format.
- **A5, from step 7: non-interactive.** With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1`.

## 🚨 Error flows

- **E1, step 2: a page fits no kind of the profile, or a kind has no template.** The page, or the kind and its pages, are listed, nothing is written and the exit code is `2`.
- **E2, step 2: two pages hold one ID.** Both are named, nothing is written and the person decides which keeps it ([BR-F4-02](../../f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **E3, step 6: a sentence or an ID of the source is missing from the result.** The page is named, nothing is written and the exit code is `1`.
- **E4, step 9: a write fails.** The backups are restored, the file is named and the exit code is `1`.

## 📏 Business rules

[BR-F2-01](../business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-09](../business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F4-01](../../f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-03](../../f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-06](../../f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).

## 🗃️ Entities

[E-F2-05](../data/e-f2-05-specification-profile.md), [E-F4-01](../../f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../f04-specifications/data/e-f4-02-specification-id.md), [E-F2-03](../data/e-f2-03-adoption-report.md) (the report has its shape).

## 🎛️ Commands and configuration

- `hscaffold adopt --specs [--profile <name|file>] [--path <folder>] [--dry-run] [--yes]` (Proposed).
- `harness.yaml`: `specs.folder`, `specs.templates`, `specs.checks`.

## 📁 Files written

The pages and READMEs of the specifications folder, the links of any file of the repository to a moved page, the conversion map, the backups (`.hscaffold/backups/<timestamp>/`) and the report.

## 🪛 Adapters involved

None: the conversion is a script of the engine and makes no network call.

## 🤖 AI involvement

None. No agent rewrites a page, so the conversion gives the same result each time and its losslessness can be checked. A layout no built-in profile describes is read through a profile an agent drafted and the person confirmed ([UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md)), before the conversion starts. An agent may fill a section left to specify afterwards, in a ticket.

## 🖥️ Terminal screens

[S-F3-01](../../f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (the preview has the same shape), [S-F2-03](../screens/s-f2-03-adoption-report.md) (the report has the same shape).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold adopt with --specs"] --> B{"Every kind has a template, every ID once?"}
    B -->|no| E1["Listed, nothing written, exit 2"]
    B -->|yes| C["Match the sections, render the pages"]
    C --> D["Work out the new paths and the links"]
    D --> F{"Every ID and sentence kept?"}
    F -->|no| E3["Page named, nothing written, exit 1"]
    F -->|yes| G["Show the preview"]
    G -->|"dry run"| A1["Stop, exit 0"]
    G --> H{"Confirmed?"}
    H -->|no| N["Nothing written"]
    H -->|yes| I["Back up, write pages, map and links"]
    I --> J["Run spec check, print the report"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Adoption module
    participant F as Repository
    P->>H: hscaffold adopt --specs
    H->>E: convert
    E->>F: read every page and every link
    E->>E: render, move, compare source and result
    E-->>H: preview
    H-->>P: counts, sections to specify, files to change
    P->>H: confirm
    H->>E: apply
    E->>F: back up, write pages, map and links
    E->>F: spec check
    H-->>P: report, exit 0
```

## ☑️ Acceptance criteria

1. Given a folder of pages in another format, when the conversion is confirmed, then `hscaffold spec check` passes on it with every check on, a section left to specify counting as filled and listed in the report (Proposed).
2. Given the source and the result, when they are compared, then the set of IDs is the same and every sentence, table row and diagram of the source is in the result.
3. Given a page that moved, when the run ends, then no relative link of the repository leads to its old path.
4. Given a kind with a project template, when its pages are converted, then they have that template's sections.
5. Given a converted folder, when the command runs again, then no file changes.
6. Given a branch that adds one page in the old format, when the command runs on it, then only that page and the links to it change.
7. Given a section that fits no template section, when the run ends, then it is in the page and in the report.
8. Given `--dry-run`, or a refusal, when the command ends, then no file changed.
9. Given two sample layouts, one read through a built-in profile and another through a confirmed profile, when both are converted, then criteria 1 to 8 hold for each, and the engine holds no code of its own for either layout.

## 🎚️ Non-functional notes

- A large project may hold over ten thousand pages: the conversion is tested on a folder of that size, and its duration is recorded in the report (Proposed).
- Paths use forward slashes on every system.

## 📝 Related use cases

[UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md), [UC-F2-08](uc-f2-08-import-a-bmad-or-openspec-project.md), [UC-F2-10](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md), [UC-F4-03](../../f04-specifications/use-cases/uc-f4-03-check-the-specifications.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-08 Import a BMAD or OpenSpec project](uc-f2-08-import-a-bmad-or-openspec-project.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-10 Carry the open tickets of another harness over](uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)
