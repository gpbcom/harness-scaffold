🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-08 Import a BMAD or OpenSpec project

# 📝 UC-F2-08 Import a BMAD or OpenSpec project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet: `specs.folder`.

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) or a [U01](../../../01-users/personas/u01-team-lead.md) moves a project that is specified with BMAD or OpenSpec onto Harness-Scaffold: `hscaffold adopt --from` reads BMAD's brief, PRD, architecture and ticket tree, or OpenSpec's specifications and changes, and proposes them as pages of the specifications, every source ID kept as an alias. Nothing is overwritten without a backup and a confirmation. BMAD and OpenSpec are read through their built-in [specification profiles](../data/e-f2-05-specification-profile.md), and a project specified with any other method through a profile the person confirmed: `--from` takes a profile's name or a profile file (Proposed) ([BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The project's existing planning documents are pages of the specifications, each with its own ID, each source ID still resolving, and nothing the project owned is lost or silently changed.

## ⚡ Trigger

The command `hscaffold adopt --from bmad|openspec`, or `--from <profile|file>` for another method (Proposed), run in the project's folder, after `hscaffold adopt` ([UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md)) or on its own in a project that has a specifications folder ([UC-F4-01](../../f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)). Phase P7 (T7.11) for BMAD and OpenSpec, and P9 (T9.87) for both and any other method through a spec profile.

## ⏰ Frequency

Once per project moved, and again when the source changed and the team wants the new items. Run again on the same source, it changes nothing for an item already imported ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🛫 Preconditions

