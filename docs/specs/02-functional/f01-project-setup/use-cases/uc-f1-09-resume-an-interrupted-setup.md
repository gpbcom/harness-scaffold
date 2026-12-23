🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-09 Resume an interrupted setup

# 📝 UC-F1-09 Resume an interrupted setup

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When a setup stopped before its end, running `hscaffold init` again continues from the first step that is not done, and redoes nothing that is.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

The persona ends with the same files as an uninterrupted setup, without repeating or corrupting a step.

## ⚡ Trigger

The command `hscaffold init [FOLDER]` or `hscaffold init --config harness.yaml`, in a folder that holds the setup state of an interrupted run.

## ⏰ Frequency

Rare: after a Ctrl+C, a crash, a power cut, a failed step or a full disk.

## 🛫 Preconditions

- The folder holds `harness.yaml` and the setup state ([E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md)).
- At least one step is not `done`.

## 🛬 Postconditions

- **Success:** every step is `done`, and the result equals that of an uninterrupted run.
- **Failure:** the steps that ended stay `done`, and the failing step is `failed` again with its cause.

## 👣 Main flow

1. The persona runs `hscaffold init` in the folder.
2. The tool finds the setup state and checks that `harness.yaml` still has the hash recorded in it ([BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)).
3. The tool prints the list of steps with their state and says which will run ([S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)).
4. In a terminal, the tool asks "Resume the setup? [Y/n]". With `--config`, or without a terminal, it resumes with no question ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
5. The tool treats a `running` or `failed` step as not done, removes its leftover temporary files, and runs the steps that are not `done` in order ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
6. The tool ends like [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): the verification, the removal of the setup state, and the done screen.

## 🛤️ Alternative flows

- **4a. The persona answers no.** The tool exits with code 0 and changes nothing.
- **5a. A step finished its files but was not recorded.** The step runs again, and its files, whose hashes match the templates, are rewritten with the same bytes.
- **2a. No state, but a manifest.** The setup is finished: this is [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), and the tool refuses.

## 🚨 Error flows

- **2. `harness.yaml` changed since the stop.** The tool names the file and says to restore it or to remove the setup state. It does not resume (Proposed).
- **2. The setup state is damaged.** The tool names the file and the line, and refuses. No step is redone (Proposed).
- **5. A file of a `done` step was deleted by hand.** The step is not redone: `hscaffold doctor` reports the missing file ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
- **5. The failing step fails again.** The same cause is shown, and the exit code is 1.

## 📏 Business rules

[BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).

## 🗃️ Entities

[E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## 🎛️ Commands and configuration

- `hscaffold init`, with or without `--config`. No dedicated option: a resume is found from the setup state (Proposed).

## 📁 Files written

The files of the steps not yet `done`, the updated setup state, the manifests; at the end the setup state is removed.

## 🪛 Adapters involved

As [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), for the steps that remain.

## 🤖 AI involvement

None.

## 🖥️ Terminal screens

[S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md) with the steps already done marked as such, then [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run init in the folder"] --> B{"Setup state found?"}
    B -- "No" --> B1{"Manifest found?"}
    B1 -- "Yes" --> E1["Refuse: setup is finished, BR-F1-04"]
    B1 -- "No" --> N["Start a new setup: UC-F1-01"]
    B -- "Yes" --> C{"State readable?"}
    C -- "No" --> E2["Name file and line, refuse"]
    C -- "Yes" --> D{"harness.yaml unchanged?"}
    D -- "No" --> E3["Say to restore it or remove the state"]
    D -- "Yes" --> F["Show the steps and their states"]
    F --> G{"Terminal and no --config?"}
    G -- "Yes" --> H{"Resume?"}
    H -- "No" --> X["Exit 0, nothing changed"]
    H -- "Yes" --> I["Remove leftovers of running or failed steps"]
    G -- "No" --> I
    I --> J["Run the steps not done"]
    J --> K{"A step fails again?"}
    K -- "Yes" --> E4["Show the cause, exit 1"]
    K -- "No" --> L["Verify, remove the state, done"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant F as Folder
    P->>H: hscaffold init
    H->>E: look for a setup state
    E->>F: read the state and harness.yaml
    F-->>E: steps and hash
    E-->>H: steps with their states
    H-->>P: S-F1-04, ask to resume
    P-->>H: yes
    E->>F: remove leftovers of unfinished steps
    loop each step not done
        E->>F: write files, record done
    end
    E->>F: remove the setup state
    E-->>H: done
    H-->>P: S-F1-05
```

## ☑️ Acceptance criteria

1. Given a run killed during the third step, when `hscaffold init` runs again, then the first two steps are skipped and the result equals that of an uninterrupted run, byte for byte.
2. Given a finished setup, when `hscaffold init` runs, then it is refused and no file changes.
3. Given a setup with a changed `harness.yaml`, when `hscaffold init` runs, then it stops, names the file, and writes nothing.
4. Given a step recorded `running`, when the resume starts, then that step is run again from its start.
5. Given no terminal, when a resume is found, then it resumes without a question.

## 🎚️ Non-functional notes

- The state is written after each step, by a temporary file and a rename, so a power cut leaves a readable file (Proposed).
- A resume costs only the steps that remain.

## 📝 Related use cases

Before: [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md). Same rules in CI: [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md). Starting over: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).

## ❓ Open questions

None.

---

⬅️ [UC-F1-08 Replay a setup from `harness.yaml`](uc-f1-08-replay-a-setup-from-harness-yaml.md) · ⬆️ [Up](README.md)
