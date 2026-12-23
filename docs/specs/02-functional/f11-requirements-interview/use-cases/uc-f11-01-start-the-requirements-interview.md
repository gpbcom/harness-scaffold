🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-01 Start the requirements interview

# 📝 UC-F11-01 Start the requirements interview

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person starts the requirements interview from their AI coding tool (`/interview` in Claude Code) or with `hscaffold interview`, on an empty project or an existing one. The tool finds or creates the interview record, `INTERVIEW.md`, renders the `interview` skill for the chosen tool if it is missing, and opens the first question ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md) (answers the functional part), [U01](../../../01-users/personas/u01-team-lead.md) (answers the technical part and starts the interview on a team project), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) (starts it on an existing project, see [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)).

## 🎯 Goal

The interview is running in the person's AI coding tool, its record exists, and the first question is on screen. Nothing else has been generated.

## ⚡ Trigger

- `/interview` typed in an AI coding tool whose `interview` skill is installed (the name of the command differs per tool and follows its adapter, Proposed).
- `hscaffold interview [FOLDER]` in a terminal (Proposed name, the one of the [F11 README](../README.md)). It renders the skill if needed and starts the tool's interactive session on it (Proposed).

## ⏰ Frequency

Once at the start of a project, and again whenever the person wants to extend or correct the requirements ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)). A few times a year per project.

## 🛫 Preconditions

- `hscaffold` is installed on Windows, macOS or Linux, and at least one AI coding tool of [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) is installed and signed in.
- The folder exists and the person can write to it.
- For `hscaffold interview` the terminal is attached. Without one the command stops, because an interview needs a person ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
- The folder holds no `INTERVIEW.md`, or one the person chooses to resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 🛬 Postconditions

- **Success:** `INTERVIEW.md` exists at the path of `specs.interview.record` (Proposed key, default `docs/INTERVIEW.md`) with its header and every topic of the [question catalogue](../question-catalogue.md) in state `pending`. The skill is rendered for the chosen tool at the chosen scope, as a managed file ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)). The first question is shown ([S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)). `harness.yaml` is unchanged until a technical answer is given.
- **Failure:** no record is created, the files already present are unchanged, and the message says what to do.

## 👣 Main flow

1. The person types `/interview` in their tool, or runs `hscaffold interview`.
2. The tool reads the project: `harness.yaml` if it exists, the folder's content and any existing record.
3. The tool decides the situation: an empty project, an existing project ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)) or an interview to resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)). For an empty folder it goes on.
4. The tool finds the AI coding tool to use: the one that started it, or, for the command, the tools of `ai-tools` in `harness.yaml`, or the tools found on the path (Proposed). With several, it asks which one to start.
5. The tool checks that the `interview` skill is installed for that tool. If not, it renders it from its template ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)) at the scope the adapter supports ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md)), and lists the files it wrote.
6. The tool creates `INTERVIEW.md` with its header (project name if known, date, the tool used, status `draft`) and the list of topics, functional first, then technical, each `pending` (Proposed order).
7. The tool tells the person how the interview works in three lines: one question at a time, the recommended option first, a free answer always possible, and "later" or "not applicable" for a topic they cannot or need not answer ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
8. The tool asks whether to begin with the functional part or the technical part, defaulting to the functional one (Proposed), and shows the first question ([S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)). The person goes on with [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) or [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md).

## 🛤️ Alternative flows

- **2a. A record already exists.** The tool shows its coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)) and asks whether to resume it, review it ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)) or start a new one. A new one first moves the old file to a backup beside it and never overwrites it (Proposed).
- **3a. The folder holds a project.** The tool offers the adoption scan so that answers are proposed from it ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)).
- **4a. The person names a tool.** `hscaffold interview --tool codex` (Proposed option) starts that tool.
- **5a. The skill is installed but out of date.** The tool says so and offers `hscaffold upgrade` ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)). The interview goes on with the installed one.
- **5b. The tool has no skill mechanism.** The adapter degrades and reports it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)): the instructions go in the tool's rules file and the questions are asked as numbered options in plain text (Proposed).
- **8a. The person starts on a given topic.** `hscaffold interview --topic TT-04` (Proposed option) opens that topic and leaves the others `pending`.

## 🚨 Error flows

- **1. No AI coding tool is installed.** The tool names the supported tools and how to install them, then stops. It never asks the questions itself, because the interview needs an agent that can propose options (Proposed).
- **1. There is no terminal.** The command stops before any question and says that the interview needs a person ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)). Exit code 2.
- **4. The chosen tool is not signed in.** The tool says so and shows the sign-in step of that tool. Nothing is written.
- **5. The skill cannot be written.** The folder or the global scope is not writable: the tool names the path and the permission to change. No record is created.
- **6. `INTERVIEW.md` cannot be created.** The tool names the path and stops. A path outside the project is refused (Proposed).
- **Any step. The person presses Ctrl+C or closes the tool.** The record is kept as it is, and the next start offers to resume it ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) (created), [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) (read), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md) (listed), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (read).

