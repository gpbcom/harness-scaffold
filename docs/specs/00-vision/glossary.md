🏠 [Harness-Scaffold specifications](../README.md) › 🎯 [Vision](README.md) › 📖 Glossary

# 📖 Glossary

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Terms

| Term | Meaning |
|---|---|
| 🔌 Adapter | The engine's link to one outside tool: a Git host, a project-management tool or an AI coding tool, behind one interface per kind (T3, T4, T5) |
| 🤖 Agent | An AI coding tool session started by the orchestrator for one task, with its tier, its tools and its brief |
| 🎚️ Agent tier | The model and effort an agent kind runs with on each AI coding tool, for example planner and reviewer on the strongest model |
| 🧭 Adopt | `hscaffold adopt`: installing the harness on an existing project, its rules extracted first (F2) |
| 🗂️ Board | The project-management tool's view of the roadmap: one item per phase, epic and ticket, moved between columns (F6) |
| 🧩 Capability | A unit of the specifications: functional (F1 to F11) or technical (T1 to T13) |
| 📋 Coverage file | The table that maps each code item to the specification pages that cover it (retro-specs, F4) |
| 📜 Decision (D) | A choice taken by the owner, with its options and consequences, one page each |
| ✅ Done check | The checks a ticket must pass before its push: the language packs' commands, the documents, the retro-spec gate (F5) |
| 🧭 Drift | A generated file edited by hand: the drift check fails CI on it (F3) |
| ⚙️ Engine | The installable Python library that holds the harness's logic once, for every project (T1) |
| 🛡️ Enforcer | What makes a rule hold: a test, a script, a hook, a workflow, CI, or an agent's reading (F7) |
| 🪜 Epic | A group of tickets of one phase that deliver one part of it |
| 🌐 Global scope | The AI coding tool files installed in the user's own configuration (`~/.claude/`, `~/.gemini/`), serving all their projects (D24) |
| 🤝 Hand-off | The uncommitted patch a worker agent produces in its worktree, integrated by the orchestrator (F5) |
| 🧾 `harness.yaml` | The project's configuration: every answer of the wizard, replayable with no question (D12) |
| 🧑‍💻 Headless mode | An AI coding tool run from a command with a prompt and no interactive session: `claude -p`, `codex exec`, `gemini -p` (D13) |
| 🪝 Hook | A command the AI coding tool runs around an agent's action, such as formatting a file it edited |
| 🧰 `hscaffold` | The command line of Harness-Scaffold (D16) |
| 🧩 Language pack | Everything the harness knows of one language: skeleton, toolchain commands, rules, convention checks, agents' instructions (T2, D3) |
| 📄 Managed file | A file the tool generated and owns, listed in the manifest with its hash, rewritten by `upgrade` (D15) |
| 🧾 Manifest | The list of managed files of a scope, with their template, version and hash (T7) |
| 📦 Module | A part of the harness a project switches on: tickets, specifications, board and release, rules, QA fleet (D9) |
| 🕸️ Orchestrator | The engine part that runs a task graph: waves, agents, worktrees, hand-offs, checks, journal (T6, D13) |
| 🎨 Override | A team's change to a managed file, kept in the overrides folder and merged in at every generation (D15) |
| 👤 Persona | A kind of user of Harness-Scaffold, or, in the QA fleet, of the product under test |
| 🛣️ Phase | A step of the roadmap, P0 to P10, with its epics, sprints and tickets |
| 🗺️ Plan | A ticket's task graph: tasks with their agent, files, dependencies and done criteria, approved by a person (F5) |
| 📁 Project scope | The AI coding tool files installed in the repository, versioned and shared by the team (D24) |
| 🔄 Proposed | What Claude proposes and the owner has not confirmed yet |
| 🕵️ QA persona fleet | AI agents that test the product black-box as its personas would, with deterministic verdicts (F8) |
| 🔁 Retro-spec | Specifying code that was written before its specification, from the code (F4) |
| 📏 Rule | A rule of the harness, with its statement, its reason, its check and its enforcers (F7) |
| 🖼️ Mock-up | An HTML picture of one state of one screen, generated from the screen, entity and persona specifications, for projects with a graphical interface (F10) |
| 📸 Screenshot | The image of a mock-up, or of a running application's screen, at one device size and theme (F10) |
| 🙋 Claim | The mark that one person works on a ticket, held on its board item (F9) |
| 🧱 Skeleton | The files `init` writes for a project's languages: layout, package manager, linters, tests, CI, README, specifications folder |
| 🎤 Interview record | `INTERVIEW.md`: the answers, decisions, proposals and open topics of a requirements interview, the input the specifications are generated from (F11) |
| 📋 Question catalogue | The topics and questions of the requirements interview, functional and technical, with their proposed options (F11) |
| 🧠 Skill | A packaged set of instructions an AI coding tool loads for one kind of task |
| 🕸️ Task graph | The tasks of a plan and their dependencies, run in waves (T6) |
| 🎫 Ticket | A roadmap item `T<phase>.<nn>` with its folder of documents, planned and run by agents (F5) |
| 🌊 Wave | The tasks of a plan that run at the same time, each owning its own files |
| 🪄 Wizard | The guided setup of `hscaffold init`, which writes `harness.yaml` |
| 🌳 Worktree | A Git worktree where one worker agent works apart from the others |

---

⬆️ [Up](README.md) · ➡️ [Roadmap](roadmap/README.md)
