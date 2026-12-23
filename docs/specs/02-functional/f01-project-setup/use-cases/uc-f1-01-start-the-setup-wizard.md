🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-01 Start the setup wizard

# 📝 UC-F1-01 Start the setup wizard

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead runs `hscaffold init` in an empty folder. The tool shows a welcome screen, checks the machine and the folder, and asks the project's name, so that the choice steps can follow.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

The persona has a checked machine, a folder that `init` accepts, and the first answers of the wizard, with nothing yet written to the folder.

## ⚡ Trigger

The command `hscaffold init [FOLDER]`, with no `--config` option. The folder defaults to the current one (Proposed).

## ⏰ Frequency

Once per project. A team lead sets up a few projects a year.

## 🛫 Preconditions

- `hscaffold` is installed (a binary, PyPI, Homebrew, winget, Scoop or an install script).
- The folder exists or can be created, and the person can write to it.
- A terminal is attached. Without one, the replay of [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) is the way.

## 🛬 Postconditions

- **Success:** the answers for the project name and description are held in memory, the machine check is shown, and the wizard moves to [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md). No file is written yet ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **Failure:** the folder is exactly as it was, and the exit code is not zero.

## <a id="main-flow"></a>👣 Main flow

1. The persona types `hscaffold init`.
2. The tool prints the welcome screen with its version ([S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md)).
3. The tool checks the machine: the operating system, the terminal, `git`, and write access to the folder. Each result is one line with a symbol and a word.
4. The tool checks the folder against [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md). An empty folder, or one that holds only a Git repository, is accepted, and so is one that holds only the `INTERVIEW.md` and the `harness.yaml` the interview wrote (Proposed).
5. The tool looks for an interrupted setup in the folder. None is found.
6. The tool asks the project name, with the folder's name as default, and a one-line description ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)). They become `project.name` and `project.description`.
7. The wizard moves to [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md).

## 🛤️ Alternative flows

- **4a. An interrupted setup is found.** The tool offers to resume it and goes to [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).
- **3a. A toolchain tool is missing.** Tools of a language pack (`uv`, `pnpm`) are checked once the languages are chosen. A missing one is a warning on the summary, not a stop (Proposed).
- **1a. The folder is given.** `hscaffold init ./my-project` creates the folder at the confirmation of the summary, not before (Proposed).

- **6b. The project name came from the interview.** the requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, may have written `project.name` and `project.description` to `harness.yaml`. The step shows them pre-filled and marked "from the interview" (Proposed), and asks only to keep them ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).

## 🚨 Error flows

- **3. `git` is not installed.** The tool stops with the message "Git was not found. Install Git, then run `hscaffold init` again." Exit code 1 (Proposed). Nothing is written.
- **3. The folder is not writable.** The tool names the folder and the permission to change. Nothing is written.
- **4. The folder holds a project.** The tool names the folder and the reason, and says to use `hscaffold adopt` for an existing project, or `hscaffold upgrade` for one set up by this tool. Exit code 1. No question is asked.
- **6. The person presses Ctrl+C.** The tool prints "Setup cancelled. Nothing was written." and exits with code 130 (Proposed).
- **Any step. There is no terminal.** The tool stops before any question and says to give `--config` ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (the first two answers), [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (read, to find an interrupted setup).

## 🎛️ Commands and configuration

- `hscaffold init [FOLDER]`.
- `harness.yaml` keys: `project.name`, `project.description` (Proposed).

## 📁 Files written

None: the command writes no file before the summary is confirmed ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).

## 🪛 Adapters involved

None: the machine check and the folder check use the operating system only. The language packs are asked in [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md).

## 🤖 AI involvement

None: no agent runs during the setup. The agents and skills are files that the setup generates.

## 🖥️ Terminal screens

[S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), then [S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold init"] --> B{"Terminal attached?"}
    B -- "No" --> E1["Stop: give --config"]
    B -- "Yes" --> C["Show welcome and machine check"]
    C --> D{"Git installed and folder writable?"}
    D -- "No" --> E2["Stop: name the missing tool or permission"]
    D -- "Yes" --> F{"Folder holds a project?"}
    F -- "Yes" --> E3["Refuse: name the folder, point to adopt or upgrade"]
    F -- "No" --> G{"Interrupted setup found?"}
    G -- "Yes" --> H["Offer to resume: UC-F1-09"]
    G -- "No" --> I["Ask project name and description"]
    I --> J{"Ctrl+C?"}
    J -- "Yes" --> E4["Cancel: nothing written"]
    J -- "No" --> K["Go to UC-F1-02"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant F as Folder
    P->>H: hscaffold init
    H->>E: start the setup
    E->>E: check the machine
    E->>F: read the folder, write nothing
    F-->>E: empty
    E-->>H: welcome and checks
    H-->>P: S-F1-01
    H->>P: ask project name
    P-->>H: answer
    H->>E: hold the answers
    E-->>H: next step, languages
```

## ☑️ Acceptance criteria

1. Given an empty folder, when the person runs `hscaffold init`, then the welcome screen and the machine check are shown and the first question is the project name, on Windows, macOS and Linux.
2. Given a machine without `git`, when the person runs `hscaffold init`, then the tool exits with a non-zero code, names Git, and the folder is unchanged.
3. Given a folder that holds a project, when the person runs `hscaffold init`, then the tool exits with a non-zero code before any question and names the folder.
4. Given the wizard at the project name, when the person presses Ctrl+C, then the tool exits and the folder holds no new file.
5. Given no terminal and no `--config`, when `hscaffold init` runs, then it exits with a non-zero code and asks nothing.

## 🎚️ Non-functional notes

- The welcome screen and the checks appear in under one second on a normal machine (Proposed).
- The machine check reads only: it installs nothing.
- Windows, macOS and Linux terminals are supported ([REQ-T09-04](../../../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)).

## 📝 Related use cases

Next: [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md). Instead: [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [UC-F1-02 Choose the languages](uc-f1-02-choose-the-languages.md)