## 🎛️ Commands and configuration

- `hscaffold interview [FOLDER] [--tool <id>] [--topic <id>]` (Proposed). `--resume`, `--review` and `--report` are in [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) and [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (Proposed).
- The skill `interview`, started as `/interview` in Claude Code (Proposed).
- `harness.yaml`: `ai-tools` (read), `specs.interview.record` (Proposed, default `docs/INTERVIEW.md`).

## 📁 Files written

- `INTERVIEW.md` at `specs.interview.record`, in the project.
- The rendered skill of the chosen tool, at project scope or global scope, listed in the manifest of managed files ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)). The skill belongs to the tool, and a hand edit is caught by the drift check ([REQ-T07-04](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)).

## 🪛 Adapters involved

The AI coding tool adapter of the chosen tool ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)): it renders the skill and starts the interactive session. No Git host or project-management adapter.

## 🤖 AI involvement

The agent asks the questions, offers the options and writes the record from the person's answers. It must never answer for the person, never choose an option on their behalf and never start the generation of the specifications ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).

## 🖥️ Terminal screens

[S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) (the first question), [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (the coverage of a record that already exists).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["The person types /interview or runs hscaffold interview"] --> B{"A terminal or the tool session is available?"}
    B -- "No" --> E1["Error: the interview needs a person, exit 2"]
    B -- "Yes" --> C["Read harness.yaml, the folder and any record"]
    C --> D{"Which situation?"}
    D -- "A record exists" --> D1["Show the coverage, resume, review or start anew"]
    D -- "A project exists" --> D2["Offer the adoption scan, see UC-F11-07"]
    D -- "Empty folder" --> F["Find the AI coding tool to use"]
    D1 --> F
    D2 --> F
    F --> G{"A tool is installed and signed in?"}
    G -- "No" --> E2["Error: name the supported tools and stop"]
    G -- "Yes" --> H{"The interview skill is installed?"}
    H -- "No" --> I["Render the skill at its scope"]
    H -- "Out of date" --> I2["Offer hscaffold upgrade and go on"]
    I --> J{"The files can be written?"}
    J -- "No" --> E3["Error: name the path and stop"]
    J -- "Yes" --> K["Create INTERVIEW.md with every topic pending"]
    H -- "Yes" --> K
    I2 --> K
    K --> L["Explain the interview in three lines"]
    L --> M["Show the first question"]
    M --> N["UC-F11-02 or UC-F11-03"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant A as Tool adapter
    participant R as INTERVIEW.md
    P->>H: hscaffold interview
    H->>H: read harness.yaml, folder, record
    H->>A: is the interview skill installed
    A-->>H: no
    H->>A: render the skill at its scope
    A-->>H: files written
    H->>R: create the record, every topic pending
    H->>T: start the interactive session on the skill
    T->>P: first question with its options
    P->>T: answer
    T->>R: write the answer
```

## ☑️ Acceptance criteria

1. Given an empty folder and Claude Code installed, when the person runs `hscaffold interview`, then the skill is rendered, `INTERVIEW.md` exists with every topic of the catalogue `pending`, and the first question is shown, on Windows, macOS and Linux.
2. Given a folder with no terminal, when `hscaffold interview` runs, then it exits with code 2, asks nothing and writes nothing.
3. Given no AI coding tool installed, when the command runs, then it names the supported tools and writes no file.
4. Given an existing `INTERVIEW.md`, when the interview starts, then the file is not overwritten and the person is offered to resume, review or start anew with a backup.
5. Given a second run on the same folder, when the skill is already installed and unchanged, then no skill file is rewritten.
6. Given a tool without structured questions, when the interview starts, then the first question is shown as numbered options in plain text.

## 🎚️ Non-functional notes

- Starting takes less than 3 seconds before the first question, without counting the tool's own start (Proposed).
- Paths are written with the platform's separators on screen and with `/` in the record. The record is UTF-8 with `\n` line endings ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
- No secret is asked or written ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 📝 Related use cases

Before: none. After: [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md). Instead: [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md) (a record to resume), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) (an existing project). Setup that reads the answers: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor has no confirmed headless mode: how `hscaffold interview --tool cursor` starts a session is not decided).

---

⬆️ [Up](README.md) · ➡️ [UC-F11-02 Define the functional requirements](uc-f11-02-define-the-functional-requirements.md)
