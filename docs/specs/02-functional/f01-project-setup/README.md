🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🧰 F1 Project setup

# 🧩 F1 Project setup

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P2 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

A team lead sets up an empty project with `hscaffold init`: a guided wizard asks for the languages and the toolchain of each, the Git host, the project-management tool, the AI coding tools and their scope, and the modules; a summary is confirmed; the skeleton and the harness are then generated step by step, each with its progress bar. Every answer is saved in `harness.yaml`, and `hscaffold init --config harness.yaml` replays the same setup with no question.

## 🧺 Scope

- **Wizard:** the choices, each with its default and its help, in a rich terminal.
- **Summary:** what will be written, confirmed before anything is.
- **Generation:** the skeleton of each language pack (layout, package manager, linters, test runner, CI, README, specifications folder) and the harness of each AI coding tool, with progress bars.
- **Replay and resume:** the same setup from `harness.yaml`, in CI too; an interrupted setup resumed where it stopped.

## 👤 Personas

[U01 Team lead](../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../01-users/personas/u04-platform-engineer.md).

## 🚫 Out of scope

- An existing project: F2 (`adopt`).
- Changing a project after its setup: F3.

## ⚙️ Technical capabilities used

- [⚙️ T1 Engine core](../../03-technical/t01-engine-core/README.md)
- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)
- [⚙️ T9 Terminal experience](../../03-technical/t09-terminal-experience/README.md)

## 📜 Decisions

[D10](../../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md), [D12](../../06-decisions/product/d12-wizard-and-configuration-file.md), [D22](../../06-decisions/product/d22-one-default-toolchain-per-pack.md), [D39](../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D24](../../06-decisions/product/d24-project-or-global-scope.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬆️ [Up](../README.md) · ➡️ [F2 Project adoption](../f02-project-adoption/README.md)
