🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F1-02 Replay a setup in CI

# 🔀 FL-F1-02 Replay a setup in CI

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A CI job, or a person on a machine with no terminal, creates a project from a saved `harness.yaml` with `hscaffold init --config harness.yaml`. The job installs the tool, runs the command, asks nothing, and gets the same project each time.

## 👤 Personas

[U04](../../../01-users/personas/u04-platform-engineer.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Job starts on a clean runner"] --> B["Install hscaffold"]
    B --> C["Provide credentials by environment variables"]
    C --> D["Run init --config harness.yaml in an empty folder"]
    D --> E{"File valid and names in the registry?"}
    E -- "No" --> X1["Exit 2: name the field and the value"]
    E -- "Yes" --> F{"Folder empty?"}
    F -- "Holds a project" --> X2["Exit 1: name the folder"]
    F -- "Interrupted setup" --> R["Resume with no question"]
    F -- "Yes" --> G["Print the summary, no question"]
    G --> H["Generate each step, plain progress"]
    R --> H
    H --> I{"A step failed?"}
    I -- "Yes" --> X3["Exit 1: name the step and the cause"]
    I -- "No" --> J["Verify"]
    J --> K{"Problems?"}
    K -- "Yes" --> X4["Exit 1: list them"]
    K -- "No" --> L["Exit 0: later steps of the job use the project"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant J as CI job
    participant H as hscaffold
    participant E as Engine
    participant C as Credentials
    participant F as Folder
    J->>H: init --config harness.yaml
    H->>E: load, validate, resolve
    E->>C: read environment variables if an adapter needs them
    C-->>E: present or absent
    E->>F: check the folder
    E-->>H: summary, no question
    H-->>J: plain text on stdout
    E->>F: generate and record the steps
    E->>F: verify
    H-->>J: exit code 0 or not
```

## 👣 Steps

1. The job installs `hscaffold` by the install script, PyPI or the binary of the release.
2. The job checks out or creates an empty folder, and puts `harness.yaml` in the repository or on the runner.
3. The job exposes the credentials the chosen adapters need as environment variables, if any. `init` itself needs none ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
4. The job runs `hscaffold init --config harness.yaml`: [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md).
5. The tool generates the project: [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md). Output is plain text with no terminal, and logs go to stderr ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
6. If the job was killed and is run again in the same folder, the run resumes: [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).
7. The next steps of the job (install, lint, test) use the generated project.

A `harness.yaml` that the requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, wrote needs no change: it is replayed as it is ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).

The rules that hold: [BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).

## <a id="errors"></a>🚨 Errors

- **The file is invalid.** Exit code 2, with the field, the value and what is expected. The job fails without a prompt that would hang it.
- **The folder holds a project.** Exit code 1. A job that regenerates a project starts from an empty folder (Proposed).
- **A step fails.** Exit code 1 with the step and its cause. A retry of the job resumes.
- **A credential is missing.** `init` does not need one. A later command that needs it says which variable to set ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
- **A job asked a question by mistake.** It cannot: with `--config` the tool never prompts, so a missing key is an exit with code 2 ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).

## ❓ Open questions

None.

---

⬅️ [FL-F1-01 Set up an empty project](fl-f1-01-set-up-an-empty-project.md) · ⬆️ [Up](README.md)
