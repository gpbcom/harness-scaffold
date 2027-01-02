# 🏠 Harness-Scaffold specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🎯 Vision

**Harness-Scaffold gives any software team the AI-agent harness the project the engine was extracted from is built with, whatever its languages, its
Git host, its project-management tool and its AI coding tool.**

It is an open-source engine and a command line, `hscaffold`, that sets up a new project or adopts an existing one: the
specifications, the rules and what enforces them, the agents, skills and hooks of each AI coding tool, the roadmap and
its tickets planned and run by agents in parallel, the board, GitFlow, the release, a QA persona fleet, several people
working together, mock-ups and screenshots of every screen for projects with a graphical interface, and a requirements
interview that the specifications are generated from. It is **battle tested**: its harness is the one the source project is built
with ([D31](06-decisions/distribution/d31-repository-description-and-topics.md)). Read the
whole vision in [🎯 Vision](00-vision/README.md), and the decisions of the founding interview in
[📜 Decisions](06-decisions/README.md).

| | Section | What it holds |
|---|---|---|
| 🎯 | [Vision](00-vision/README.md) | What Harness-Scaffold is, the problem, objectives, positioning, licence, roadmap, glossary |
| 👤 | [Users](01-users/README.md) | The personas who set up, use and extend the harness |
| 🧩 | [Functional capabilities](02-functional/README.md) | What users do: F1 to F11, each with its use cases, flows, rules, data and terminal screens |
| ⚙️ | [Technical capabilities](03-technical/README.md) | What the engine provides: T1 to T13, each with its requirements and interfaces |
| 📏 | [Non-functional requirements](05-non-functional/README.md) | Platforms, reliability, security, privacy, accessibility, maintainability |
| 📜 | [Decisions](06-decisions/README.md) | Every decision taken, one file each |
| ❓ | [Questions](07-questions/README.md) | Every open or answered question, one file each |
| 🧱 | [Templates](_templates/README.md) | The shape of each kind of page |

## ♻️ Status board

The structure below is proposed from the founding interview of 2026-12-03 ([D1](06-decisions/vision/d1-engine-plus-generated-configuration.md) to
[D26](06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)) and the owner's requests that followed it
([D27](06-decisions/product/d27-several-people-work-with-the-tool.md) to
[D33](06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md) and
[D35](06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md), with
[D34](06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) left to Claude). The owner's answers are decisions (✅); what
Claude proposes to complete them is marked "(Proposed)" (🔄); what no answer settles yet is a question (❓). Every item
page is written; a page still to write would be ⬜.

### Functional capabilities

| | ID | Capability | Phase | Status | Built |
|---|---|---|---|---|---|
| 🧰 | F1 | [Project setup](02-functional/f01-project-setup/README.md) | P2 | ✅ | ✅ built |
| 🔍 | F2 | [Project adoption](02-functional/f02-project-adoption/README.md) | P7 | 🔄 | 🟡 partly (E9.6, E9.12, E9.13) |
| ♻️ | F3 | [Harness lifecycle](02-functional/f03-harness-lifecycle/README.md) | P1 | 🔄 | 🟡 partly (E9.6; no `add`, `remove`, `override` or `unmanage` command) |
| 📚 | F4 | [Specifications](02-functional/f04-specifications/README.md) | P3 | 🔄 | 🟡 partly (E9.11, E9.12; no `spec contradictions` command) |
| 🎫 | F5 | [Tickets](02-functional/f05-tickets/README.md) | P5 | 🔄 | 🟡 partly (E9.4, E9.5, E9.7, E9.10, E9.11, E9.13; no `ticket check`, `show`, `next`, `track` or `efficiency` command) |
| 🗂️ | F6 | [Board, GitFlow and release](02-functional/f06-board-gitflow-and-release/README.md) | P6 | 🔄 | 🟡 partly (E9.3, E9.5, E9.7, E9.8) |
| 📏 | F7 | [Rules and enforcement](02-functional/f07-rules-and-enforcement/README.md) | P3 | ✅ | 🟡 partly (E9.7; no `rule efficiency` command) |
| 🕵️ | F8 | [QA persona fleet](02-functional/f08-qa-persona-fleet/README.md) | P8 | ✅ | 🟡 partly (no `qa scenarios`, `run`, `judge` or `report` command) |
| 👥 | F9 | [Team collaboration](02-functional/f09-team-collaboration/README.md) | P6 | ✅ | 🟡 partly (no `team` or `config` command) |
| 🖼️ | F10 | [UI mock-ups and screenshots](02-functional/f10-ui-mock-ups-and-screenshots/README.md) | P3, P7 | ✅ | 🟡 partly (no `spec gui capture`, `discover` or `draw` command) |
| 🎤 | F11 | [Requirements interview](02-functional/f11-requirements-interview/README.md) | P2, P5 | ✅ | ✅ built |

### Technical capabilities

