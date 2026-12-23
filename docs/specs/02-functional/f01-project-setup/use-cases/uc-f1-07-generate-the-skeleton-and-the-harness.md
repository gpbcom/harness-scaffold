🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-07 Generate the skeleton and the harness

# 📝 UC-F1-07 Generate the skeleton and the harness

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Once the summary is confirmed, the tool generates the project's skeleton and the harness of each AI coding tool, one step at a time, each with its progress bar, and ends with the next steps.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

The persona has a working project that passes its own checks, a manifest of every managed file, and the harness files of each chosen tool, at its chosen scope.

## ⚡ Trigger

The confirmation of [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), or the start of a replay ([UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)) or a resume ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).

## ⏰ Frequency

Once per project, and once more for each resume.

## 🛫 Preconditions

- `harness.yaml` is saved and valid.
- The setup state lists the steps ([E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md)).

## 🛬 Postconditions

- **Success:** every step is `done`, the manifest of each scope lists each file with its hash, the setup state is removed, and `hscaffold doctor` reports the project healthy.
- **Failure:** the steps that ended stay `done`, the failing step is `failed` with its cause, and the files of a half-finished step are removed. The persona runs the command again to resume ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).

## <a id="main-flow"></a>👣 Main flow

1. The tool runs the steps in this order (Proposed): `git-init`, `skeleton:<pack>` for each language, `module:<name>` for each module that is on, `harness:<tool>:<scope>` for each AI coding tool, `ci:<host>`, and `verify`.
2. For each step, the tool shows its progress bar with the step's title and file count ([S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)).
3. A step renders its templates with the answers of `harness.yaml` ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)), and merges the overrides folder if there is one ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
4. The step writes each file to a temporary name and renames it, then adds the file and its hash to the manifest of its scope ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).
5. Only after all its files are written, the step is recorded `done` in the setup state ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
6. At `git-init`, the tool runs `git init` when the folder is not a repository. It never commits and never adds a remote (Proposed).
7. At `verify`, the tool runs the checks of `hscaffold doctor` on what was generated.
8. The tool removes the setup state and prints the done screen with the next steps ([S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md)): the first commands to run, the toolchain commands of each pack, and where the credentials are set up.

## 🛤️ Alternative flows

- **1a. An adapter is not built yet.** Its step is recorded `skipped` with the reason "adapter not available yet", and the done screen lists it (Proposed).
- **3a. A pack ships no skeleton for a module.** The step finishes with fewer files and says so.
- **6a. The folder is already a Git repository.** `git-init` is `skipped`.
- **1b. The option `--dry-run` is given.** The tool prints the steps and writes nothing.

## <a id="error-flows"></a>🚨 Error flows

- **3. A template fails to render.** The step is `failed`, names the template and the missing value, and removes its own files. Exit code 1.
- **4. A disk or permission error.** The step is `failed` with the path and the cause, and the temporary file is removed.
- **4. A target file already exists and is not in a manifest.** The tool stops the step, names the file, and never overwrites it (Proposed).
- **6. `git` fails.** The step is `failed` with Git's message.
- **7. `verify` finds a problem.** The setup is reported "finished with problems", lists them, and exits with code 1. The files stay.
- **Any. Ctrl+C or a kill.** The running step stays `running` in the state, and the next run treats it as not done ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md).

## 🗃️ Entities

[E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) (the manifest), [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md) (overrides read).

## 🎛️ Commands and configuration

- `hscaffold init` and `hscaffold init --config harness.yaml`.
- The step list is built from `languages`, `git`, `ai-tools` and `modules`.

## 📁 Files written