- The source folder exists and is readable. The tool only reads it.
- The specifications folder exists, or the person agrees to create it ([UC-F4-01](../../f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- For a project with an AI coding tool set up: an agent may map prose to pages. Without one, only the items the structure of the source states are imported, and the rest is listed as "not imported".

## 🛬 Postconditions

- **Succeeded:** each imported item is a page with its own next free ID ([UC-F4-02](../../f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)) marked "(Proposed)" until the person confirms it ([BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)). The import map (`.hscaffold/imports/<source>.json`) lists each source ID with the ID of the page that took it, and `spec check` and `spec impact` resolve a source ID through it ([UC-F4-10](../../f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)). A report lists what was imported, what was not and why.
- **Failed or refused:** no page and no file changed. A page written before a failure stays whole and is listed in the report.

## 👣 Main flow

1. The person runs `hscaffold adopt --from bmad` (or `--from openspec`) in the project's folder.
2. `hscaffold` detects the source layout from the markers of the spec profiles of the mode `import`, built in or confirmed by the person, and lists what it found: for BMAD the brief, the PRD, the architecture and the ticket tree (epics and stories), for OpenSpec the specifications and the changes.
3. The engine maps each item to a page kind, as the profile's kinds and items say: the brief to a vision page, the PRD's requirements to use cases and business rules, the architecture to technical pages and decisions, each story to a roadmap ticket row, each OpenSpec requirement to a business rule, each OpenSpec change to a change proposal ([E-F4-05](../../f04-specifications/data/e-f4-05-change-proposal.md), [UC-F4-11](../../f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)).
4. An agent, when one is set up, proposes the wording of each page from its source, never from anything else ([BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)). What the source does not state is "(Proposed)" or becomes an open question.
5. The engine allocates each page its next free ID and writes the import map in memory.
6. `hscaffold` shows the preview: the pages to create, the files that would be changed, the aliases ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [S-F3-01](../../f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) shape).
7. The person confirms, item by item or as a whole.
8. The engine backs up every file it would replace, writes the pages, the import map and the Contents rows, and runs `hscaffold spec check` ([UC-F4-03](../../f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
9. `hscaffold` prints the report of what was imported and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: dry run.** `--dry-run` stops after the preview and exits with `0`.
- **A2, from step 3: an item fits no page kind.** It is listed as "not imported" with its source file and line, so that nothing is dropped unseen.
- **A3, from step 5: two sources hold the same item.** The pages are created once with both sources listed, as [BR-F2-05](../business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) does for rules.
- **A4, from step 6: non-interactive.** With `--yes`, the writing follows the preview. With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1` ([BR-F3-07](../../f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
- **A5, from step 8: the checks find something fishy.** The wording and glossary checks only ask clarification questions about the imported pages ([BR-F4-08](../../f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)). They never block the import.

## 🚨 Error flows

- **E1, step 1: the source folder is missing or has a layout no profile describes.** The command names the folder and the profiles it knows, offers to draft one ([UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md)), writes nothing and exits with `2`.
- **E2, step 3: a source ID is used twice.** Both items are listed, neither is imported, and the person is asked which one keeps the ID.
- **E3, step 8: a page to create already exists.** It is never overwritten ([BR-F2-01](../business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)): a backup is saved first and the page is replaced only if the person confirmed that file.
- **E4, step 8: a write fails.** The failing file is named, the pages already written stay listed in the report, and the exit code is `1`. Running the command again finishes the work.

## 📏 Business rules

[BR-F2-01](../business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-05](../business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F4-01](../../f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-08](../../f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).

## 🗃️ Entities

[E-F2-05](../data/e-f2-05-specification-profile.md), [E-F4-01](../../f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../f04-specifications/data/e-f4-02-specification-id.md) (each source ID kept as an alias in the import map), [E-F4-05](../../f04-specifications/data/e-f4-05-change-proposal.md) (an OpenSpec change), [E-F2-03](../data/e-f2-03-adoption-report.md) (the report).

## 🎛️ Commands and configuration

- `hscaffold adopt --from bmad|openspec|<profile>|<file> [--dry-run] [--yes]` (Proposed: the profile and the file).
- `harness.yaml`: `specs.folder`, `ai-tools` ([E-F1-01](../../f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)). No new key is required.

## 📁 Files written

The pages and the Contents rows in the specifications folder, the import map, the backups of every replaced file (`.hscaffold/backups/<timestamp>/`) and the report. Never the source folder.

## 🪛 Adapters involved

The AI coding tool adapters, only when an agent drafts the wording. No Git host or project-management adapter.

## 🤖 AI involvement

An agent may read the source and propose the text of each page. It never invents a fact, never writes outside the preview and never confirms for the person ([BR-F4-04](../../f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🖥️ Terminal screens

[S-F2-03 Adoption report](../screens/s-f2-03-adoption-report.md) (the report has the same shape), [S-F4-02](../../f04-specifications/screens/s-f4-02-clarification-questions.md) (the questions of the checks).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold adopt with --from"] --> B{"Source folder known?"}
    B -->|no| E1["Error: layouts named, exit 2"]
    B -->|yes| C["List the items found"]
    C --> D["Map each item to a page kind"]
    D --> D1{"Item fits a kind?"}
    D1 -->|no| A2["List as not imported"]
    D1 -->|yes| E{"Source ID used twice?"}
    E -->|yes| E2["Ask which keeps the ID"]
    E -->|no| F["Allocate the next free IDs, build the import map"]
    E2 --> F
    A2 --> G
    F --> G["Show the preview"]
    G -->|"dry run"| A1["Stop, exit 0"]
    G --> H{"Confirmed or yes option?"}
    H -->|"no terminal and no yes option"| A4["Nothing written, exit 1"]
    H -->|declined| A6["Nothing written, exit 0"]
    H -->|yes| I["Back up replaced files, write pages and map"]
    I -->|"write fails"| E4["Error: file named, exit 1"]
    I --> J["Run spec check, questions only"]
    J --> K["Print the report, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine adoption module
    participant S as Source folder
    participant F as Specifications folder
    P->>H: hscaffold adopt --from bmad
    H->>E: detect and read the source
    E->>S: read brief, PRD, architecture, tickets
    S-->>E: items with their IDs
    E->>E: map to page kinds, allocate IDs, build the import map
    E-->>H: preview
    H-->>P: pages to create, aliases, files to replace
    P->>H: confirm
    H->>E: apply
    E->>F: back up, write pages, map, Contents rows
    E->>F: spec check, questions only
    E-->>H: report
    H-->>P: report, exit 0
```

## ☑️ Acceptance criteria

1. Given a BMAD folder with a PRD of 12 requirements, when `hscaffold adopt --from bmad` is confirmed, then 12 pages exist, each with its next free ID and "(Proposed)", and the import map lists each source ID with its page.
2. Given a source ID in the import map, when `hscaffold spec impact` is given it, then it resolves to the page that took it.
3. Given `--dry-run`, when the import runs, then no file changes and the exit code is `0`.
4. Given a page that already exists, when the import would replace it, then a backup is saved first and the page is replaced only after the person confirmed that file.
5. Given no terminal and no `--yes`, when the import runs, then the preview is printed, nothing is written and the exit code is `1`.
6. Given an item that fits no page kind, when the import ends, then the report lists it as not imported with its file and line.
7. Given the same source imported twice, when the second run ends, then no page is created twice.
8. Given imported pages with a vague word, when the checks run, then each finding is a clarification question and the import's exit code is unchanged ([BR-F4-08](../../f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
9. Given a sample specified with a third method, described by a confirmed spec profile of the mode `import`, when it is imported, then criteria 1 to 7 hold for it, and the engine holds no code of its own for that method.

## 🎚️ Non-functional notes

- The source is only read, so a failed import never damages it.
- A source of a few hundred items previews in under 30 seconds.
- Paths use forward slashes on every system.

## 📝 Related use cases

[UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md), [UC-F4-01](../../f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-11](../../f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-07 Install the harness on the adopted project](uc-f2-07-install-the-harness-on-the-adopted-project.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-09 Convert existing specifications to the engine's format](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)
