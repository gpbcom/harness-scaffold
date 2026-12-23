🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-02 Choose the languages

# 📝 UC-F1-02 Choose the languages

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The team lead chooses the programming languages of the project. Each language is a pack that brings its skeleton and its toolchains, and the team lead chooses the toolchain of each chosen pack ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The persona has a list of one or more language packs, each with the toolchain the persona chose for it, saved as `languages` once the summary is confirmed.

## ⚡ Trigger

The wizard reaches its languages step, after [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).

## ⏰ Frequency

Once per project.

## 🛫 Preconditions

- The wizard has the project name ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).
- The registry holds at least one language pack: the Python and TypeScript packs ship first ([D3](../../../06-decisions/product/d3-language-packs.md)).

## 🛬 Postconditions

- **Success:** the answer is `languages: [python]`, `[typescript]` or both, each entry with its toolchain when it is not the default (`{id: typescript, toolchain: npm}`), held for the summary. Nothing is written.
- **Failure:** the answer is not kept and the persona stays on the step.

## <a id="main-flow"></a>👣 Main flow

1. The tool lists the packs the registry holds ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)), each with its name, its default toolchain and its help line: Python (uv, ruff, mypy, pytest) and TypeScript (pnpm, Vite, ESLint, Prettier, Vitest, Playwright).
2. The persona selects one or more packs with the space key and confirms with Enter.
3. For each chosen pack that declares more than one toolchain, the tool asks which to use, lists each with its tools and preselects `default` ([REQ-T02-05](../../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)). The persona picks one and confirms with Enter.
4. The tool checks that the tools of each chosen toolchain exist on the machine (`uv`, `node`, `pnpm`) and prints a warning line for each missing one (Proposed).
5. For several packs, the tool shows the folders each will own ([REQ-T02-04](../../../03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)).
6. The wizard moves to [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md).

## 🛤️ Alternative flows

- **2a. A third-party pack is installed.** The registry lists it beside the first-party ones, and it is chosen the same way ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **3a. A chosen pack declares one toolchain.** It is not asked about, and its entry is its id.
- **5a. Only one pack is chosen.** The folders step is skipped.
- **2b. The persona picks no language.** Allowed only after confirming "Set up the harness without a skeleton" (Proposed).

- **2c. The answer is already in `harness.yaml`.** The requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, may have written `languages`. The step shows it pre-filled with the mark "from the interview" (Proposed) and, in a terminal, asks only "Keep it? [Y/n]"; with `--config` it is used without a question ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

## 🚨 Error flows

- **2. No pack is installed.** The tool stops and says how to install one. Nothing is written.
- **5. Two packs claim the same folder or file.** The tool names both packs and the path, and returns to step 2. This is the error of [REQ-T02-04](../../../03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md).
- **2. More than one pack is selected but several packs are not allowed.** If the owner answers [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) "No", the tool keeps the first choice and says why.

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (`languages`).

## 🎛️ Commands and configuration

- The `harness.yaml` key `languages`, a list of pack identifiers, `python` and `typescript`, or `{id, toolchain}` entries for a toolchain other than the default (Proposed).
- The pack interface [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).

## 📁 Files written

None at this step. The skeleton of each chosen pack is written by [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): layout, package manager file, linters, test runner, CI steps and README.

## 🪛 Adapters involved

The language packs, through the registry: [T02](../../../03-technical/t02-language-packs/README.md).

## 🤖 AI involvement

None: the packs are data and templates, and no agent runs.

## 🖥️ Terminal screens

[S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), the languages step.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Show the packs of the registry"] --> B{"At least one pack?"}
    B -- "No" --> E1["Stop: say how to install a pack"]
    B -- "Yes" --> C["Persona selects packs"]
    C --> D{"No pack selected?"}
    D -- "Yes" --> D1{"Confirm no skeleton?"}
    D1 -- "No" --> C
    D1 -- "Yes" --> G["Hold empty languages"]
    D -- "No" --> T["For each pack with several toolchains, ask which"]
    T --> F["Check the tools of each chosen toolchain"]
    F --> H{"Several packs?"}
    H -- "Yes" --> I{"Folder or file claimed twice?"}
    I -- "Yes" --> E2["Name both packs and the path"]
    E2 --> C
    I -- "No" --> J["Show the folders each pack owns"]
    H -- "No" --> K["Hold the answer"]
    J --> K
    G --> K
    K --> L["Go to UC-F1-03"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant R as Registry
    participant K as Language packs
    H->>E: languages step
    E->>R: list the packs
    R-->>E: python, typescript
    E->>K: describe each pack
    K-->>E: toolchains, folders, help
    E-->>H: the choices
    H->>P: S-F1-02
    P-->>H: python, typescript
    H->>P: S-F1-02, the toolchain of each pack
    P-->>H: python default, typescript npm
    H->>E: validate the choice
    E->>K: check clashes and tools
    K-->>E: result
    E-->>H: warnings, if any
```

## ☑️ Acceptance criteria

1. Given the registry holds the Python and TypeScript packs, when the step shows, then both are listed with their default toolchains.
2. Given a machine without `pnpm`, when the TypeScript pack is chosen, then a warning names `pnpm` and the wizard continues.
3. Given two packs that claim the same path, when both are chosen, then the tool names both and the path and does not continue.
4. Given a test package that registers a pack through an entry point, when the step shows, then the pack is listed with no change to the engine.
5. Given a scripted answer `typescript`, when the wizard ends, then `languages` holds `typescript` and no Python file is planned.
6. Given Python and TypeScript are chosen, when the toolchain questions show, then each lists its pack's toolchains with their tools and preselects `default`, and the answer `npm` for TypeScript is held as `{id: typescript, toolchain: npm}`.
7. Given a scripted answer that names a toolchain the pack does not declare, when the wizard validates it, then it is refused with the declared names.

## 🎚️ Non-functional notes

- The list comes from the registry at run time, so it is never hard-coded.
- The labels are readable without colour ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).

## 📝 Related use cases

Before: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md). After: [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md). Later changes: [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in one project), [Q1](../../../07-questions/q1-minimum-python-version.md) (the Python version the Python pack targets).

---

⬅️ [UC-F1-01 Start the setup wizard](uc-f1-01-start-the-setup-wizard.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-03 Choose the Git host and the project-management tool](uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)