| | ID | Capability | Phase | Status | Built |
|---|---|---|---|---|---|
| ⚙️ | T1 | [Engine core](03-technical/t01-engine-core/README.md) | P0 | 🔄 | 🟡 partly (E9.4, E9.6) |
| 🧩 | T2 | [Language packs](03-technical/t02-language-packs/README.md) | P2 | 🔄 | 🟡 partly (E9.8) |
| 🌿 | T3 | [Git host adapters](03-technical/t03-git-host-adapters/README.md) | P4 | 🔄 | 🟡 partly (E9.4, E9.5, E9.7, E9.8, E9.10) |
| 🗂️ | T4 | [Project-management adapters](03-technical/t04-project-management-adapters/README.md) | P4 | 🔄 | 🟡 partly (E9.4, E9.7) |
| 🤖 | T5 | [AI coding tool adapters](03-technical/t05-ai-coding-tool-adapters/README.md) | P1 | 🔄 | 🟡 partly (E9.4, E9.5, E9.6, E9.13) |
| 🕸️ | T6 | [Orchestrator](03-technical/t06-orchestrator/README.md) | P5 | 🔄 | 🟡 partly (E9.4, E9.5, E9.6, E9.7, E9.10, E9.11) |
| 📄 | T7 | [Templates and managed files](03-technical/t07-templates-and-managed-files/README.md) | P1 | 🔄 | 🟡 partly (E9.6, E9.7) |
| 🔐 | T8 | [Credentials and safety](03-technical/t08-credentials-and-safety/README.md) | P4 | 🔄 | 🟡 partly (E9.5, E9.6) |
| 🖥️ | T9 | [Terminal experience](03-technical/t09-terminal-experience/README.md) | P0 | ✅ | ✅ built |
| 📦 | T10 | [Distribution](03-technical/t10-distribution/README.md) | P9 | 🔄 | 🟡 partly (E9.3, E9.5) |
| 📖 | T11 | [Documentation](03-technical/t11-documentation/README.md) | P9 | 🔄 | 🟡 partly (E9.3, E9.6, E9.9) |
| 📸 | T12 | [Rendering and capture](03-technical/t12-rendering-and-capture/README.md) | P3, P7 | 🔄 | 🟡 partly (E9.6) |
| 🪝 | T13 | [AI tool settings and hooks](03-technical/t13-ai-tool-settings-and-hooks/README.md) | P1, P3 | 🔄 | 🟡 partly (E9.5, E9.6, E9.7, E9.11, E9.13) |

## 📖 How to read

- **Start here,** then follow the tiles. Every page starts with a breadcrumb (🏠 › section › page) and ends with
  ⬅️ previous · ⬆️ up · ➡️ next links.
- **Functional or technical:** a functional capability (F) is something a user does with the tool; a technical
  capability (T) is something the engine provides to the functional ones.
- **One file per item:** each use case, flow, business rule, entity, terminal screen, requirement, interface,
  decision and question has its own page, its own ID, and links to the items it relates to.
- **Templates:** each kind of page has the shape of its template in [🧱 Templates](_templates/README.md), adapted from
  the source project's to a developer tool ([D25](06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)).
- **Diagrams** are Mermaid blocks. They render on GitHub, and in VS Code with a Mermaid preview extension.
- **Nothing is invented:** what the owner has not answered is a question in [❓ Questions](07-questions/README.md),
  and what Claude proposes is marked "(Proposed)" until the owner confirms it.
- **IDs never change** and are never reused: U01 personas, UC-F1-01 use cases, BR-F1-01 rules, E-F1-01 entities,
  S-F1-01 terminal screens, FL-F1-01 flows, REQ-T01-01 requirements, I-T01-01 interfaces, D1 decisions, Q1 questions,
  and the roadmap's tickets T<phase>.<nn>.

## 🔣 Icon legend

| Icon | Meaning |
|---|---|
| ✅ | Specified: confirmed by the owner |
| 🔄 | Proposed, waiting for the owner's confirmation of its "(Proposed)" items |
| ⬜ | To specify |
| ❓ | Open question |
| 🚫 | Out of scope, or withdrawn |
| ✅ built · 🟡 partly · ⬜ not yet | Built column: every requirement, use case and rule of the capability delivered by done tickets (✅ built), some built and the others in the open epics or the missing commands named (🟡 partly), or nothing of it built yet (⬜ not yet) |
| 🎯 👤 🧩 ⚙️ 📏 📜 | Vision, users, functional, technical, non-functional, decisions |
| 📝 🔀 📏 🗃️ 🖥️ 📌 🔌 | Use case, flow, business rule, entity, terminal screen, requirement, interface |

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 🎯 |  | [Vision](00-vision/README.md) | 🔄 |
| 👤 |  | [Users](01-users/README.md) | 🔄 |
| 🧩 |  | [Functional capabilities](02-functional/README.md) | 🔄 |
| ⚙️ |  | [Technical capabilities](03-technical/README.md) | 🔄 |
| 📏 |  | [Non-functional requirements](05-non-functional/README.md) | ✅ |
| 📜 |  | [Decisions](06-decisions/README.md) | ✅ |
| ❓ |  | [Questions](07-questions/README.md) | ❓ |
| 🧱 |  | [Templates](_templates/README.md) | ✅ |

---

➡️ [Vision](00-vision/README.md)