- The skeleton of each pack. For Python (Proposed): `pyproject.toml` with ruff, mypy and pytest settings, `uv.lock`, a source folder, a `tests/` folder, `.gitignore`. For TypeScript (Proposed): `package.json`, `pnpm-workspace.yaml`, `tsconfig.json`, the Vite, ESLint, Prettier, Vitest and Playwright configuration, a source folder, a test folder.
- A `README.md` in the shape of the project's template (Proposed), and the CI file of the Git host.
- Per AI coding tool, at its scope: the instructions file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`), the agents, skills, rules, hooks and permissions in the tool's folder (`.claude/`, `.codex/`, `.gemini/`, `.cursor/`).
- The files of each module that is on.
- The manifest of each scope, and, until the end, the setup state.
- The specifications folder and its templates come with [F4](../../../02-functional/f04-specifications/README.md); until it is built, the skeleton leaves them out (Proposed, roadmap phase P2).

## 🪛 Adapters involved

The language packs ([T02](../../../03-technical/t02-language-packs/README.md)), the Git host adapter for the CI file ([T03](../../../03-technical/t03-git-host-adapters/README.md)), the AI coding tool adapters ([T05](../../../03-technical/t05-ai-coding-tool-adapters/README.md)), and the templates and manifest of [T07](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🤖 AI involvement

None: generation is deterministic. The agents it writes as files are started later by the orchestrator, never by `init`.

## 🖥️ Terminal screens

[S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md), then [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Read the setup state"] --> B["Take the next step not done"]
    B --> C{"Step skipped: adapter missing?"}
    C -- "Yes" --> D["Record skipped with the reason"]
    D --> B
    C -- "No" --> E["Render templates and overrides"]
    E --> F{"Render failed?"}
    F -- "Yes" --> X1["Fail the step: name template and value"]
    F -- "No" --> G{"Target exists and not managed?"}
    G -- "Yes" --> X2["Fail the step: name the file, never overwrite"]
    G -- "No" --> H["Write files, update the manifest"]
    H --> I{"Disk or permission error?"}
    I -- "Yes" --> X3["Fail the step: path and cause, remove temp files"]
    I -- "No" --> J["Record the step done"]
    J --> K{"More steps?"}
    K -- "Yes" --> B
    K -- "No" --> L["Verify the result"]
    L --> M{"Problems found?"}
    M -- "Yes" --> X4["Report finished with problems, exit 1"]
    M -- "No" --> N["Remove the setup state, show next steps"]
    X1 --> Z["Exit 1, resume with UC-F1-09"]
    X2 --> Z
    X3 --> Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant K as Packs
    participant A as Adapters
    participant F as Folder
    H->>E: run the steps
    loop each step
        E->>K: render the skeleton
        E->>A: render the harness and the CI file
        K-->>E: files
        A-->>E: files
        E->>F: write files, update manifest
        E->>F: record the step done
        E-->>H: progress
        H-->>P: S-F1-04
    end
    E->>E: verify like doctor
    E->>F: remove the setup state
    E-->>H: done
    H-->>P: S-F1-05
```

## ☑️ Acceptance criteria

1. Given a confirmed summary for the Python pack and Claude Code, when generation ends, then the folder passes `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest`, and holds `CLAUDE.md` and a manifest.
2. Given the TypeScript pack, when generation ends, then `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` pass.
3. Given generation ends, when `hscaffold doctor` runs, then it reports the project healthy and exits with code 0.
4. Given a failure in the third step, when the command exits, then steps one and two are recorded `done`, the third `failed`, and no half-written file remains.
5. Given `NO_COLOR` or no terminal, when generation runs, then progress is plain text, one line per step.
6. Given a Git host whose adapter is not built, when generation runs, then its step is `skipped` with the reason and the exit code is 0.
7. Given a file that exists and is not in a manifest, when a step would write it, then the step fails and the file is unchanged.

## 🎚️ Non-functional notes

- Generation is the same on Windows, macOS and Linux: line endings and encodings follow [REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md).
- Generated files hold no timestamp, user name or absolute path, so two runs give the same bytes (Proposed).
- Skeleton versions are pinned in the pack's templates (roadmap phase P2, risks).
- Writing is local and offline, except the install commands a person runs afterwards.

## 📝 Related use cases

Before: [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md). After a stop: [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md). The CI path: [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md). Later: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md).

## ❓ Open questions

[Q1](../../../07-questions/q1-minimum-python-version.md) (the Python version the generated project targets), [Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor headless runs).

---

⬅️ [UC-F1-06 Confirm the summary and save `harness.yaml`](uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-08 Replay a setup from `harness.yaml`](uc-f1-08-replay-a-setup-from-harness-yaml.md)
