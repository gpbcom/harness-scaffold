🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🎤 F11 Requirements interview

# 🧩 F11 Requirements interview

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P2 and P5 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

A skill the tool ships for each AI coding tool interviews the person, one question at a time with proposed options, to define the project's functional requirements (vision, users, capabilities, use cases, rules, data, screens) and its technical requirements, whose catalogue covers every technical topic SimpleERP covers. It writes the interview record, `INTERVIEW.md`, the input from which the specifications are generated ([UC-F4-04](../f04-specifications/README.md)): each answer a decision, each topic left open an open question.

## 🧺 Scope

- **The skill:** `interview`, rendered for each AI coding tool of the project at its scope, started from the tool (`/interview` in Claude Code) or by `hscaffold interview` (Proposed names), on an empty project or an existing one.
- **The question catalogue:** the functional part and the technical part, one topic per section, each topic with its questions, its proposed options and the `harness.yaml` key its answer sets, if any ([question catalogue](question-catalogue.md)). A language pack adds the options of its language.
- **The technical coverage:** every technical topic of SimpleERP's specifications, design pages, coding rules and harness maps to a topic of the catalogue, a mapping the tool's tests keep ([technical coverage](technical-coverage.md)).
- **The interview record:** `INTERVIEW.md`, one section per topic with the person's answers, the decisions, the proposals still to confirm and the topics left open; paused and resumed; reviewed and confirmed before anything is generated from it.
- **What the answers feed:** the specifications (UC-F4-04), and the technical answers that set up the harness written to `harness.yaml`, so that `hscaffold init` does not ask them again.
- **Graphical interfaces:** the topics of screens, devices, themes and mock-ups are asked only of a project that has a graphical interface ([D28](../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).

## 👤 Personas

[U05 Product owner](../../01-users/personas/u05-product-owner.md), [U01 Team lead](../../01-users/personas/u01-team-lead.md), [U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🚫 Out of scope

- Writing the specification pages: F4 (UC-F4-04 generates them from the record).
- Setting up the project: F1, which reads the technical answers from `harness.yaml`.
- Extracting the rules of an existing project: F2.

## ⚙️ Technical capabilities used

- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)
- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

## 📜 Decisions

[D30](../../06-decisions/product/d30-requirements-interview-skill.md), [D28](../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [D12](../../06-decisions/product/d12-wizard-and-configuration-file.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |
| 📋 |  | [Question catalogue](question-catalogue.md) | 🔄 |
| 🧭 |  | [Technical coverage of SimpleERP](technical-coverage.md) | 🔄 |

---

⬅️ [F10 UI mock-ups and screenshots](../f10-ui-mock-ups-and-screenshots/README.md) · ⬆️ [Up](../README.md)
