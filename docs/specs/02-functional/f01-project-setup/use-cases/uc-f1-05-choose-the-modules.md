🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-05 Choose the modules

# 📝 UC-F1-05 Choose the modules

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The team lead chooses which modules of the harness the project switches on: tickets, specifications, board with GitFlow and release, rules, and the QA persona fleet.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The persona has a set of modules, each on or off, saved under `modules`, so that only the wanted agents, skills, rules and workflows are generated.

## ⚡ Trigger

The wizard reaches its modules step, after [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md).

## ⏰ Frequency

Once per project. A module can be added later ([UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md)).

## 🛫 Preconditions

- The AI coding tools are chosen ([UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)).
- The five modules exist ([D9](../../../06-decisions/product/d9-modules-of-the-first-release.md)).

## 🛬 Postconditions

- **Success:** `modules` holds each of `tickets`, `specs`, `board`, `rules`, `qa` with `true` or `false` (Proposed).
- **Failure:** the answer is not kept and the persona stays on the step.

## 👣 Main flow

1. The tool lists the five modules ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)): tickets, plan and run ([F5](../../../02-functional/f05-tickets/README.md)); specifications and retro-specs ([F4](../../../02-functional/f04-specifications/README.md)); board, GitFlow and release ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)); rules and enforcement ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)); QA persona fleet ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)). Each has one line of help.
2. The tool preselects the defaults: tickets, specs, board and rules on, QA off (Proposed).
3. The persona toggles the modules and confirms.
4. The tool applies the dependencies between modules and tells the persona what it switched (Proposed): the board needs tickets, and tickets need rules, because the done check reads the rules.
5. If the project-management tool is "none", the tool says the board keeps its state in the repository only.
6. The wizard moves to the summary of [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).

## 🛤️ Alternative flows

- **1a. A module is not built yet.** It is shown as "not available" with the release that brings it, and cannot be selected (Proposed, see the roadmap phase P2). Its key stays `false`.
- **3a. The persona turns off every module.** Allowed: only the skeleton and the AI tool instructions are generated.
- **4a. A module needs an adapter the project did not choose.** For example the board with no project-management tool: the tool offers to go back to [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md) or to continue with the repository-only board.

- **3b. The answer is already in `harness.yaml`.** The requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, may have written `modules`. The step shows it pre-filled with the mark "from the interview" (Proposed) and, in a terminal, asks only "Keep it? [Y/n]"; with `--config` it is used without a question ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

## 🚨 Error flows

- **3. The persona turns off a module that another one needs.** The tool names both and turns the needed one on again, or turns the dependent one off, as the persona chooses.
- **Any. Ctrl+C.** Nothing was written.

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (`modules`).

## 🎛️ Commands and configuration

- `harness.yaml` key `modules`, a map from module name to a boolean (Proposed).

## 📁 Files written

None at this step. [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) generates the files of each module that is on.

## 🪛 Adapters involved

The language packs (the rules and convention checks of each pack are part of the rules module, [F7](../../../02-functional/f07-rules-and-enforcement/README.md)) and the AI coding tool adapters ([T05](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) for the agents and skills of each module.

## 🤖 AI involvement

None: no agent runs. The module list only chooses which agent files are generated.

## 🖥️ Terminal screens

[S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), the modules step, then [S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["List the five modules"] --> B["Mark those not built as not available"]
    B --> C["Preselect the defaults"]
    C --> D["Persona toggles the modules"]
    D --> E{"A dependency is broken?"}
    E -- "Yes" --> F["Name both modules"]
    F --> G["Persona picks: keep or drop"]
    G --> D
    E -- "No" --> H{"Board on and no tool?"}
    H -- "Yes" --> I["Offer: go back or repository-only board"]
    I --> J["Hold the answers"]
    H -- "No" --> J
    J --> K["Go to UC-F1-06"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapters
    H->>E: modules step
    E-->>H: five modules, defaults, availability
    H->>P: S-F1-02
    P-->>H: toggles
    H->>E: validate dependencies
    E->>A: which files each module needs
    A-->>E: file lists
    E-->>H: dependency messages, if any
    H->>P: confirm
    P-->>H: confirmed
    H->>E: hold the answers
```

## ☑️ Acceptance criteria

1. Given a fresh wizard, when the step shows, then the five modules are listed and tickets, specs, board and rules are preselected.
2. Given a module whose phase is not built, when the step shows, then it is marked "not available" and cannot be toggled.
3. Given the board on and tickets off, when the persona confirms, then the tool names both modules and does not continue until one is changed.
4. Given every module off, when the wizard ends, then `modules` holds five `false` values and the summary lists no module file.
5. Given the saved `harness.yaml`, when it is loaded, then the `modules` map has exactly the five known keys and no other.

## 🎚️ Non-functional notes

- The list and the help lines come from the modules' own descriptions, so a new module appears with no change to the wizard.

## 📝 Related use cases

Before: [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md). After: [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md). Later: [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md).

## ❓ Open questions

None.

---

⬅️ [UC-F1-04 Choose the AI coding tools and their scope](uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-06 Confirm the summary and save `harness.yaml`](uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
