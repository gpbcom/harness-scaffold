🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-07 Collect the findings of a retro-spec run

# 📝 UC-F4-07 Collect the findings of a retro-spec run

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

After an agent run that specified the code of one or several owners, the engine collects the probable bugs the agents saw in the code, the facts they could not source, their open questions and what the reviewer left, into one findings page of the run, for the person to read.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

Nothing an agent noticed while reading the code is lost: the person has one dated page that lists, per owner, what looks like a bug, what has no source, what is still a question, and what the reviewer could not fix.

## ⚡ Trigger

The end of an agent run of [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (one writer agent then one reviewer agent per owner), or the command `hscaffold spec retro findings <journal>...` (Proposed name).

## ⏰ Frequency

Once per run of the retro-spec agents.

## 🛫 Preconditions

- At least one run journal exists: the orchestrator's journal of the run ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-05](../../../03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)), holding each agent's structured report.
- The specifications folder and the findings folder, `<specs.retro.folder>/runs/`, are writable.

## 🛬 Postconditions

- **Success:** `<specs.retro.folder>/runs/<date>.md` exists, with one section per owner and one list each of probable bugs, unsourced facts, open questions and what remains, every line naming the page or item concerned. Nothing is committed.
- **Failure:** no findings page is written, and the journals are untouched.

## 👣 Main flow

1. The run ends, or the persona runs `hscaffold spec retro findings <journal>`.
2. The engine reads each journal and the structured report of each writer and reviewer agent.
3. It groups the reports per owner and per kind: probable bugs, unsourced facts, open questions, issues remaining, harness problems.
4. It removes repeats and keeps, for each line, the item or page it came from.
5. It writes the findings page of the run, dated.
6. It prints the path and the counts per owner.
7. The person reads the page, turns the open questions into question pages and the bugs into issues of the project, and confirms the "(Proposed)" items of the pages.

## 🛤️ Alternative flows

- **1a. Several runs of the day.** The runs are merged into the page of the day, and each line keeps its journal.
- **5a. `--out <page>` is given.** The page is written there instead (Proposed).
- **7a. A finding is not accepted.** The person deletes its line: the page is not a source of truth, the pages and coverage file are.

## 🚨 Error flows

- **2a. A journal cannot be read or is not a run of the retro-spec agents.** The command names it, skips it and exits 2 if no journal remains.
- **2b. An agent report is missing a field.** The engine writes the section as "not reported" so that a silent agent is visible.
- **5b. The findings page cannot be written.** The reason is printed, and the findings are printed to the terminal instead.

## 📏 Business rules

[BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md).

## 🗃️ Entities

[E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md).

## 🎛️ Commands and configuration

- `hscaffold spec retro findings <journal>... [--date YYYY-MM-DD] [--out <page>]` (Proposed).
- `harness.yaml`: `specs.retro.folder` (Proposed).

## 📁 Files written

- `<specs.retro.folder>/runs/<date>.md`. Nothing in the user's scope, and no commit: the person reviews the pages, then publishes them on their own branch.

## 🪛 Adapters involved

- The AI coding tool adapter ran the agents (before this use case); this use case only reads their journals. No Git host, project-management or language pack call.

## 🤖 AI involvement

The writer agent reports what it saw while reading the code, and the reviewer agent what it fixed and what remains. The collection itself is deterministic. An agent never writes the findings page by hand, never opens an issue and never decides a finding is closed.

## 🖥️ Terminal screens

None: the command prints the path of the page and one count line per owner.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run ends or findings command"] --> B{"Journal readable?"}
    B -->|no| B1["Name it and skip it"]
    B1 --> B2{"Any journal left?"}
    B2 -->|no| X1["Exit code 2"]
    B2 -->|yes| C["Read the agent reports"]
    B -->|yes| C
    C --> D{"Report complete?"}
    D -->|no| D1["Write the section as not reported"]
    D -->|yes| E["Group per owner and kind"]
    D1 --> E
    E --> F["Remove repeats, keep each source"]
    F --> G["Write the findings page of the run"]
    G --> H{"Page written?"}
    H -->|no| H1["Print the findings to the terminal"]
    H -->|yes| I["Print the path and the counts"]
    I --> J["Person reads the page"]
    J --> K["Questions become question pages, bugs become issues"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant O as Orchestrator journal
    participant E as Engine specs module
    participant F as Findings folder
    Persona->>H: hscaffold spec retro findings journal
    H->>O: read run journals
    O-->>E: reports of the writer and reviewer agents
    E->>E: group per owner and kind, remove repeats
    E->>F: write runs/date.md
    F-->>E: path
    E-->>H: path and counts
    H-->>Persona: findings page and counts
```

## ☑️ Acceptance criteria

1. Given a journal with one writer report listing two probable bugs and one open question, when the command runs, then the page has them under the owner, each with its source item or page.
2. Given two journals of the same day, when the command runs, then one page holds both and a repeated line appears once.
3. Given a report with no `probable-bugs` field, when the command runs, then the section reads "not reported".
4. Given a journal that is not a retro-spec run, when the command runs, then it is skipped and named.
5. Given the page is written, when `hscaffold spec check` runs, then the page does not fail it (the findings folder is not a specification page, Proposed).
6. Given the same journals on Windows, macOS and Linux, when the command runs, then the page text is the same.

## 🎚️ Non-functional notes

- The page holds no secret and no copy of the code: items and pages are cited by name and ID.
- The command reads and writes only text and is instant for a run of any size.

## 📝 Related use cases

[UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (the run it follows), [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md) (the progress of the same run), [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-06 Gate the code a change adds](uc-f4-06-gate-the-code-a-change-adds.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-08 Check the wording and terminology of a change](uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
