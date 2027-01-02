🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-09 Every generated document takes its icons from one list

# 📌 REQ-T07-09 Every generated document takes its icons from one list

**Status:** ✅ specified

## 🗣️ Statement

Every specification page, ticket document and rule page the engine writes must carry an icon on its title, its section headings, its states and the items it lists, and must take each one from [a single list](#icon-list) in which an icon has one meaning and a meaning has one icon.

## 💭 Why

[D53](../../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md): a reader finds a section or a state at a glance, and learns the icons once for every document. Icons chosen template by template drift apart, which is what happened in the source project, where one icon marks use cases, events and assumptions.

## ☑️ Acceptance criteria

1. Given any specification page, specification index, ticket document or rule page the engine writes, when it is rendered, then its title and each of its section headings start with the icon the list gives them, followed by their words.
2. Given a document that names a state, when it is rendered, then the state's icon comes before its word, and the same state has the same icon and the same word in every document.
3. Given a document that lists items or links to them, when it is rendered, then each item has the icon of its kind.
4. Given the list, when it is loaded, then an icon that appears twice, a kind, section or state with no icon, and an icon with no word are each refused with the entry named.
5. Given an icon changed in the list, when every kind of document is rendered again, then each shows the new one, with no change to a template or to the Python code.
6. Given a template or a Python file of the engine, when the tests read it, then it holds no icon of its own: a template names an entry of the list, and the only icons in Python are the terminal's ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)). A template added later is covered with no change to the test.
7. Given a state that the terminal also shows, when both are compared, then the icon and the word are the same.
8. Given a heading with its icon, when another page links to it, then the link uses an anchor made from its words only, so that adding or changing an icon never breaks a link.
9. Given a page written before the icons, or by hand without them, when `hscaffold spec check` runs, then each heading is matched by its words and the page passes as it did ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). `hscaffold upgrade` gives the icons to the templates and never rewrites a page already written.
10. Given the specifications' home page of a project, when it is written, then it holds the legend of the icons, generated from the list.
11. Given an instruction file, the rule index, a skill or an agent definition rendered for an AI coding tool, when it is written, then it holds no icon of the list, so that what every session loads does not grow ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
12. Given a project that overrides a template ([REQ-T07-03](req-t07-03-overrides-merged-at-every-generation.md)), when the document is rendered, then the override is used as it is, with or without icons, and no check refuses it.
13. Given the personal setting `icons` of the terminal, when a document is written, then the setting does not change it, because the document is shared by the team.

### <a id="icon-list"></a>The icon list

The owner confirmed every icon below on 2026-12-17. The words beside an icon are what the documents write next to it, never the icon alone.

**States**

| Icon | Meaning | Where |
|---|---|---|
| ⬜ | Not started: to specify, no plan | Specification pages, tickets, tasks |
| 🔄 | Under way: proposed, running | Specification pages, tickets, tasks |
| ✅ | Finished: specified, done, passed | Specification pages, tickets, tasks, checks |
| 🟡 | Awaits a person: approval, code review | `PLAN.md` |
| 🟢 | Approved or ready | `PLAN.md`, board |
| 📥 📋 👀 🏁 | Backlog, planned, in review, merged | Board columns, tickets |
| ❌ | Failed | Checks, tasks |
| ⛔ | Blocked by something named | Tasks, tickets |
| ⏳ ⏭️ | Waiting, skipped | Tasks, checks |
| ⚠️ ℹ️ 💡 | Warning, information, next step | Every document |
| 🔒 | Refused | Checks, hand-offs |
| 🚫 | Out of scope, or withdrawn | Specification pages, tickets |

**Kinds of item**, on the title of their page, in the lists and beside each link to one

| Icon | Meaning |
|---|---|
| 🏠 📚 🎯 | The specifications' home page, the specifications a document cites, the vision and its goals |
| 👤 👥 | Persona, team |
| 🧩 ⚙️ 🎚️ | Functional capability, technical capability, non-functional requirement |
| 📝 🔀 📏 | Use case, flow, rule (a business rule or a rule of the harness) |
| 🗃️ 🖥️ | Entity, screen |
| 📌 🔌 | Requirement, interface |
| 📜 ❓ 🧱 | Decision, question, template |
| 🛣️ 🪜 🗓️ 🎫 | Phase of the roadmap, epic, sprint, ticket |
| 🌊 🔧 | Wave, task |
| 🎤 | Requirements interview and its record |

