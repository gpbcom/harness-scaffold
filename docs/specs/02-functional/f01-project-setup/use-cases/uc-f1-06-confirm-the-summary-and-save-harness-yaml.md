🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-06 Confirm the summary and save `harness.yaml`

# 📝 UC-F1-06 Confirm the summary and save `harness.yaml`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The team lead reviews a summary of everything the setup will write, confirms it, and the tool saves every answer in `harness.yaml`.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The persona knows exactly what will be written before anything is, and holds a `harness.yaml` that replays the same setup.

## ⚡ Trigger

The wizard has all its answers, after [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).

## ⏰ Frequency

Once per project, and again on each retry after a change of answers.

## 🛫 Preconditions

- Every step of the wizard has an answer, or its default.
- The folder is still one that `init` accepts ([BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).

## 🛬 Postconditions

- **Success:** `harness.yaml` is written in the project folder with every answer and no credential, the setup state is created, and generation starts ([UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).
- **Failure or refusal:** the folder is exactly as it was before the command ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).

## <a id="main-flow"></a>👣 Main flow

1. The tool builds the summary from the answers and the packs and adapters: the answers, the tools found and missing, the folders to create, and every file to write, grouped by pack, adapter and module ([S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md)).
2. The tool shows the count of files and the folders they sit in.
3. The tool asks "Write these files? [y/N]". The default is no.
4. The persona answers yes.
5. The tool writes `harness.yaml` first, then creates the setup state of [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md), listing the steps to run.
6. The tool moves to [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).

## <a id="alternative-flows"></a>🛤️ Alternative flows

- **4a. The persona answers "edit".** The tool asks which step to change, returns to it, and shows the summary again.
- **4b. The persona answers no.** The tool prints "Nothing was written." and exits with code 0, after offering to save the answers to a file of the persona's choice, outside the folder (Proposed).
- **3a. The option `--dry-run` is given.** The tool prints the summary and the answers as they would be saved, and exits with code 0 without asking (Proposed).

- **1a. Some answers came from the interview.** The summary marks each with "from the interview" (Proposed), so the persona confirms them with the rest ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).

## <a id="error-flows"></a>🚨 Error flows

- **1. A pack and an adapter claim the same file.** The tool names the file and both, and returns to the step that chose them. Nothing is written.
- **5. `harness.yaml` cannot be written.** The tool names the file and the cause, creates no setup state, and exits with a non-zero code. A partly written `harness.yaml` is never left: the file is written to a temporary name and renamed (Proposed).
- **5. The folder changed while the persona read.** If a file now exists where one is planned, the tool re-checks [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) and stops.
- **Any. Ctrl+C before the answer.** Nothing is written.

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (written), [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (created).

## 🎛️ Commands and configuration

- `hscaffold init --dry-run` (Proposed).
- The whole `harness.yaml`: `project`, `languages`, `git`, `project-management`, `ai-tools`, `modules`.

## 📁 Files written

`harness.yaml` in the project folder, and the setup state in `.hscaffold/setup.json` (Proposed). Everything else is written by [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).

## 🪛 Adapters involved

The language packs and the three kinds of adapters list their files for the summary. They write nothing at this step.

## 🤖 AI involvement

None: the summary is computed from the templates and the answers.

## 🖥️ Terminal screens

[S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Build the summary from the answers"] --> B{"Two sources claim one file?"}
    B -- "Yes" --> E1["Name the file and both sources"]
    E1 --> R["Return to the step that chose them"]
    B -- "No" --> C["Show the summary"]
    C --> D{"Persona answer?"}
    D -- "Edit" --> R
    D -- "No" --> N["Print: nothing written, exit 0"]
    D -- "Ctrl+C" --> N2["Cancel: nothing written"]
    D -- "Yes" --> F["Re-check the folder"]
    F --> G{"Folder still accepted?"}
    G -- "No" --> E2["Stop: name the folder"]
    G -- "Yes" --> H["Write harness.yaml"]
    H --> I{"Written?"}
    I -- "No" --> E3["Name the file and the cause, exit 1"]
    I -- "Yes" --> J["Create the setup state"]
    J --> K["Go to UC-F1-07"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant K as Packs and adapters
    participant F as Folder
    H->>E: build the summary
    E->>K: list the files of each
    K-->>E: file lists
    E-->>H: summary
    H->>P: S-F1-03
    P-->>H: yes
    E->>F: check the folder again
    F-->>E: still empty
    E->>F: write harness.yaml
    E->>F: write the setup state
    E-->>H: ready to generate
```

## ☑️ Acceptance criteria

1. Given all answers, when the summary shows, then it lists every file to be written and the folder is unchanged.
2. Given the persona answers no, when the command ends, then the folder holds no new file and the exit code is 0.
3. Given the persona answers yes, when the step ends, then `harness.yaml` exists, loads with the model of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), and writes back unchanged.
4. Given the answers, when `harness.yaml` is read, then no key holds a secret ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
5. Given `--dry-run`, when the command runs, then the summary prints and the folder is unchanged, on Windows, macOS and Linux.

## 🎚️ Non-functional notes

- The summary is built in memory in under two seconds for the four AI coding tools and two packs (Proposed).
- The default answer is "no", so a stray Enter writes nothing.

## 📝 Related use cases

Before: [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md). After: [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md). The replay of the saved file: [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md).

## ❓ Open questions

None.

---

⬅️ [UC-F1-05 Choose the modules](uc-f1-05-choose-the-modules.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-07 Generate the skeleton and the harness](uc-f1-07-generate-the-skeleton-and-the-harness.md)
