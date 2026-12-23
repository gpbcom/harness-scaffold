🏠 [Harness-Scaffold specifications](../README.md) › 🎯 [Vision](README.md) › 📖 Glossary

# 📖 Glossary

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📖 Terms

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
| 📦 Workflow pack | Versioned data that says which steps a ticket goes through, in which order and with which agent kinds, naming no provider, tool or model ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 🧑‍🔧 Agent pack | Versioned, tool-neutral Markdown holding each agent kind's instructions, generic tools and hand-off format, rendered by each adapter ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 🧱 Step kind | One of the few things the engine does in code, such as run an agent, run a fixed command, integrate hand-offs or stop for a person ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 📚 Model catalogue | One per provider: each tier's model, each reasoning level's setting, the turn limit and the prices, updated apart from the engine ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 🏢 Provider | The company whose models an AI coding tool runs, such as Anthropic, OpenAI or Google, with its own catalogue and credit check ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 🧠 Reasoning level | A generic `low`, `medium` or `high` that a provider's catalogue turns into its own setting ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) |
| 🔀 Routing | Running each agent kind on the AI coding tool of the team's choice, the first tool of `ai-tools` by default ([REQ-T06-16](../03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)) |
| 📦 Rule pack | A versioned set of rule files from a Git repository or the registry, pinned in `harness.yaml` ([D45](../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)) |
| 🛡️ Enforcer kind | How a rule is judged: `command`, `pattern`, `structure`, `test` or `review` ([D45](../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)) |
| ❔ Clarification question | The only effect of a V2 check that finds something fishy: a question with options, the recommended one first, applied only with the person's approval ([D47](../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) |
| 📝 Change proposal (delta) | A change written as ADDED, MODIFIED and REMOVED items against the living specifications, opt-in ([UC-F4-11](../02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)) |
| 🌀 Terminology drift | Two words used for one term across the specifications, found by a check over the whole corpus ([BR-F4-10](../02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)) |
| ⚔️ Contradiction | Pages that cite the same IDs and state different values, limits or rules ([UC-F4-09](../02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)) |
| ✅ Verified assignee | The person, confirmed by the engine from a verified account, who a ticket is assigned to before it is planned or run ([D44](../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) |
| 🔗 Real prerequisite | A ticket that builds what another ticket uses, as written in the ticket graph, in place of the whole sprint before ([D48](../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)) |
| 🧩 Common layer | `AGENTS.md` and Agent Skills rendered from the same rules and commands, for an AI coding tool with no adapter ([REQ-T05-11](../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)) |
| 🥊 Head-to-head | The scripted run of BMAD, OpenSpec and Harness-Scaffold on two sample projects, the exit test of 1.0 ([D46](../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)) |
| 🎚️ Three bands | An objective stated as Passable, Good and Excellent ([BR-F11-08](../02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)) |
| 🐕 Dogfooding | The engine managing the files of its own repository, refused unless a maintainer turns it on ([BR-F3-09](../02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)) |

---

⬆️ [Up](README.md) · ➡️ [Roadmap](roadmap/README.md)
