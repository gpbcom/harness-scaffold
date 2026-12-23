🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-08 Replay a setup from `harness.yaml`

# 📝 UC-F1-08 Replay a setup from `harness.yaml`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead or a platform engineer replays a saved setup with `hscaffold init --config harness.yaml`, which asks no question, in a terminal or in CI.

## 👤 Personas

[U04](../../../01-users/personas/u04-platform-engineer.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The persona has the same project as the original setup, in a new empty folder, with no prompt.

## ⚡ Trigger

The command `hscaffold init --config <file>`, typed by a person or run by a CI job.

## ⏰ Frequency

Per new project of a team that shares a configuration, and on each CI run that regenerates a project.

## 🛫 Preconditions

- The file exists, and the engine's model accepts it ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- The folder is empty or holds an interrupted setup of the same file.
- The credentials the adapters need, if any, are in the keyring or in environment variables ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).

## 🛬 Postconditions

- **Success:** the folder holds the same files, byte for byte, as the first setup, and `harness.yaml` is in the folder.
- **Failure:** the folder is unchanged, the exit code is not zero, and the message names the field at fault.

## <a id="main-flow"></a>👣 Main flow

1. The persona runs `hscaffold init --config harness.yaml`.
2. The tool loads the file and validates every key ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
3. The tool checks that each language, Git host, project-management tool, AI coding tool and module named in the file is in the registry.
4. The tool checks the folder against [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).
5. The tool prints the summary of [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) without asking to confirm: the file is the confirmation ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
6. If the file is not the folder's own `harness.yaml`, the tool saves a copy there (Proposed).
7. The tool runs the generation of [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
8. The tool prints the done screen and exits with code 0.

## 🛤️ Alternative flows

- **4a. An interrupted setup of the same file.** The tool resumes it ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).
- **5a. `--dry-run`.** The summary is printed and nothing is written (Proposed).
- **1a. Another option is given on the command line.** An option that sets an answer, such as `--languages`, is not offered: the file is the only source (Proposed).

## <a id="error-flows"></a>🚨 Error flows

- **2. The file does not exist or is not YAML.** The tool names the path and the line, and exits with code 2 (Proposed).
- **2. An unknown key or an invalid value.** The tool names the field, the value, and the expected values ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)), and exits with code 2.
- **2. A field would hold a secret.** The tool refuses the file and names the field ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **3. A name is not in the registry.** For example a pack not installed: the tool names it and says which package to install. Exit code 2.
- **4. The folder holds a project.** The tool names the folder and exits with code 1.
- **Any. The tool would have to ask.** It never prompts: it exits with code 2 and names the missing key ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)). No answer has a hidden default that the file did not state, except the documented ones.

## 📏 Business rules

[BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md).

## 🎛️ Commands and configuration

- `hscaffold init --config <file>`; `--dry-run` (Proposed).
- Environment: `NO_COLOR`; `CI` is read only to choose plain output (Proposed).

## 📁 Files written

As [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): the project's files, the manifests, and `harness.yaml` in the folder.

## 🪛 Adapters involved

As [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): the language packs, and the Git host, project-management and AI coding tool adapters named in the file.

## 🤖 AI involvement

None.

## 🖥️ Terminal screens

The summary [S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md), printed without its question, then [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md) and [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md) in their plain forms.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run init --config file"] --> B{"File exists and is YAML?"}
    B -- "No" --> E1["Name path and line, exit 2"]
    B -- "Yes" --> C{"Keys and values valid?"}
    C -- "No" --> E2["Name field, value and expected values, exit 2"]
    C -- "Yes" --> D{"A field holds a secret?"}
    D -- "Yes" --> E3["Refuse, name the field, exit 2"]
    D -- "No" --> F{"Every name in the registry?"}
    F -- "No" --> E4["Name it and the package to install, exit 2"]
    F -- "Yes" --> G{"Folder holds a project?"}
    G -- "Yes" --> E5["Name the folder, exit 1"]
    G -- "Interrupted setup" --> H["Resume: UC-F1-09"]
    G -- "Empty" --> I["Print the summary, no question"]
    I --> J["Save harness.yaml in the folder"]
    J --> K["Generate: UC-F1-07"]
    K --> L["Print done, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person or CI job
    participant H as hscaffold
    participant E as Engine
    participant R as Registry
    participant F as Folder
    P->>H: init --config harness.yaml
    H->>E: load and validate
    E->>R: resolve packs and adapters
    R-->>E: found
    E->>F: check the folder
    F-->>E: empty
    E-->>H: summary
    H-->>P: print the summary, no question
    E->>F: save harness.yaml
    E->>F: generate the steps
    E-->>H: done
    H-->>P: exit 0
```

## ☑️ Acceptance criteria

1. Given a `harness.yaml` saved by [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), when `hscaffold init --config harness.yaml` runs in a second empty folder, then the two folders hold the same files, byte for byte, on Windows, macOS and Linux.
2. Given no terminal, when the command runs, then it never prompts and ends with code 0.
3. Given a file with an unknown language, when the command runs, then it exits with code 2, names `languages` and the value, and the folder is unchanged.
4. Given a file with a field that holds a token, when the command runs, then it is refused and the token is not printed.
5. Given a folder that holds a project, when the command runs, then it exits with code 1 and changes nothing.
6. Given the command is run twice, when the second run ends, then the files are unchanged and the exit code is not an error ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## <a id="non-functional-notes"></a>🎚️ Non-functional notes

- The replay is deterministic: the same file and the same engine version give the same bytes (Proposed).
- Output is plain without a terminal, with no colour codes and no cursor movement ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
- Logs go to stderr and stdout is stable for scripts ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).

## 📝 Related use cases

Before: [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) (which saves the file). Same generation: [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md). Flow: [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md). After a stop: [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

## ❓ Open questions

None.

---

⬅️ [UC-F1-07 Generate the skeleton and the harness](uc-f1-07-generate-the-skeleton-and-the-harness.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-09 Resume an interrupted setup](uc-f1-09-resume-an-interrupted-setup.md)