**Sections of a specification page.** A section about a kind of item above takes that kind's icon: 👤 Personas, 📏 Business rules, 🗃️ Entities, 🖥️ Terminal screens, 🔀 Flowchart, 📜 Decisions, ❓ Open questions, 🎯 Goal.

| Icon | Section |
|---|---|
| 📑 🗂️ | Summary, Contents |
| 🗣️ 💭 🗺️ | Statement, Why and Why it matters, Context |
| 🧭 | Purpose |
| ⚖️ 🔑 🖋️ 🌱 | Options, Choice and Answer, Decided by and Owner, Consequences |
| 🔎 🚧 | Examples, Exceptions and known limits |
| 🎛️ | Configurable, Commands and configuration |
| 🏷️ 🧬 ♻️ 🛂 | Fields and data exchanged, Relations, Lifecycle and states, Format and validation |
| 📍 | Applies to, Entry points, Where it is stored |
| 🔗 | Used by, Capabilities used or served, Shown in, Related |
| ⚡ ⏰ 🛫 🛬 | Trigger, Frequency, Preconditions, Postconditions |
| 👣 🛤️ 🚨 | Main flow and steps, Alternative flows, Errors and error flows |
| 🎬 | Sequence diagram |
| 🕹️ 🪛 🔖 | Operations and actions, Implementations and adapters involved, Versioning |
| 🤖 📁 | AI involvement, Files written or changed |
| ☑️ 📊 🚦 🧪 | Acceptance criteria, Measure and budgets, Priority, Tests |
| 🖼️ ⌨️ 📟 ♿ | Mock-up, Non-interactive mode, Narrow terminals and plain output, Accessibility |
| 🩹 ☀️ 🌙 💻 🎓 | Pains, Daily tasks, Occasional tasks, Environment, Skill level |
| 🧺 ⛓️ 🚪 📽️ 🎲 | Scope, Dependencies and constraints, Exit criteria, Demo, Risks |
| 📖 🔣 | How to read, Icon legend |

**Sections of a ticket document or a rule page.** A section that also exists in a specification page keeps the icon above, such as ☑️ Acceptance criteria, 📁 Files and lines changed and 🧪 How to test it.

| Icon | Section |
|---|---|
| 🔭 🆕 | What it delivers or does, What changed |
| 🏗️ | Technical pages it builds on, How it works |
| 🧐 | Assumptions |
| 🕸️ | Dependency graph, task graph |
| 📆 ⏱️ 🪙 | Events, Timings, Tokens |
| 🧾 | Evidence |
| 🔦 🔜 | Look at first, Follow-ups |
| 🔁 🧰 | Rework, Levers of an efficiency report |
| 🛡️ | What enforces a rule, and its check |

**Navigation**, in the breadcrumb and the footer: 🏠 home, ⬅️ previous, ⬆️ up, ➡️ next.

## 📊 Measure

Headings without an icon in the documents the engine writes: 0. Icons with two meanings: 0. Icons written in a template or in Python outside the terminal: 0. Icons without their word: 0.

## 🚦 Priority

Must: the owner decided it in [D53](../../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md). The owner confirmed the icons themselves on 2026-12-17.

## 🔗 Capabilities served

[T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md).

## 🧪 Tests

- Unit tests of the list: each refusal of criterion 4, and the state icons compared with the terminal's theme.
- A test that renders every template of the engine and fails on a heading, a state or a listed item without its icon, and one that fails on an icon written in a template or in Python.
- A test that renders the files an AI coding tool loads and fails on an icon of the list.
- `hscaffold spec check` run on the same sample project with and without icons, with the same result ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.30).

## ❓ Open questions

None: the owner confirmed the icons, criterion 13 and the second half of criterion 9 on 2026-12-17.

---

⬅️ [REQ-T07-08 Changes a project needs come as one previewed change set](req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-10 Team-owned files are never rewritten and never drift](req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)
