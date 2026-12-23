🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-01 Create the specifications folder

# 📝 UC-F4-01 Create the specifications folder

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U01](../../../01-users/personas/u01-team-lead.md) creates the specifications folder of a project from the templates adapted to a developer tool, so that every later page has its shape, its ID rules and its navigation from the first one.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

A `docs/specs/` folder exists with its root `README.md`, one `README.md` per section, and the `_templates/` folder holding one template per kind of page, and a second run changes nothing.

## ⚡ Trigger

The command `hscaffold spec init`, or the step of `hscaffold init` that writes the skeleton when the `specs` module is on ([UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)). (Proposed name for the command, as in the phase P3.)

## ⏰ Frequency

Once per project. It runs again after `hscaffold upgrade` brings new templates, and each run does nothing twice ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🛫 Preconditions

- `harness.yaml` exists and lists the `specs` module under `modules` (Proposed key).
- The working folder is a Git repository, or a folder `hscaffold` may write to.
- The path of the folder, `specs.folder` (Proposed key, default `docs/specs`), is empty, absent, or already a specifications folder made by this command.

## 🛬 Postconditions

- **Success:** the folder holds the root `README.md`, the sections the project's modules need (vision, users, functional, technical, decisions, questions) each with a `README.md`, and `_templates/` with one template per kind of page. Every file is a managed file listed in the manifest with its hash ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)). A template the project overrides is the project's one ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **Failure:** nothing is written, or what was written is listed in the manifest so that a second run completes or removes it.

## 👣 Main flow

1. The persona runs `hscaffold spec init`.
2. `hscaffold` reads `harness.yaml` and checks that the `specs` module is on.
3. The engine lists the templates to write: the shipped ones, then the project's overrides, which replace the shipped file of the same name ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
4. The engine renders each template with the project's configuration (its name, its languages, its capabilities) through the managed files ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
5. It shows the preview of the files it will write ([REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)), and asks for confirmation unless `--yes` is given or the terminal is not interactive.
6. It writes the folder, its section `README.md` files and `_templates/`, and records each file in the manifest.
7. It prints the list of the files written and the next command, `hscaffold spec new`.

## 🛤️ Alternative flows

- **2a. The module is off.** `hscaffold` says so, names the key `modules.specs`, and stops with no change.
- **3a. The project overrides a template.** The override replaces the shipped template of the same kind, and the preview marks it "override".
- **5a. Non-interactive run.** With `--yes`, or without a terminal, the preview is printed and the run goes on with no question.
- **6a. The folder already holds the files of a previous run.** A file whose hash equals the manifest is left alone, and one the tool would change is shown in the preview; nothing is written twice.

## 🚨 Error flows

- **2b. `harness.yaml` is missing or invalid.** `hscaffold` prints the file, the key and the fix ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)), and writes nothing. Exit code 2 (Proposed).
- **3b. `specs.folder` holds files that are not specifications.** The run stops before writing, names the first foreign file and keeps the folder as it was. The persona picks another folder or empties this one.
- **6b. A write fails (permission, disk full, read-only folder).** The run stops, keeps the manifest of what was written, prints the path and the reason, and a second run resumes.
- **6c. A managed file was edited by hand.** It is reported as drift and is not overwritten silently ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).

## 📏 Business rules

[BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md), [BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md).

## 🗃️ Entities

[E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md) (the pages it creates), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) (the manifest), [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md) (the overrides it reads), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (the configuration).

## 🎛️ Commands and configuration

- `hscaffold spec init [--folder <path>] [--yes]` (Proposed).
- `harness.yaml`: `modules.specs` (on or off), `specs.folder` (default `docs/specs`), `specs.templates` (the overrides folder of the templates, laid out as in [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)), all Proposed keys.

## 📁 Files written

- In the project: `<specs.folder>/README.md`, one `README.md` per section, `<specs.folder>/_templates/*.md`, the manifest entries.
- In the user's scope: nothing. The specifications always stay in the project ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

## 🪛 Adapters involved

- The language packs: none, the folder is the same for every language. A pack may add a section or a template of its own (Proposed).
- The Git host, project-management and AI coding tool adapters: none.

## 🤖 AI involvement

None: the command is deterministic, and no agent runs. The agents that later fill the pages read the templates this command writes.

## 🖥️ Terminal screens

The preview and the done message of the shared kit ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)). The command has no screen of its own.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec init"] --> B{"modules.specs is on?"}
    B -->|no| B1["Say so and name the key"]
    B1 --> X1["Stop with no change"]
    B -->|yes| C{"harness.yaml valid?"}
    C -->|no| C1["Error: file, key and fix"]
    C1 --> X2["Stop with exit code 2"]
    C -->|yes| D["List the shipped templates"]
    D --> E{"Project overrides a template?"}
    E -->|yes| E1["The override replaces the shipped template"]
    E -->|no| F["Render each template"]
    E1 --> F
    F --> G{"Folder holds foreign files?"}
    G -->|yes| G1["Error: name the first foreign file"]
    G1 --> X3["Stop, nothing written"]
    G -->|no| H["Show the preview"]
    H --> I{"Confirmed or --yes?"}
    I -->|no| X4["Stop, nothing written"]
    I -->|yes| J["Write files and record the manifest"]
    J --> K{"A write fails?"}
    K -->|yes| K1["Error: path and reason, manifest kept"]
    K1 --> X5["Stop, a second run resumes"]
    K -->|no| L["Print the files written and the next command"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant M as Managed files
    Persona->>H: hscaffold spec init
    H->>E: read harness.yaml, check modules.specs
    E->>M: list shipped templates and overrides
    M-->>E: templates, overrides winning
    E->>M: render with the project configuration
    M-->>H: preview of the files
    H->>Persona: show the preview, ask to confirm
    Persona-->>H: confirm
    H->>M: write files, record the manifest
    M-->>H: files written
    H-->>Persona: list of files and next command
```

## ☑️ Acceptance criteria

1. Given an empty project with `modules.specs` on, when `hscaffold spec init` runs, then `docs/specs/README.md`, the section `README.md` files and `_templates/` with one template per kind exist, on Windows, macOS and Linux.
2. Given the folder created by criterion 1, when the command runs again, then no file changes and the manifest is the same.
3. Given an override of `use-case.md` in the overrides folder, when the command runs, then `_templates/use-case.md` holds the override and the preview marks it.
4. Given `modules.specs` is off, when the command runs, then it writes nothing and names the key.
5. Given `specs.folder` holds a file that is not a specification, when the command runs, then it stops before writing and names that file.
6. Given a template edited by hand, when the command runs, then the file is reported as drift and is not overwritten without confirmation.
7. Given a non-interactive run with `--yes`, when the command runs, then it asks no question and its exit code is 0.

## 🎚️ Non-functional notes

- Under 5 seconds for the shipped templates on a laptop (Proposed).
- Line endings and encodings are right on each system ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
- No network call, no credential read.

## 📝 Related use cases

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) (the next step), [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) (the setup that calls it), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) (customising a managed file), [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) (upgrading the templates).

## ❓ Open questions

None: the shape follows [D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), and the command name is a proposal of the phase P3.

---

⬆️ [Up](README.md) · ➡️ [UC-F4-02 Create a page with its next free ID](uc-f4-02-create-a-page-with-its-next-free-id.md)
