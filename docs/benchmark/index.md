# Harness-Scaffold and the other agent harnesses

Harness-Scaffold keeps the work of an AI coding agent checked, from the specifications to a reviewed commit. This page
puts it beside the other agent harnesses and spec-driven tools. Every score comes from a public source, and every
source carries the date it was read.

<!-- benchmark:figures -->

Sources read on 2026-12-30. Version scored: 1.0.0.

| Key figure | Value |
| --- | --- |
| Other tools scored | 9 |
| Criteria | 42 |
| Sources cited | 84 |

<!-- /benchmark:figures -->

## What Harness-Scaffold does best

Five capabilities of the engine stand apart on the rows the benchmark scores for it. For each one, the nearest
contender and its source are named, so that the comparison can be checked.

- **Rules proved, each with an enforcer that is not an agent.** A rule is written as data in any language and proved on
  a broken and a clean example, and a script or a hook decides whether it holds. It matters because a rule added as a
  best practice becomes a test, not a sentence. The nearest contender is [Claude Code](https://code.claude.com/docs/en/hooks.md),
  whose advice is that a rule should be a deny rule, a hook or a CI check. The evidence is in
  [the rules chapter](../manual/f07-rules-and-enforcement.md) of the user manual.
- **Specifications with IDs, checked by script.** Each specification page holds its own ID, and the engine checks,
  lists and cites those IDs, so a broken link to a requirement is found at once. It matters because the specifications
  stay traceable as they grow. The nearest contender is [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD),
  which also traces its specifications by ID. The evidence is in
  [the specifications chapter](../manual/f04-specifications.md) of the user manual.
- **Deterministic gates.** An exit code of a script decides whether a ticket may move on, so a step does not depend on
  an agent's reading. It matters because a gate that a script decides cannot be talked past. The nearest contender is
  [Kiro](https://kiro.dev/docs/enterprise/governance/), whose governance also enforces checks at set points. The evidence
  is in [the tickets chapter](../manual/f05-tickets.md) of the user manual.
- **Git workflow and pull requests, with one commit per ticket.** Each ticket is one reviewed commit, on a branch that
  a pull request merges once the checks pass. It matters because every change stays reviewable and reversible. The
  nearest contender is [GSD Core](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), which also
  configures its Git workflow. The evidence is in
  [the board, GitFlow and release chapter](../manual/f06-board-gitflow-and-release.md) of the user manual.
- **Upgrades that never lose a team's text.** Packs are signed and pinned, a lock file keeps the previous pin, and a
  three-way merge runs at every level, so an upgrade is reversible. It matters because a team's own changes survive a
  new release. The nearest contender is [GSD Core](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md),
  whose overlays and reapply keep local changes. The evidence is in [the lifecycle chapter](../manual/f03-harness-lifecycle.md)
  of the user manual.

### The evidence behind it

The design is the harness that SimpleERP is built with, and this repository's own bootstrap harness runs it today. The
figures below are those harnesses' and not the engine's: the engine is the generic form of that harness, and it does not
yet run its own tickets. The saving the engine brings is not measured.

<!-- benchmark:evidence -->

| Figure | Value | Basis |
| --- | --- | --- |
| Tokens used by SimpleERP's harness in its phase P0 | 1.24 billion | The project's own measurement of SimpleERP's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
| Tickets delivered in SimpleERP's phase P0 | 25 | The project's own measurement of SimpleERP's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
| Tokens of the coordinating agent, which the engine replaces with code | 754 million | The project's own measurement of SimpleERP's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
| Lessons of the bootstrap harness closed with a fix, a test and a rule | 112 of 138 | The lesson log of this repository's bootstrap harness, read on 2026-12-23. Eleven lessons were worked around by hand, fourteen are open and one is closed by design. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md), read 2026-12-23 (vendor) |
| Tokens counted in the phase P0 report of the bootstrap harness | 113.14 million | The phase report of P0 of this repository's bootstrap harness, read on 2026-12-23. It measures the tokens of the phase's runs; the saving the engine brings is not measured. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md), read 2026-12-23 (vendor) |
| Tokens counted in the phase P1 report of the bootstrap harness | 244.70 million | The phase report of P1 of this repository's bootstrap harness, read on 2026-12-23. It measures the tokens of the phase's runs; the saving the engine brings is not measured. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md), read 2026-12-23 (vendor) |
| Tokens counted in the phase P2 report of the bootstrap harness | 373.77 million | The phase report of P2 of this repository's bootstrap harness, read on 2026-12-23. It measures the tokens of the phase's runs; the saving the engine brings is not measured. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md), read 2026-12-23 (vendor) |
| Tokens counted in the phase P4 report of the bootstrap harness | 409.98 million | The phase report of P4 of this repository's bootstrap harness, read on 2026-12-23. It measures the tokens of the phase's runs; the saving the engine brings is not measured. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md), read 2026-12-23 (vendor) |
| Tokens counted in the phase P8 report of the bootstrap harness | 179.87 million | The phase report of P8 of this repository's bootstrap harness, read on 2026-12-23. It measures the tokens of the phase's runs; the saving the engine brings is not measured. [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md), read 2026-12-23 (vendor) |

<!-- /benchmark:evidence -->

## The measured head-to-head

The head-to-head runs BMAD Method, OpenSpec and Harness-Scaffold on the same sample project. It measures the tokens used,
the elapsed time, the minutes of the person, the defects found after the merge and the ambiguities found. Its result is
in [the head-to-head result](../head-to-head/result.md). The run has not been made, so the table below shows no score.

<!-- benchmark:head-to-head -->

The full run of the head-to-head has not been made: the result is pending and no score is shown.

| Contender | Version |
| --- | --- |
| bmad | not measured |
| openspec | not measured |
| harness-scaffold | not measured |

<!-- /benchmark:head-to-head -->

## Who is best for what

The table names, for each group of the matrix, the tool that scores best on it. The guide by context and the
combinations say which tool suits which situation, and when two of them work well together.

<!-- benchmark:best-for -->

| Group | Best scored |
| --- | --- |
| Identity | Harness-Scaffold |
| Specifications | BMAD Method, Spec Kit, GSD Core |
| Execution | Harness-Scaffold, Kiro |
| Control | Harness-Scaffold |
| Team and product | BMAD Method |
| Operations | Claude Code |
| Measured by the head-to-head | none |
| Ambiguity, wording and scale | Harness-Scaffold, OpenSpec, GSD Core, Kiro |

<!-- /benchmark:best-for -->

### Which tool, by context

<!-- benchmark:contexts -->

| Context | Use | Why | Where Harness-Scaffold stands |
| --- | --- | --- | --- |
| A team that must change its method often, across AI tools, and keep its controls | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | Packs are data, merged three ways at an upgrade, and the controls stay in place whatever a pack changes. | Built, with the upgrades and overrides row at ✅: a manifest with hashes, overrides, a drift check and a three-way merge at upgrade; and five AI tools configured fully. |
| A company that must push one policy to every developer now | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://blog.github.com/changelog/?label=copilot), [Kiro](https://kiro.dev/changelog/), [Tessl](https://registry.npmjs.org/@tessl/cli) | Admin consoles, locks and device-management pushes are delivered today, and Tessl's install policies apply at three levels. | Built: each AI tool's settings are merged key by key (the settings and hooks row at ✅). A company level read from a Git repository, with locked keys, is not built yet (ships in 1.0.0, T9.48). There is no admin console and no device-management push, so a company pushes its policy through each tool. |
| A team that wants the harness to learn from its sessions now | [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [Tessl](https://registry.npmjs.org/@tessl/cli), [Backpass](https://github.com/kunchenguid/backpass), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) | Automatic or human-gated learning is built in these tools, and the host's memory keeps notes between sessions. | Not built: Harness-Scaffold has no memory and reads no transcript. Its levers come from counted facts in the phase reports, and a person writes each lesson. |
| Testing whether a skill or prompt change helps | [Tessl](https://registry.npmjs.org/@tessl/cli), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) | These tools have evaluations with baselines built today; GitHub Copilot's Evals are in preview. | Partly built: a suite replays three reference tickets on the changed and the current version of a pack, a brief or a tier (`tests/e2e/replay/`). It runs with stand-in agents, and its runs with the real tools are not made yet. No test of whether a skill's description triggers, and no blind A/B. |
| The lightest start, for small changes | [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills) | These tools carry little process, so a small change needs few steps. | Heavy by default: learning-curve-and-process-weight is 🟡. A quick pack for a small ticket keeps the plan approval and the code review, and ships in 1.0.0. |
| A full SDLC method, with discovery | [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | BMAD covers discovery with its persona agents; Harness-Scaffold runs the tickets with gates, and BMAD's method can be imported into it. | Built: spec-model and ids-and-traceability are ✅, with one page per item and a gate on code that no specification covers. Discovery is 🟡 on elicitation and defining the needs. |
| Several vendors' agents in one run, today | [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [GitHub Copilot](https://blog.github.com/changelog/?label=copilot), [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) | Cross-runtime execution is built in these tools, so one run can use agents from several vendors. | Built (ai-tools ✅): `orchestrator.routing` runs each agent kind on its own tool of `ai-tools` (`src/hscaffold/engine/orchestrator/routing/`), so one run can use the agents of several vendors. By default, every kind runs on the first tool. |
| Local or open-weight models | [Codex CLI](https://learn.chatgpt.com/docs/changelog), [OpenCode](https://github.com/anomalyco/opencode), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0) | These tools have providers for local and open-weight models built in, and GSD Core runs reviewer lanes on them. | Built through one adapter: OpenCode runs the packs on any provider it reaches, local models included (`src/hscaffold/extension/adapter/ai/opencode/`). No cell scores local or open-weight models. |
| A regulated team, where every rule needs proof | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | Each rule is proved on a broken and a clean example, each has an enforcer that is not an agent, and each run keeps a record. | Built: rule-enforcement and deterministic-gates are ✅, with a non-agent enforcer for each rule and fixed commands decided by exit code. |
| A solo developer on one tool | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Superpowers](https://github.com/obra/superpowers), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2) | The tool's own features cover most of the need, and a skill pack or a light change format adds the rest with nothing to orchestrate. | Not the best fit: the engine's default is the heaviest read, and it needs a repository with specifications to run. |

<!-- /benchmark:contexts -->

### Combinations

<!-- benchmark:combinations -->

| Combination | Tools | How | Why |
| --- | --- | --- | --- |
| Harness-Scaffold with Tessl | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold), [Tessl](https://registry.npmjs.org/@tessl/cli) | Tessl evaluates and distributes skills, and Harness-Scaffold runs the tickets with those skills under its gates. | Each tool does the part it does best, and neither has to build the other's. |
| BMAD or OpenSpec imported into Harness-Scaffold | [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | The team keeps its discovery in BMAD or its deltas in OpenSpec, and the importer brings them into Harness-Scaffold to run. | The importer for each is built (T7.11), so the method moves without a rewrite. |
| Superpowers or mattpocock/skills as a skill pack | [Superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | The skills of the two tools become a skill pack, which runs under Harness-Scaffold's gates. | This needs a pack kind for skills, which is not built yet (ships in 1.0.0, T9.47). Until then, the team installs the skills by hand. |
| Any of them on Claude Code or Codex with managed settings | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog) | The method runs on Claude Code or Codex, and the organisation's managed settings hold the policy for every developer. | Both platforms deliver managed settings with locks, so a company's policy is set once for each developer. |

<!-- /benchmark:combinations -->

## The matrix by group

Each group of the matrix has one score grid, with its criteria as rows and the tools as columns. Each cell is coloured
and holds its symbol, with a legend under the grid. Below the grids, one stacked bar per tool counts its ✅, 🔌, 🟡
and ❌ cells out of the criteria compared, and each segment shows its number. The bars are sorted by their ✅ count. A
Harness-Scaffold cell marked `ships in 1.0.0` rests on a ticket of the roadmap's phases P0 to P9.

<!-- benchmark:matrix -->

![How many of the 32 criteria counted each scored tool scores ✅, 🔌, 🟡 or ❌, as one stacked bar per tool, the bars sorted by their ✅.](chart/matrix.svg)

| Tool | ✅ | 🔌 | 🟡 | ❌ | Compared |
| --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | 17 | 0 | 11 | 0 | 28 of 32 |
| GSD Core | 14 | 0 | 8 | 1 | 23 of 32 |
| Kiro | 13 | 0 | 9 | 0 | 22 of 32 |
| BMAD Method | 11 | 2 | 10 | 1 | 24 of 32 |
| Claude Code | 10 | 1 | 6 | 7 | 24 of 32 |
| Spec Kit | 8 | 6 | 10 | 0 | 24 of 32 |
| Superpowers | 5 | 0 | 13 | 7 | 25 of 32 |
| OpenSpec | 5 | 0 | 11 | 9 | 25 of 32 |
| Ruflo | 3 | 4 | 8 | 6 | 21 of 32 |
| Task Master | 3 | 0 | 16 | 5 | 24 of 32 |

**Identity**

![Score grid of the group Identity, with 6 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-identity.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Form factor | ➖ Python engine and the `hscaffold` command, which runs workflow packs and generates each AI tool's files as managed files (`src/hscaffold/command/`, `src/hscaffold/engine/managed/`). ([evidence](../technical/architecture.md#overview)) | ➖ Skills pack, npx installer, modules; optional BMad Loop CLI | ➖ Python CLI, integrations, extensions, presets, workflow engine | ➖ Node CLI, skills, schemas, presets | ➖ npx installer of commands, agents, skills and a `gsd-tools` CLI | ➖ Proprietary IDE, CLI, web | ➖ Skills plugin | ➖ npm CLI, MCP, daemon, plugins | ➖ MCP server plus CLI | ➖ The AI tool itself |
| Licence | ➖ Apache-2.0, as the footer of the technical documentation states. ([evidence](../technical/architecture.md)) | ➖ MIT with a trademark notice | ➖ MIT | ➖ MIT | ➖ MIT | ➖ Proprietary | ➖ MIT | ➖ MIT | ➖ MIT plus Commons Clause | ➖ Commercial |
| Maturity | ➖ Version 1.0.0; `hscaffold release` runs every suite and writes the changelog and the release notes. ([evidence](../manual/f06-board-gitflow-and-release.md#release-a-version)) | ➖ 57k stars, about 170 contributors, 3 releases in 20 days | ➖ 157k stars, about 391 contributors, GitHub-backed | ➖ 78k stars, Radar Trial | ➖ 12.5k stars (64k archived) | ➖ AWS; IDE released almost daily | ➖ 343k stars | ➖ 85k stars, 15 releases in 20 days | ➖ 29k stars, no release since 2026-03-31 | ➖ Vendor product, about 21 versions in 20 days |
| Install and platforms | ✅ Binary, PyPI, Homebrew, winget and Scoop channels, and install scripts with checksums and signing (`packaging/`); one release pipeline for every channel and a plugin in the Claude Code and Codex marketplaces (ships in 1.0.0, T9.07, T9.13). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | ➖ npx; native plugin marketplaces of Claude Code, Codex, Copilot and Cursor | ➖ uv; three OS; PowerShell 7 from the next minor | ➖ curl, PowerShell, npm, brew | ➖ npx, Node | ➖ Installer per OS; account | ➖ Plugin per harness, in both vendors' marketplaces | ➖ npx; SLSA provenance | ➖ npm or MCP add | ➖ Native |
| AI tools | ✅ Adapters for Claude Code, Codex, Gemini, Cursor and Antigravity, and the `AGENTS.md` common layer for any other tool (`src/hscaffold/extension/adapter/ai/`); an adapter for an open multi-provider coding agent (ships in 1.0.0, T5.26). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ➖ Claude Code, Codex, Cursor, Copilot CLI, Qwen, Antigravity and any skills tool | ✅ 43 built-in integrations plus 1 community (the previous benchmark said 48) | ✅ 30 or more (vendor) | ✅ Many runtimes, a `capability.json` each | ➖ Itself | ✅ About 15 | ➖ Claude Code, Codex, Grok Build, Antigravity | ➖ Many editors | ➖ Itself |
| Languages | ✅ Python and TypeScript language packs, and a generic pack whose commands the project declares (`src/hscaffold/extension/pack/`); rules in any language. ([evidence](../technical/architecture.md)) | ➖ Any | ➖ Any | ➖ Any | ➖ Any | ➖ Any | ➖ Any | ➖ Any | ➖ Any | ➖ Any |

**Specifications**

![Score grid of the group Specifications, with 8 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-specifications.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Spec model | ✅ One page per item with its ID, sections, links and flowcharts checked (`src/hscaffold/module/spec/`); delta changes, opt-in (`src/hscaffold/module/spec/change/`). ([evidence](../manual/f04-specifications.md)) | ✅ Ticket tree, PRD, architecture; EARS criteria (7.2) | ✅ Constitution; spec, plan, tasks | ✅ Living specs plus deltas | ✅ `.planning/` per phase | ✅ EARS, design, tasks | 🟡 Design doc and plan, skipped for small fixes (7.1) | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 PRD to tasks | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| IDs and traceability | ✅ IDs checked, and a gate on code the specifications do not cover (`src/hscaffold/module/spec/coverage/`); `hscaffold spec impact` (`src/hscaffold/module/spec/impact/`); `covers` in plan tasks (`src/hscaffold/module/ticket/plan/`). ([evidence](../manual/f04-specifications.md)) | ✅ `covers`, `after`, and requirement IDs traced to review with `tickets.py trace` (7.2) | 🟡 By convention; LLM `analyze` | 🟡 Requirement names; `validate` | 🟡 REQ-IDs, coverage gate | 🟡 IDE links | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Task IDs | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| Elicitation | 🟡 The requirements interview, facilitated by a panel of role agents, with objectives in three bands (`src/hscaffold/module/setup/interview/`); a test keeps the technical coverage of its topics. ([evidence](../manual/f11-requirements-interview.md)) | ✅ Deepest; a brief that adapts to the stakes (7.2) | 🟡 `clarify` | 🟡 `explore` | ✅ Questioning, ambiguity score | 🟡 Chat drafting | ✅ Brainstorming | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Plan mode |
| Defining the needs | 🟡 An interview record cannot be confirmed until every topic has a state (`src/hscaffold/module/setup/`); the pages are drafted by writer and reviewer agents, and a person reads them. ([evidence](../manual/f11-requirements-interview.md)) | ✅ Brief and PRD, three bands | ✅ Prioritised stories, `FR-nnn`, success criteria | 🟡 Proposal | ✅ Requirements with out of scope | ✅ EARS stories | 🟡 Goals and non-goals | 🔌 SPARC plugin | 🟡 PRD templates | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| Semantic ambiguity | 🟡 Scripts find vague words, placeholders, missing measures, glossary drift and contradiction candidates (`src/hscaffold/module/spec/wording/`, `src/hscaffold/module/spec/contradiction/`); they only ask and never block a change, and an agent confirms each contradiction. ([evidence](../manual/f04-specifications.md)) | 🟡 Tags, open questions, rubric | ✅ Markers, `clarify`, `analyze` (prompts) | 🟡 `validate` keywords | ✅ Ambiguity gate scored by the agent | ✅ Solver over formalised requirements | 🟡 Builder-guess check | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Glossary heading | 🟡 Asks |
| Entities and data model | 🟡 Entity pages, a gate on unspecified states, and a data model drafted by agents and enforced by the engine (`src/hscaffold/module/spec/`); every entity used and named once (ships in 1.0.0, T3.38). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)) | 🟡 Shared nouns | ✅ `data-model.md` | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Schema-drift gate | 🟡 Design data models | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🔌 SPARC | 🟡 Template section | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| Personas | 🟡 Persona pages named by use cases and screens, and checked by the engine (`src/hscaffold/module/spec/`); used and named once (ships in 1.0.0, T3.38); the pages are written by agents. ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)) | ❌ By design | 🟡 Journeys | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Stories name the user | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❔ Unknown in the sources read on 2026-12-23. | 🟡 Template heading | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| Brownfield and reverse engineering | 🟡 A scan of an existing repository, rules taken from its instructions, linters and CI (`src/hscaffold/module/adoption/`); installation with backups after a review of the proposed rules (ships in 1.0.0, T7.07); conventions inferred by agents and screen specifications drawn from code, as proposals (ships in 1.0.0, T7.05, T7.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md)) | ✅ Deep recon | 🟡 `init --here` | ✅ Brownfield-first | ✅ Onboard, map | 🟡 Steering; imports Claude Code and Codex memories | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 `migrate` | 🟡 The benchmark of 2026-12-23 gives this score with no note. |

**Execution**

![Score grid of the group Execution, with 4 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-execution.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Planning graph | 🟡 A planner agent drafts the plan; waves, file ownership, the plan check and the plan's questions are run by the engine (`src/hscaffold/module/ticket/plan/`). ([evidence](../manual/f05-tickets.md)) | 🟡 Stories with `after` | 🟡 `[P]` marks | ❌ Checklist | ✅ Waves, plan checker | ✅ Dependency waves | 🟡 Bite-sized tasks | 🟡 Swarms | ✅ `next` | 🟡 Workflows, agent teams |
| Parallel execution and worktrees | ✅ Waves run in their own git worktrees (`src/hscaffold/engine/orchestrator/worktree/`), with hand-offs and limits on the agents at once. ([evidence](../manual/f05-tickets.md)) | ✅ An `orchestrator` setting runs parallel workers in worktrees (7.3, one day old) | 🔌 Community | 🟡 One store checkout per worktree (2.4.0); no runner | ✅ Waves, optional worktrees | ✅ Parallel subagents (CLI 3.10.3) | 🟡 Subagent per task | ✅ Swarms (vendor) | 🟡 Loop | ✅ Subagents up to 64, workflows |
| Who runs the agents | ✅ The Python engine runs each agent through its tool's headless mode, with a journal to resume a run (`src/hscaffold/module/ticket/run/`); the step performers are wired to the workflow pack (ships in 1.0.0, T5.07). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ➖ The chat; BMad Loop | ➖ The chat; workflow engine | ➖ The chat | ➖ A top-level chat agent | ➖ Kiro | ➖ The chat | ➖ The chat, a daemon | ➖ The chat; `tm loop` | ➖ Itself; workflows resume after a failure (2.1.345) |
| Headless or CI | ✅ Replay from `harness.yaml` and pipelines for each Git host (`src/hscaffold/extension/adapter/git/`); Antigravity needs cached credentials, which `agy login --no-browser` obtains. ([evidence](../manual/f01-project-setup.md)) | 🟡 Loop contract | ✅ Workflow engine, resume | 🟡 `--json` | 🟡 Autonomous mode, autopause | ✅ Headless CLI; untrusted headless runs (3.11.0) | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ `-p`, SDK, Action |

**Control**

![Score grid of the group Control, with 6 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-control.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Deterministic gates | ✅ Fixed commands run by the engine decide by exit code: the done check on the change merged onto its target (`src/hscaffold/module/ticket/done/`), and the specification, drift and coverage gates (`src/hscaffold/module/spec/coverage/`). ([evidence](../manual/f05-tickets.md)) | 🟡 `tickets.py`; reviews are prompts | 🟡 Gate steps; hooks | ✅ Structural `validate` | 🟡 Mixed | ✅ Hooks | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ Hooks you write |
| Rule enforcement | ✅ A rule index and pages, and a registry with a non-agent enforcer for each rule (`src/hscaffold/module/rule/enforcer/`); rules proved on a broken and a clean example, enforcer kinds and rule packs (`src/hscaffold/module/rule/pack/`). ([evidence](../manual/f07-rules-and-enforcement.md)) | 🟡 `rules.toml` with globs, prompts | 🟡 Constitution | 🟡 Rules in config | 🟡 Guard hooks | ✅ Steering, hooks, managed policy | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ Mechanism; no catalogue |
| AI tool settings and hooks | ✅ Five tools configured fully, their settings merged key by key (`src/hscaffold/engine/managed/`), and a hook catalogue (`src/hscaffold/module/rule/hook/`); MCP files merged key by key for every tool, TOML included, guards that refuse when they are missing or crash, and team-owned files that never drift (ships in 1.0.0, T9.38, T9.39, T9.42). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | 🔌 TEA hooks for Claude Code | 🟡 Its hooks in ten tools' configs | ❌ The benchmark of 2026-12-23 gives this score with no note. | ✅ Hooks wired per runtime; settings for Claude Code | ✅ Native | 🟡 One hook | ✅ Claude Code settings; keeps others' since v3.84 | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ Mechanism |
| Review | 🟡 A read-only reviewer agent, with two rounds before the person decides, and the person's code review recorded (`src/hscaffold/module/ticket/review/`); review lenses run in parallel (ships in 1.0.0, T5.21). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ Rewritten with effort levels and `review_model` (7.3) | 🟡 `analyze` | 🟡 `verify` | ✅ Verifier | ✅ Reviewer, timing configurable | ✅ Fix loop, five rounds at most | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | ✅ `/code-review`, Code Review |
| Git workflow and pull requests | ✅ GitFlow with one commit and one automerge pull request per ticket (`src/hscaffold/module/ticket/finish/`), branch verdicts (`src/hscaffold/module/board/branch/`), and open pull requests rebased after a merge (`src/hscaffold/module/board/branch/rebase/`). ([evidence](../manual/f06-board-gitflow-and-release.md)) | 🟡 Local commits; refuses `main` without consent | 🔌 Git extension | ❌ The benchmark of 2026-12-23 gives this score with no note. | ✅ Atomic commits, `/gsd-ship` with `gh` | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 Branches off `main` (7.1) | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. |
| PM and board | ✅ Adapters for GitHub Projects, Jira, GitLab, Linear, Trello, Notion and Shortcut (`src/hscaffold/extension/adapter/pm/`), and a board created from the roadmap (`src/hscaffold/module/board/`); cards moved as tickets progress and the board shown in the terminal (ships in 1.0.0, T6.02, T6.03). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)) | 🟡 Mappings for Jira, Linear, GitHub Issues, Notion, Trello | 🔌 Jira, GitHub Issues | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❔ Unknown in the sources read on 2026-12-23. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Paid cloud | 🔌 MCP |

**Team and product**

![Score grid of the group Team and product, with 4 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-team.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Several people | ✅ People and roles, claims, approvals by the people named and a verified assignee (`src/hscaffold/module/ticket/assignee/`, `src/hscaffold/module/ticket/approval/`); a start rule across machines (ships in 1.0.0, T6.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)) | ✅ Team and personal customisation, workspace layer | 🟡 Shared `.specify/`, bundles | 🟡 Stores (beta) | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ Organisation sign-in | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❔ Unknown in the sources read on 2026-12-23. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 Managed settings |
| Black-box QA | 🟡 Fleet contracts, an isolated runner, verdicts by script, and bugs filed and replayed (`src/hscaffold/module/qa/`, `src/hscaffold/module/qa/verdict/`); the personas are played by agents. ([evidence](../manual/f08-qa-persona-fleet.md)) | 🔌 TEA; `bmad-qa-generate-e2e-tests` retired (7.3) | 🔌 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 UAT | 🟡 Property tests | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🔌 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| UI mock-ups and screenshots | 🟡 Screenshots per device and theme with their checks (`src/hscaffold/module/spec/screenshot/`), and the screens of a running app found; mock-ups of every screen state are drawn by agents (`src/hscaffold/module/spec/mockup/`), and screens drawn from code are proposals (ships in 1.0.0, T7.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md)) | 🟡 UX agent | 🔌 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | ✅ UI contract, Playwright or Chrome MCP | ❔ Unknown in the sources read on 2026-12-23. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🔌 The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. | ❌ The benchmark of 2026-12-23 gives this score with no note. |
| Upgrades and overrides | ✅ A manifest with hashes, overrides, a drift check and a three-way merge at upgrade (`src/hscaffold/engine/managed/`, `src/hscaffold/module/lifecycle/upgrade/`); team-owned files are never rewritten and never drift (ships in 1.0.0, T9.38). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | ✅ Sparse overrides survive; setup moves them on renames | ✅ Refresh only untouched files, block on edits | 🟡 Asks before replacing edits (2.4.1) | ✅ Local patches reapplied interactively | ✅ Auto-update | ✅ Plugin updates | 🟡 Install manifest (v3.84) | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ The benchmark of 2026-12-23 gives this score with no note. |

**Operations**

![Score grid of the group Operations, with 4 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-operations.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Progress and cost observability | ✅ A report every two minutes with each agent's state and turns (`src/hscaffold/module/ticket/progress/`), and tokens per agent kind and model; the cost from the catalogue's prices (ships in 1.0.0, T5.25), once the prices are catalogued. ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | 🟡 Through `bmad-eval` and Loop | 🔌 Community | ❌ The benchmark of 2026-12-23 gives this score with no note. | 🟡 Session report with an estimate | 🟡 Credits, no tokens | 🟡 Maintainer tool | ✅ Cost tracker | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ `/usage`, OTel cost per request |
| Documentation | ✅ Technical documentation and guides to write a pack or an adapter (`docs/technical/`); the user manual, this site and the README, published at each release (ships in 1.0.0, T9.08, T9.10, T9.11). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | ✅ The benchmark of 2026-12-23 gives this score with no note. | ✅ Cheat sheet, environment reference | 🟡 Several docs-lab pages are skeletons | ✅ The benchmark of 2026-12-23 gives this score with no note. | ✅ The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | 🟡 The benchmark of 2026-12-23 gives this score with no note. | ✅ The benchmark of 2026-12-23 gives this score with no note. | ✅ The benchmark of 2026-12-23 gives this score with no note. |
| Learning curve and process weight | 🟡 Heavy by default; a `quick` workflow pack for a small ticket keeps the plan approval and the code review (ships in 1.0.0, T5.18). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ Effort levels, routing by blast radius | ➖ Medium; `lean` preset | ✅ Light; `propose` or `ff` | ➖ Heavy surface; `/gsd-quick` | ➖ Medium; Quick Spec | ✅ Light; short path (7.1) | ➖ Heavy | ✅ Light | ✅ None added |
| Lock-in | ➖ Low to medium: Markdown files, each tool's own files, Apache-2.0 and an uninstall; the engine, `harness.yaml` and the packs' schema are what a team keeps. ([evidence](../technical/architecture.md)) | ➖ Low | ➖ Low | ➖ Low | ➖ Low | ➖ Medium to high | ➖ Very low | ➖ Medium; `eject` exists | ➖ Low to medium | ➖ The vendor |

**Measured by the head-to-head**

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tokens used | pending | pending | ❔ | pending | ❔ | ❔ | ❔ | ❔ | ❔ | ❔ |
| Elapsed time | pending | pending | ❔ | pending | ❔ | ❔ | ❔ | ❔ | ❔ | ❔ |
| Minutes of the person | pending | pending | ❔ | pending | ❔ | ❔ | ❔ | ❔ | ❔ | ❔ |
| Defects found after the merge | pending | pending | ❔ | pending | ❔ | ❔ | ❔ | ❔ | ❔ | ❔ |
| Ambiguities found | pending | pending | ❔ | pending | ❔ | ❔ | ❔ | ❔ | ❔ | ❔ |

<!-- /benchmark:matrix -->

### Ambiguity, wording and scale

The first release detects ambiguity and only asks: a finding is a question, and no finding blocks a change. Wording is
checked by script, against rules on the words of a requirement, a glossary and the drift of its terms. The contradiction
search runs over the whole corpus: a script picks the pairs, and an agent judges them, so that judgement is 🟡. The
"Scale of the specification corpus" row shows where the engine stands on scale.

A finding only asks. No finding blocks a change, and an unanswered question in continuous integration is a warning line.

<!-- benchmark:ambiguity -->

![How many of the 5 criteria counted each scored tool scores ✅, 🔌, 🟡 or ❌, as one stacked bar per tool, the bars sorted by their ✅.](chart/ambiguity.svg)

| Tool | ✅ | 🔌 | 🟡 | ❌ | Compared |
| --- | --- | --- | --- | --- | --- |
| OpenSpec | 3 | 0 | 2 | 0 | 5 of 5 |
| GSD Core | 3 | 0 | 2 | 0 | 5 of 5 |
| Kiro | 3 | 0 | 2 | 0 | 5 of 5 |
| Harness-Scaffold | 3 | 0 | 2 | 0 | 5 of 5 |
| BMAD Method | 2 | 0 | 3 | 0 | 5 of 5 |
| Spec Kit | 2 | 0 | 3 | 0 | 5 of 5 |
| Ruflo | 0 | 1 | 1 | 3 | 5 of 5 |
| Task Master | 0 | 0 | 3 | 2 | 5 of 5 |
| Superpowers | 0 | 0 | 2 | 3 | 5 of 5 |
| Claude Code | 0 | 0 | 2 | 3 | 5 of 5 |

**Ambiguity, wording and scale**

![Score grid of the group Ambiguity, wording and scale, with 5 criteria as rows and 10 tools as columns, every cell of which the table below gives.](chart/grid-ambiguity.svg)

| Criterion | Harness-Scaffold | BMAD Method | Spec Kit | OpenSpec | GSD Core | Kiro | Superpowers | Ruflo | Task Master | Claude Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Finding and resolving ambiguity | ✅ Clarification questions in place of refusals, with vague words and missing measures found by script (`src/hscaffold/module/spec/clarification/`); a finding asks and never blocks a change. ([evidence](../manual/f04-specifications.md)) | 🟡 Prompts. | ✅ Markers, `clarify`, `analyze` (prompts). | 🟡 Prompt-only or partial. | ✅ Ambiguity gate. | ✅ Solver. | 🟡 Prompt-only or partial. | ❌ None. | ❌ None. | 🟡 Prompt-only or partial. |
| Wording and vocabulary | ✅ Wording rules (SHALL or MUST, a scenario, no TBD, a length and a vague-word list), with a glossary and terminology drift (`src/hscaffold/module/spec/wording/`, `src/hscaffold/module/spec/glossary/`). ([evidence](../manual/f04-specifications.md)) | 🟡 Prompt-only or partial. | ✅ Native or deterministic, documented. | ✅ Native or deterministic, documented. | 🟡 Prompt-only or partial. | ✅ EARS. | ❌ None. | ❌ None. | 🟡 Prompt-only or partial. | ❌ None. |
| Modelling complex business logic | 🟡 Rule pages with examples and exceptions, and entity lifecycles under a gate (`src/hscaffold/module/spec/`); the edge and prohibition probes come from the facilitated interview, drafted by agents. ([evidence](../manual/f11-requirements-interview.md)) | 🟡 EARS (read in v7.2). | 🟡 Prompt-only or partial. | 🟡 Prompt-only or partial. | ✅ Probes. | ✅ Native or deterministic, documented. | 🟡 TDD. | 🔌 Through an extension or plugin. | ❌ None. | ❌ None. |
| Scale of the specification corpus | 🟡 One item per page, a byte budget, a whole-tree check, and a contradiction search across the corpus from the ID graph (`src/hscaffold/module/spec/contradiction/`); an agent confirms each candidate pair. ([evidence](../manual/f04-specifications.md)) | ✅ Sharding. | 🟡 One feature. | ✅ Native or deterministic, documented. | 🟡 Prompt-only or partial. | 🟡 One feature. | ❌ None. | 🟡 Prompt-only or partial. | 🟡 Prompt-only or partial. | 🟡 Prompt-only or partial. |
| Traceability and change | ✅ Code-to-specification gate, `hscaffold spec impact`, deltas and `covers` (`src/hscaffold/module/spec/impact/`, `src/hscaffold/module/spec/change/`). ([evidence](../manual/f04-specifications.md)) | ✅ `covers`, drift, trace to review (read in v7.2). | 🟡 Prompt-only or partial. | ✅ Deltas. | ✅ Coverage gate. | 🟡 Prompt-only or partial. | ❌ None. | ❌ None. | 🟡 Prompt-only or partial. | ❌ None. |

<!-- /benchmark:ambiguity -->

What the roadmap still holds, after the first release, is listed below.

<!-- benchmark:coming-next -->

| Capability | Roadmap ticket |
| --- | --- |
| The engine runs a real ticket of SimpleERP end to end, timed against the bootstrap harness | T10.05 |
| SimpleERP's harness replaced by the engine, with its redundant code removed | T10.03 |

<!-- /benchmark:coming-next -->

## Tool by tool

Each tool has its own section: what it is, its strengths, its gaps and when to choose it.

<!-- benchmark:tools -->

### BMAD Method

Made by BMad Code Organization. Version read: v7.3.0.

A method of agent skills with persona agents, a ticket tree, modules and layered customisation, for planning and building software.

- [https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md), read 2026-12-23 (vendor)

**What it is.** A method of Agent Skills with persona agents, a ticket tree, modules and layered TOML customisation, for planning and building software. Version v7.3.0.

**Strengths.**

- Layered customisation today: a team writes sparse overrides in its custom folder, a person keeps a gitignored file, and a workspace layer sits above the project.
- Skill evaluation built in: bmad-eval has six modes, from a baseline against the bare model to a matrix, with blind A/B tests and a judge from another model family.
- A retrospective, bmad-retrospective, mines session logs and proposes rule and check changes for the person to approve.
- Discovery by sharding, and about 170 contributors; modules are Git repositories pinned by tag.

**Gaps.**

- An override cannot delete a base item, and the merge rules work by type, so a conflict is not put to the person.
- Its rules.toml is read by the agent, not enforced by a check that runs without one.
- Modules are pinned by tag, not signed.

**When to choose it.** A team wants a full SDLC method with discovery, persona agents and layered customisation, on a platform that runs Agent Skills.

Read in: [https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), read 2026-12-23 (vendor); [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md), read 2026-12-23 (vendor); [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md), read 2026-12-23 (vendor); [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md), read 2026-12-23 (vendor).

### Spec Kit

Made by GitHub. Version read: v1.5.1 (2026-12-15).

A Python CLI, specify, with integrations for many AI tools, and extensions, presets, overlays and a workflow engine for spec-driven development.

- [https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md](https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md](https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json](https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json), read 2026-12-23 (vendor)

**What it is.** A Python CLI, specify, with integrations for 43 tools and one community integration, plus extensions, presets, overlays and a workflow engine for spec-driven development. Version v1.5.1.

**Strengths.**

- The widest reach of the field: 44 integrations in its catalogue.
- The largest community read: 219 community extensions, 45 presets and 5 workflows, which its catalogue says are not security endorsements.
- Overlays change a workflow step by name, with no copy, and each step can name its integration, its model and its reasoning effort.
- A lean preset trims the method for a lighter run.

**Gaps.**

- No evaluation of its method was found, and no lessons from past runs.
- On a conflict, its documentation tells the person to merge their changes back manually.
- Its steps name exact model IDs, which age with each model release.

**When to choose it.** A team wants the most AI tools supported, and the largest set of community extensions and presets.

Read in: [https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), read 2026-12-23 (vendor); [https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md](https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md), read 2026-12-23 (vendor); [https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md), read 2026-12-23 (vendor); [https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md](https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md), read 2026-12-23 (vendor); [https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json](https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json), read 2026-12-23 (vendor).

### OpenSpec

Made by Fission AI. Version read: 2.4.2 (2026-12-21).

A Node CLI and skills in which living specifications change through deltas, with schemas, profiles and presets.

- [https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md), read 2026-12-23 (vendor)
- [https://www.thoughtworks.com/radar/tools/openspec](https://www.thoughtworks.com/radar/tools/openspec), read 2026-12-23

**What it is.** A Node CLI and skills in which living specifications change through deltas, with schemas, profiles and presets. Version 2.4.2.

**Strengths.**

- Light and quick to learn, with update --dry-run --json to show changes before they land.
- In 2.4.2 the Explore skill was cut from about 3,300 words to 1,400, which is a removal of guidance the agents no longer need.
- Presets from a Git repository pinned by SHA bring a schema, context, rules and actions, and schema which says which file wins.
- A large community, and an entry in the Thoughtworks Technology Radar in trial.

**Gaps.**

- The skill prompts cannot be customised; the project says 'No good answer yet'.
- A schema fork stops receiving improvements.
- No model setting, and no cost report, lessons or evaluation were found.
- Telemetry is on by default, with an opt-out.

**When to choose it.** A team wants living specifications that change through deltas, with a quick start and little process.

Read in: [https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), read 2026-12-23 (vendor); [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md), read 2026-12-23 (vendor); [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md), read 2026-12-23 (vendor); [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md), read 2026-12-23 (vendor); [https://www.thoughtworks.com/radar/tools/openspec](https://www.thoughtworks.com/radar/tools/openspec), read 2026-12-23.

### GSD Core

Made by Open GSD (the project formerly named GSD). Version read: v1.25.0 (2026-12-12).

Commands, agents, skills and a gsd-tools CLI for a discuss, plan, execute, verify and ship loop across many runtimes.

- [https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md](https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md), read 2026-12-23 (vendor)

**What it is.** Commands, agents, skills and a gsd-tools CLI for a discuss, plan, execute, verify and ship loop across many runtimes. Version v1.25.0.

**Strengths.**

- Runs a plan on another vendor's command line and on local models today: reviewer lanes on Claude, Codex, OpenCode, Cursor, Kimi, Antigravity, Ollama, LM Studio and llama.cpp.
- An interactive reapply shows each local edit beside the new text on upgrade, rather than leaving a merge marker.
- About 1,301 deterministic tests, and a CI budget on the size of its agent files: growth needs an acknowledgement.
- Global learnings per phase, off by default, injected into the planner.

**Gaps.**

- No LLM evaluation was found.
- Capabilities can only add, and first-party always wins, so a team cannot drop a shipped control.
- Its learnings are written by a person per phase, not taken from every session.

**When to choose it.** A team wants several vendors' agents in one run today, with a deterministic test suite behind the tool.

Read in: [https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), read 2026-12-23 (vendor); [https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md](https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md), read 2026-12-23 (vendor); [https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), read 2026-12-23 (vendor); [https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md), read 2026-12-23 (vendor).

### Kiro

Made by Amazon Web Services. Version read: IDE 1.7.76 (2026-12-22), CLI 3.13.0 (2026-12-18).

A spec-driven IDE, CLI and web service with steering, hooks, powers, custom agents, workflows and memories.

- [https://kiro.dev/changelog/](https://kiro.dev/changelog/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/steering/](https://kiro.dev/docs/steering/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/enterprise/governance/](https://kiro.dev/docs/enterprise/governance/), read 2026-12-23 (vendor)

**What it is.** A spec-driven IDE, CLI and web service with steering, hooks, powers, custom agents, workflows and memories. IDE 1.7.76, CLI 3.13.0.

**Strengths.**

- An organisation pushes steering by MDM and managed-settings.json, with the order deny, then ask, then allow, a sandbox policy and model and MCP allow lists.
- Memories are kept apart from rules, which keeps the two separate; they are off by default.
- Custom agents with their own model and tools, workflow recipes overridden by name, and powers.

**Gaps.**

- Proprietary and credit-priced.
- No evaluation was found in its documentation.
- Two of its documentation pages disagree on the precedence of steering.

**When to choose it.** A team wants a spec-driven IDE with managed policy pushed through MDM, and does not need a method that moves between tools.

Read in: [https://kiro.dev/changelog/](https://kiro.dev/changelog/), read 2026-12-23 (vendor); [https://kiro.dev/docs/steering/](https://kiro.dev/docs/steering/), read 2026-12-23 (vendor); [https://kiro.dev/docs/enterprise/governance/](https://kiro.dev/docs/enterprise/governance/), read 2026-12-23 (vendor).

### Superpowers

Made by obra. Version read: v7.1.0 (2026-12-12).

Fifteen composable skills for coding agents, from brainstorming and planning to test-driven development, subagent execution and review.

- [https://github.com/obra/superpowers](https://github.com/obra/superpowers), read 2026-12-23 (vendor)
- [https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md), read 2026-12-23 (vendor)
- [https://github.com/prime-radiant-inc/superpowers-evals](https://github.com/prime-radiant-inc/superpowers-evals), read 2026-12-23 (vendor)

**What it is.** Fifteen composable skills for coding agents, from brainstorming and planning to test-driven development, subagent execution, review and finishing. Version v7.1.0.

**Strengths.**

- The best published record of removing scaffolding: versions 5.1.0, 6.1.0 and 6.4.2 removed guidance that modern agents already follow.
- Skill changes are evaluated: the contributing rule says 'Skill Changes Require Evaluation', and the project publishes the results.
- A short path for small fixes, and reach to about fifteen harnesses.
- Version 7.1 measured a regression, committed to main without permission in 21 of 21 runs, and fixed it.

**Gaps.**

- There is no configuration: a user adds skills beside the shipped ones, and editing a shipped skill is a fork.
- Model choice is prose, such as 'the least powerful model that can handle each role'.
- Its gates are its skills' own text, so no deterministic gate runs before a change is merged.

**When to choose it.** A solo developer or a small team wants a set of practices for coding agents, with a short path for small fixes.

Read in: [https://github.com/obra/superpowers](https://github.com/obra/superpowers), read 2026-12-23 (vendor); [https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md), read 2026-12-23 (vendor); [https://github.com/prime-radiant-inc/superpowers-evals](https://github.com/prime-radiant-inc/superpowers-evals), read 2026-12-23 (vendor).

### Ruflo

Made by The Ruflo project (repository ruvnet/ruflo, formerly claude-flow). Version read: v3.88.1 (2026-12-22).

An agent meta-harness of swarms, memory, MCP, plugins, a model router and a cost tracker.

- [https://github.com/ruvnet/ruflo/releases](https://github.com/ruvnet/ruflo/releases), read 2026-12-23
- [https://github.com/ruvnet/ruflo/blob/main/README.md](https://github.com/ruvnet/ruflo/blob/main/README.md), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md](https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md), read 2026-12-23 (vendor)

**What it is.** An agent meta-harness of swarms, memory, MCP, plugins, a three-tier model router, provider failover and a cost tracker. Version v3.88.1.

**Strengths.**

- Provider failover and adaptive routing today, with Thompson sampling in its router.
- Plugins with an install manifest that carries hashes and removes only unchanged files; in v3.84 it removes its own MCP and settings entries too.
- SLSA provenance on its releases, and Ed25519 signatures.
- An opt-in scan of MCP output for prompt injection, from v3.83.

**Gaps.**

- Its user guide suggests --dangerously-skip-permissions 'for faster setup'.
- Its policy failed open until v3.82.1.
- Its MetaHarness readiness score and ReasoningBank are vendor claims.

**When to choose it.** A team wants swarms, memory and failover across providers in one meta-harness, more than a fixed method.

Read in: [https://github.com/ruvnet/ruflo/releases](https://github.com/ruvnet/ruflo/releases), read 2026-12-23; [https://github.com/ruvnet/ruflo/blob/main/README.md](https://github.com/ruvnet/ruflo/blob/main/README.md), read 2026-12-23 (vendor); [https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md](https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md), read 2026-12-23 (vendor).

### Task Master

Made by The claude-task-master project (repository eyaltoledano/claude-task-master). Version read: 0.43.1 (2026-03-31).

An MCP server and CLI that parses a PRD into a dependency-aware task list.

- [https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), read 2026-12-23 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx](https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx), read 2026-12-23 (vendor)

**What it is.** An MCP server and CLI that parses a PRD into a dependency-aware task list, with a provider and a model for each role. Version 0.43.1.

**Strengths.**

- A provider and model per role today: main, research and fallback.
- Prompts are bundled, so a PRD becomes a task list with little setup.

**Gaps.**

- No learning from past work and no self-improvement were found.
- Its licence is MIT with the Commons Clause, which limits commercial resale.
- No release since 2026-03-31.

**When to choose it.** A team wants a PRD turned into tasks quickly, with a different model for each role.

Read in: [https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), read 2026-12-23 (vendor); [https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx](https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx), read 2026-12-23 (vendor).

### Claude Code

Made by Anthropic. Version read: 2.1.357 (2026-12-23).

An agentic coding tool that runs in the terminal, with skills, subagents, hooks, plugins, workflows and managed settings.

- [https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/settings.md](https://code.claude.com/docs/en/settings.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/hooks.md](https://code.claude.com/docs/en/hooks.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/plugins/plugin-evals](https://code.claude.com/docs/en/plugins/plugin-evals), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/plugins/org.md](https://code.claude.com/docs/en/plugins/org.md), read 2026-12-23 (vendor)

**What it is.** Anthropic's agentic coding tool for the terminal, with settings, CLAUDE.md, rules, skills, subagents, hooks, workflows, MCP and plugins at managed, project and user scope. Version 2.1.357.

**Strengths.**

- Locks on managed settings, among them requiredMinimumVersion, lockedEffortLevel and strictKnownMarketplaces.
- Evaluations built in: claude plugin eval runs against a baseline without the plugin and can gate CI, and /eval-builder (beta) tests a review change on past pull requests.
- 35 hook events and OpenTelemetry cost per plugin and skill.
- The vendor reports that its own team removed over 80 per cent of its system prompt with no measurable loss.

**Gaps.**

- It runs Claude models only.
- AGENTS.md is read only when there is no CLAUDE.md.
- A method across several AI tools is left to the team to build on top.

**When to choose it.** A team on Claude models wants the platform's full depth, with managed settings and built evaluations.

Read in: [https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), read 2026-12-23 (vendor); [https://code.claude.com/docs/en/settings.md](https://code.claude.com/docs/en/settings.md), read 2026-12-23 (vendor); [https://code.claude.com/docs/en/hooks.md](https://code.claude.com/docs/en/hooks.md), read 2026-12-23 (vendor); [https://code.claude.com/docs/en/plugins/plugin-evals](https://code.claude.com/docs/en/plugins/plugin-evals), read 2026-12-23 (vendor); [https://code.claude.com/docs/en/plugins/org.md](https://code.claude.com/docs/en/plugins/org.md), read 2026-12-23 (vendor).

### Codex CLI

Made by OpenAI. Version read: CLI 0.180.0 (2026-12-23).

A coding agent from OpenAI with AGENTS.md, skills, custom agents, hooks, plugins, enterprise requirements and memories.

- [https://learn.chatgpt.com/docs/changelog](https://learn.chatgpt.com/docs/changelog), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/agent-configuration/agents-md.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/enterprise/managed-configuration.md](https://learn.chatgpt.com/docs/enterprise/managed-configuration.md), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/hooks.md](https://learn.chatgpt.com/docs/hooks.md), read 2026-12-23 (vendor)

**What it is.** OpenAI's coding agent, with AGENTS.md, skills, custom agents, hooks, plugins, enterprise requirements, memories and several model providers. CLI 0.180.0.

**Strengths.**

- Local models and custom providers today, among them Ollama, LM Studio, Bedrock, GCP and custom endpoints.
- Enterprise requirements that users cannot override, and managed hooks.
- Agent Plugins and workspace marketplaces pinned to a commit.

**Gaps.**

- Hooks fail open: a hook error does not block the run.
- No eval command; the vendor publishes a recipe on codex exec --json instead.
- No workflow files, so a deterministic workflow has to be written on top of it.

**When to choose it.** A team on OpenAI models, or one that runs local models, wants enterprise requirements on the platform itself.

Read in: [https://learn.chatgpt.com/docs/changelog](https://learn.chatgpt.com/docs/changelog), read 2026-12-23 (vendor); [https://learn.chatgpt.com/docs/agent-configuration/agents-md.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md), read 2026-12-23 (vendor); [https://learn.chatgpt.com/docs/enterprise/managed-configuration.md](https://learn.chatgpt.com/docs/enterprise/managed-configuration.md), read 2026-12-23 (vendor); [https://learn.chatgpt.com/docs/hooks.md](https://learn.chatgpt.com/docs/hooks.md), read 2026-12-23 (vendor).

### GitHub Copilot

Made by GitHub. Version read: Changelog to 2026-12-21.

The AI coding agent of GitHub, with custom agents, skills, plugins, enterprise policies, third-party agents and memory.

- [https://blog.github.com/changelog/?label=copilot](https://blog.github.com/changelog/?label=copilot), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents](https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/copilot-memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory), read 2026-12-23 (vendor)

**What it is.** GitHub's AI coding agent, with instructions, custom agents, skills, plugins, marketplaces, organisation policies and third-party agents from Claude and Codex. Changelog read to 2026-12-21.

**Strengths.**

- Several vendors' agents in one product: Claude and Codex run as third-party agents, in preview.
- The largest reach of any platform read.
- Enterprise policies, marketplaces with the same strictKnownMarketplaces keys as Claude Code, and Evals in preview since 2026-11-17.

**Gaps.**

- Its memory, with citations, expires after 90 days.
- The Local harness of VS Code retires in February 2027, and switching does not convert every customisation.
- A method and its gates are not part of the product; a team adds them on top.

**When to choose it.** An organisation on GitHub wants several vendors' agents and enterprise policies in one product.

Read in: [https://blog.github.com/changelog/?label=copilot](https://blog.github.com/changelog/?label=copilot), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents](https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/about-plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/copilot-memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory), read 2026-12-23 (vendor).

### Tessl

Made by Tessl. Version read: CLI 0.131.0 (2026-12-22, npm).

A registry of plugins of skills, rules, hooks and MCP servers, with evals, learning loops and install policies.

- [https://registry.npmjs.org/@tessl/cli](https://registry.npmjs.org/@tessl/cli), read 2026-12-23 (vendor)
- [https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md](https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/automations/learn-from-past-work.md](https://docs.tessl.io/automations/learn-from-past-work.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md](https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md), read 2026-12-23 (vendor)

**What it is.** A registry of plugins of skills, rules, commands, hooks and MCP servers, with evaluations, learning loops and install policies. CLI 0.131.0.

**Strengths.**

- Evaluations of a skill with and without it, variants across model, agent and effort, and a cost per solve.
- Four learn-from-past-work loops mine review threads and transcripts and propose an AGENTS.md line, a rule, a skill or a verifier.
- A Snyk review of skills before install, a minimum score, and install policies at organisation, workspace and project levels.

**Gaps.**

- It manages context, not tickets, so it does not run the work.
- The learning loops propose changes; a person accepts them.
- Its CLI is commercial, and its CLI repository is stale.

**When to choose it.** A team wants to evaluate and distribute skills with a security review and install policies, and runs the work with another tool.

Read in: [https://registry.npmjs.org/@tessl/cli](https://registry.npmjs.org/@tessl/cli), read 2026-12-23 (vendor); [https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md](https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md), read 2026-12-23 (vendor); [https://docs.tessl.io/automations/learn-from-past-work.md](https://docs.tessl.io/automations/learn-from-past-work.md), read 2026-12-23 (vendor); [https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md](https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md), read 2026-12-23 (vendor).

### Everything Claude Code (ECC)

Made by affaan-m. Version read: v2.2.3 (2026-10-01); pushed 2026-12-23.

An agent harness performance optimisation system of agents, skills, hooks, rules and a learning observer.

- [https://github.com/affaan-m/ECC](https://github.com/affaan-m/ECC), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md](https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md), read 2026-12-23 (vendor)

**What it is.** The agent harness performance optimisation system: 72 agents, 329 skills, hooks, rules, a learning observer that writes instincts, and the AgentShield scanner. Version v2.2.3.

**Strengths.**

- The strongest automatic learning loop read: hooks on every tool call feed an observer on Haiku, which writes instincts.
- Instincts carry a confidence from 0.3 to 0.9, and one seen in two or more projects is promoted to global.
- Install profiles, minimal, core and full, with user, project or local scope; user-owned skill folders survive an upgrade with a warning.

**Gaps.**

- An instinct is an agent's guess with a confidence, not a rule proved by a test.
- No gates and no specifications.

**When to choose it.** A developer on Claude Code, Codex, Qoder or Devin wants a harness that learns from every session by itself.

Read in: [https://github.com/affaan-m/ECC](https://github.com/affaan-m/ECC), read 2026-12-23 (vendor); [https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md](https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md), read 2026-12-23 (vendor).

### SuperClaude

Made by The SuperClaude project (repository SuperClaude-Org/SuperClaude_Framework). Version read: v4.3.1 (2026-11-27).

Slash commands, agents and modes for Claude Code.

- [https://github.com/SuperClaude-Org/SuperClaude_Framework](https://github.com/SuperClaude-Org/SuperClaude_Framework), read 2026-12-23 (vendor)

**What it is.** Slash commands, agents and modes for Claude Code. Version v4.3.1.

**Strengths.**

- Ready-made commands, agents and modes to install on Claude Code.
- A reflexion memory, reported by the project.

**Gaps.**

- The install skips existing files, so edits survive and fixes are missed.
- Its agents have no tools or model field.

**When to choose it.** A Claude Code user wants ready-made commands, agents and modes, and accepts that an install does not update edited files.

Read in: [https://github.com/SuperClaude-Org/SuperClaude_Framework](https://github.com/SuperClaude-Org/SuperClaude_Framework), read 2026-12-23 (vendor).

### PRPs (Wirasm/prp)

Made by Wirasm (repository Wirasm/prp). Version read: No release; last push 2026-10-02.

A Claude Code plugin with PRD, context and validation commands, and a review and fix loop.

- [https://github.com/Wirasm/prp](https://github.com/Wirasm/prp), read 2026-12-23 (vendor)

**What it is.** A Claude Code plugin with PRD, context and validation commands, and a review and fix loop. No release; the last push was on 2026-10-02.

**Strengths.**

- A slimming command, prp-meta-skill, for fat skills, and a bound on the fix loop with --max-cycles.
- A namespaced plugin with a model per agent.

**Gaps.**

- No version is stated in plugin.json.
- No release since 2026-10-02.

**When to choose it.** A Claude Code user wants PRD-driven commands with a review loop, added as a plugin.

Read in: [https://github.com/Wirasm/prp](https://github.com/Wirasm/prp), read 2026-12-23 (vendor).

### Spec Kitty

Made by The Spec Kitty project (repository open-kitty/spec-kitty). Version read: 3.2.7 (2026-09-09); 4.0.0rc9 (2026-12-16).

A Python CLI after Spec Kit, with work-package lanes, worktrees, and review, accept and consolidate commands.

- [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor)

**What it is.** A Python CLI after Spec Kit, with work-package lanes, worktrees, and review, accept and consolidate commands. Version 3.2.7; release candidate 4.0.0rc9.

**Strengths.**

- Mission definitions pinned by SHA-256.
- Retrospectives per mission, read by people.
- The 3.x line had an organisation doctrine layer and overrides.

**Gaps.**

- The main branch for 4.0 has no override tier.
- In transition: its layers change with the 4.0 release.

**When to choose it.** A team on Spec Kitty 3.x with work-package lanes and worktrees, or one that will follow its 4.0 release.

Read in: [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor); [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor).

### Agent OS

Made by Builder Methods (repository buildermethods/agent-os). Version read: v3.0.0 (2026-01-20).

Coding standards discovered and injected into agents; version 3 retired its own task breakdown and orchestration.

- [https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/config.yml](https://github.com/buildermethods/agent-os/blob/main/config.yml), read 2026-12-23 (vendor)

**What it is.** Coding standards discovered and injected into agents, with profiles that inherit from one another. Version 3.0.0.

**Strengths.**

- Profiles with inherits_from, and sync-to-profile.sh pushes project standards up to a shared profile.
- The clearest published removal: version 3 retired its spec writing, task breakdown and orchestration, because frontier models handle this well on their own now.

**Gaps.**

- It does not run the work: its orchestration was retired in version 3.
- No learning from past work was found.

**When to choose it.** A team wants its coding standards injected into agents and shared across projects, and runs its own orchestration.

Read in: [https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), read 2026-12-23 (vendor); [https://github.com/buildermethods/agent-os/blob/main/config.yml](https://github.com/buildermethods/agent-os/blob/main/config.yml), read 2026-12-23 (vendor).

### Conductor

Made by Google (repository gemini-cli-extensions/conductor). Version read: v0.4.1 (2026-03-11).

A context, spec and plan protocol for Antigravity and Claude Code, with a git-aware revert by track, phase and task.

- [https://github.com/gemini-cli-extensions/conductor](https://github.com/gemini-cli-extensions/conductor), read 2026-12-23 (vendor)

**What it is.** A context, spec and plan protocol for Antigravity and Claude Code, with a git-aware revert by track, phase and task. Version v0.4.1.

**Strengths.**

- A git-aware revert by track, phase and task.
- Works in Antigravity and in Claude Code.

**Gaps.**

- A custom skill needs a clone and a symlink.
- No self-improvement was found.

**When to choose it.** A team on Antigravity or Claude Code wants a context, spec and plan protocol with a revert by phase.

Read in: [https://github.com/gemini-cli-extensions/conductor](https://github.com/gemini-cli-extensions/conductor), read 2026-12-23 (vendor).

### AI Dev Tasks

Made by The AI Dev Tasks project (repository snarktank/ai-dev-tasks). Version read: No release; last push 2025-11-05.

Two Markdown prompts, one for a PRD and one for a task list.

- [https://github.com/snarktank/ai-dev-tasks](https://github.com/snarktank/ai-dev-tasks), read 2026-12-23 (vendor)

**What it is.** Two Markdown prompts, one for a PRD and one for a task list. No release; the last push was on 2025-11-05.

**Strengths.**

- Two prompts to read and edit, with nothing to install.

**Gaps.**

- Nothing on adaptation, evaluation or learning, and no release since 2025-11-05.

**When to choose it.** A team wants two prompts to start from, and will write the rest itself.

Read in: [https://github.com/snarktank/ai-dev-tasks](https://github.com/snarktank/ai-dev-tasks), read 2026-12-23 (vendor).

### Grok Build (formerly Cursor)

Made by Grok Build (documented at docs.grok.com). Version read: CLI 2.0.13, Desktop 3.35 (2026-12-23).

A commercial coding agent with rules, team rules, skills, subagents, hooks that can fail closed, workflows and Bugbot review.

- [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor)

**What it is.** A commercial coding agent with rules, team rules, skills, subagents, hooks, JavaScript workflows and Bugbot review, formerly Cursor. CLI 2.0.13, Desktop 3.35.

**Strengths.**

- Team rules that cannot be disabled, and /etc/grok/requirements.toml pins that fail closed.
- It reads CLAUDE.md, .claude/rules/ and Claude Code's hooks, so a team's files work there as they are.

**Gaps.**

- Commercial, and no learning or evaluation was found.

**When to choose it.** A team wants team rules and fail-closed pins in a commercial environment, and already keeps Claude Code's files.

Read in: [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor); [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor); [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor); [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor).

### Gemini CLI

Made by Google (repository google-gemini/gemini-cli). Version read: CLI v0.74.0 (2026-12-15).

Google's command-line coding agent, with skills, subagents, JSON hooks, plugins, rules, workflows and MDM admin settings.

- [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-23 (vendor)

**What it is.** Google's command-line coding agent, with skills, subagents, JSON hooks, plugins, rules, workflows and MDM admin settings. CLI v0.74.0.

**Strengths.**

- MDM admin settings for an organisation.
- The /learn command appends to rule files.

**Gaps.**

- Gemini models only.

**When to choose it.** A team on Google's models wants an admin-managed command-line agent that appends learnings to its rules.

Read in: [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-23 (vendor).

### Antigravity CLI

Made by Google (documented at antigravity.google). Version read: agy 1.6.3 (2026-12-23).

Google's command-line agent (agy), with skills, subagents, hooks, plugins, rules, workflows and headless output.

- [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor)
- [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor)

**What it is.** Google's command-line agent, agy, with skills, subagents, hooks, plugins, rules, workflows and headless output. Version agy 1.6.3.

**Strengths.**

- Headless output for scripts and continuous integration.
- Agent Plugins 1.1 are read.

**Gaps.**

- Gemini models only, as its entry states.

**When to choose it.** A team on Google's models wants a command-line agent with headless output.

Read in: [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor); [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor); [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor).

### Devin

Made by Devin (documented at devin.ai). Version read: Release notes read 2026-12-23; no version stated.

A cloud engineer customised by plugins of skills, rules, MCP and hooks at personal, organisation and enterprise layers.

- [https://docs.devin.ai/release-notes/overview](https://docs.devin.ai/release-notes/overview), read 2026-12-23 (vendor)
- [https://docs.devin.ai/product-guides/knowledge](https://docs.devin.ai/product-guides/knowledge), read 2026-12-23 (vendor)

**What it is.** A cloud engineer that works until a pull request is ready, customised by plugins of skills, rules, MCP and hooks at personal, organisation and enterprise levels.

**Strengths.**

- Plugin layers delivered at personal, organisation and enterprise level.
- Suggests knowledge from feedback.

**Gaps.**

- Hosted: the work runs in its cloud.
- Its precedence between layers is not stated in its documentation.
- Knowledge is deprecated in favour of Skills.

**When to choose it.** A team wants a hosted engineer on its tasks, with plugins at each level.

Read in: [https://docs.devin.ai/release-notes/overview](https://docs.devin.ai/release-notes/overview), read 2026-12-23 (vendor); [https://docs.devin.ai/product-guides/knowledge](https://docs.devin.ai/product-guides/knowledge), read 2026-12-23 (vendor).

### Factory

Made by Factory (documented at factory.com). Version read: CLI v1.40; documentation read 2026-12-23.

Droids in the terminal, the web, Slack and CI, with custom droids and organisation hard limits.

- [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor)

**What it is.** Droids in the terminal, the web, Slack and CI, with custom droids, Missions for long work and organisation hard limits. CLI v1.40.

**Strengths.**

- Custom droids per project and per person, where the project wins; bring your own key.
- Imports .claude/agents/.

**Gaps.**

- Hosted and commercial, and no learning was found.

**When to choose it.** A team wants droids across terminal, web, Slack and CI, with organisation limits.

Read in: [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-23 (vendor); [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor); [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor).

### Jules

Made by Google (documented at jules.google). Version read: Discontinued: read-only since 2026-11-11; shut down on 2026-12-31.

A cloud coding agent that plans an issue in a cloud VM and opens a pull request; kept here only to record its end.

- [https://jules.google/docs/changelog/](https://jules.google/docs/changelog/), read 2026-12-23 (vendor)

**What it is.** A cloud coding agent that plans an issue in a cloud machine, shows the diff for approval and opens a pull request. It is discontinued: read-only since 2026-11-11, and it shuts down on 2026-12-31.

**Strengths.**

- A plan and a diff are shown for approval before a pull request opens.

**Gaps.**

- Discontinued: it shuts down on 2026-12-31.

**When to choose it.** Not for new work. It is kept here to record that a target can vanish within a month.

Read in: [https://jules.google/docs/changelog/](https://jules.google/docs/changelog/), read 2026-12-23 (vendor).

### spec-workflow-mcp

Made by Pimzino (repository Pimzino/spec-workflow-mcp). Version read: npm 2.2.5 (2026-03-02).

An MCP server with an approval dashboard, templates and steering folders.

- [https://github.com/Pimzino/spec-workflow-mcp](https://github.com/Pimzino/spec-workflow-mcp), read 2026-12-23 (vendor)
- [https://registry.npmjs.org/@pimzino/spec-workflow-mcp](https://registry.npmjs.org/@pimzino/spec-workflow-mcp), read 2026-12-23

**What it is.** An MCP server with an approval dashboard, templates and steering folders. npm 2.2.5.

**Strengths.**

- An approval dashboard for specifications over MCP.
- Templates and steering folders.

**Gaps.**

- No code change since 2026-05, and no release since 2026-03-02.
- No adaptation, learning or evaluation was found.

**When to choose it.** A team wants an approval dashboard over MCP and accepts a project that no longer changes.

Read in: [https://github.com/Pimzino/spec-workflow-mcp](https://github.com/Pimzino/spec-workflow-mcp), read 2026-12-23 (vendor); [https://registry.npmjs.org/@pimzino/spec-workflow-mcp](https://registry.npmjs.org/@pimzino/spec-workflow-mcp), read 2026-12-23.

### mattpocock/skills

Made by mattpocock (repository mattpocock/skills). Version read: v1.3.2 (2026-10).

Small composable workflow skills, such as grill-me, to-spec, to-tickets, implement-spec, tdd and retro.

- [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills), read 2026-12-23 (vendor)

**What it is.** Small composable workflow skills, such as grill-me, to-spec, to-tickets, implement-spec, tdd and retro. Version v1.3.2.

**Strengths.**

- Lighter and pinned: editable copies or self-updating plugins, pinned in skills-lock.json.
- A retro skill suggests changes to the agent's environment.
- Low process weight.

**Gaps.**

- A set of skills, not a method with gates or specifications.

**When to choose it.** A developer wants a few composable skills with low process weight, and a retro step.

Read in: [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills), read 2026-12-23 (vendor).

### OpenCode

Made by anomalyco (repository anomalyco/opencode). Version read: v2.6.7 (2026-12-22).

An open multi-provider coding agent with layered configuration, agents, permissions and plugins.

- [https://github.com/anomalyco/opencode](https://github.com/anomalyco/opencode), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/config/](https://opencode.ai/docs/config/), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/agents/](https://opencode.ai/docs/agents/), read 2026-12-23 (vendor)

**What it is.** An open multi-provider coding agent with layered configuration, agents, permissions and plugins. Version v2.6.7.

**Strengths.**

- Global, project, system and managed settings, where the managed layer has the highest precedence.
- A model per agent across providers, including local ones.

**Gaps.**

- No learning built in.

**When to choose it.** A team wants an open multi-provider agent with managed settings and local models.

Read in: [https://github.com/anomalyco/opencode](https://github.com/anomalyco/opencode), read 2026-12-23 (vendor); [https://opencode.ai/docs/config/](https://opencode.ai/docs/config/), read 2026-12-23 (vendor); [https://opencode.ai/docs/agents/](https://opencode.ai/docs/agents/), read 2026-12-23 (vendor).

### Pi

Made by earendil-works (repository earendil-works/pi). Version read: v1.11.0 (2026-12-21).

A minimal, extensible agent harness with extensions, skills, prompt templates and packages.

- [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-23 (vendor)
- [https://www.thoughtworks.com/radar/tools/pi](https://www.thoughtworks.com/radar/tools/pi), read 2026-12-23

**What it is.** A minimal, extensible agent harness that you can make your own, with extensions, skills, prompt templates and packages across providers. Version v1.11.0.

**Strengths.**

- Minimal and extensible, and multi-provider.
- It can write its own extensions, as the Radar notes.

**Gaps.**

- No permissions at all: a harness built on it has to bring them.
- No learning built in.

**When to choose it.** A team wants a minimal base to build its own harness on, and will add the permissions itself.

Read in: [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-23 (vendor); [https://www.thoughtworks.com/radar/tools/pi](https://www.thoughtworks.com/radar/tools/pi), read 2026-12-23.

### oh-my-openagent

Made by code-yeongyu (repository code-yeongyu/oh-my-openagent). Version read: v5.1.184 (2026-12-23).

A standalone agent built on a fork of Pi, with per-agent model chains and layered configuration; not open source.

- [https://github.com/code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md), read 2026-12-23 (vendor)

**What it is.** A standalone agent built on a fork of Pi, with per-agent model chains, profiles and layered configuration. Version v5.1.184.

**Strengths.**

- The closest file wins in its configuration, and each agent has a model chain.
- Memory kept in a Git repository of Markdown.

**Gaps.**

- Not open source: it is under the Sustainable Use License 1.0.

**When to choose it.** A team accepts its licence and wants per-agent model chains on a standalone agent.

Read in: [https://github.com/code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent), read 2026-12-23 (vendor); [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md), read 2026-12-23 (vendor); [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md), read 2026-12-23 (vendor).

### oh-my-claudecode

Made by Yeachan-Heo (repository Yeachan-Heo/oh-my-claudecode). Version read: v5.29.0 (2026-12-21).

A team pipeline over tmux workers for several command-line agents, with per-role model routing.

- [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor)

**What it is.** A team pipeline over tmux workers for several command-line agents, with per-role model routing. Version v5.29.0.

**Strengths.**

- Several command-line agents run in one team pipeline.
- A model routed per role.

**Gaps.**

- Its licence is not confirmed in the sources read.
- No learning or evaluation was found.

**When to choose it.** A team runs several command-line agents as parallel workers and routes a model to each role.

Read in: [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor).

### Backpass

Made by kunchenguid (repository kunchenguid/backpass). Version read: v0.1.47 (2026-12).

A tool named by the Thoughtworks Radar for proposing changes to agent instructions from past sessions.

- [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-23 (vendor)

**What it is.** A tool named by the Thoughtworks Radar for proposing changes to agent instructions from past sessions. Its own page was read only through a search summary, so its details are not stated here.

**Strengths.**

- Named by the Radar as a learning loop over past sessions.

**Gaps.**

- Its details are not stated here, because its page was read only through a search summary.

**When to choose it.** A team wants a learning loop over its past sessions, and will check each proposal itself.

Read in: [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-23 (vendor).

<!-- /benchmark:tools -->

## Where others are a better fit

### When another tool fits better

The weak points below are the honest limits of the first release, each beside the tools that lead on it.

<!-- benchmark:better-fit -->

- **A fast lane for a small change.** Choose [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Superpowers](https://github.com/obra/superpowers), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Task Master](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md) or [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) for a small change or a first week, with fewer steps than the heavy default. Rows: Learning curve and process weight.
- **A large community and an ecosystem of extensions.** Choose [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md) or [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) where a team wants many extensions, presets and contributors already in place.
- **Reach across many AI tools.** Choose [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md) or [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2) for a team that must run one method on many AI tools, with integrations already written.
- **A harness that learns from its sessions by itself.** Choose [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [Tessl](https://registry.npmjs.org/@tessl/cli), [Backpass](https://github.com/kunchenguid/backpass) or [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) where lessons come from sessions without a person writing each one.
- **Measuring whether a skill or prompt change helped.** Choose [Tessl](https://registry.npmjs.org/@tessl/cli), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) or [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) with built evaluations, baselines and a cost per solve, where Harness-Scaffold's replay of three reference tickets is built, but its runs with the real tools are not made yet.
- **One company policy pushed to every developer.** Choose [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://blog.github.com/changelog/?label=copilot), [Kiro](https://kiro.dev/changelog/), [Grok Build (formerly Cursor)](https://grok.com/product/build/changelog), [OpenCode](https://github.com/anomalyco/opencode) or [Tessl](https://registry.npmjs.org/@tessl/cli) with managed settings, locks and device-management pushes that are delivered today.
- **Removing guidance that models no longer need.** Choose [Superpowers](https://github.com/obra/superpowers), [Agent OS](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) or [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) where the record of pruning, with its results, is already kept and published.
- **Scanning skills and tool output for prompt injection.** Choose [Tessl](https://registry.npmjs.org/@tessl/cli) or [Ruflo](https://github.com/ruvnet/ruflo/releases) with a security review before an install, and a scan of MCP output.
- **Discovery, interviews and large specification corpora.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Ruflo](https://github.com/ruvnet/ruflo/releases) or [Superpowers](https://github.com/obra/superpowers) where interviews, brownfield code or a very large set of pages come first. Rows: Elicitation, Defining the needs, Semantic ambiguity, Entities and data model, Brownfield and reverse engineering, Modelling complex business logic, Scale of the specification corpus.
- **Planning graphs, review, black-box tests and screens.** Choose [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Task Master](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), [Superpowers](https://github.com/obra/superpowers), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Ruflo](https://github.com/ruvnet/ruflo/releases) or [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md) where a planning graph, a review agent, black-box testers or screenshot checks already exist. Rows: Planning graph, Review, Black-box QA, UI mock-ups and screenshots.

<!-- /benchmark:better-fit -->

Three weak points lead to no other tool, because no other tool can answer them. Adapters chase vendors who release every
week, so each vendor change is an adapter's work for one maintainer. The head-to-head against BMAD Method and OpenSpec is
not yet run, so its claims are claims until it is. And the engine does not yet run its own tickets, so its evidence comes
from the bootstrap harness.

## The method

The matrix has six groups: identity, specifications, execution, control, team and product, and operations. The
head-to-head measures form a seventh group, and the ambiguity, wording and scale section has its own. Each group holds
the criteria shown in its grid.

The scored tools are Harness-Scaffold, BMAD Method, OpenSpec, Spec Kit, GSD Core, Kiro, Superpowers, Ruflo, Task Master
and Claude Code. Codex, GitHub Copilot, Tessl and Everything Claude Code are profiled but not scored, since the benchmark
read gives them no cell on these rows.

The legend, in order, is: ✅ for deterministic or native and documented, above 🔌 for an extension or integration, above
🟡 for prompt-only or partial, above ❌ for none. The symbols ❔ and ➖ are not compared: ❔ means no source read says, and
➖ marks a descriptive row that a tool has nothing to score on. A cell with two symbols is scored on the lower.

Harness-Scaffold is held to a stricter rule. Its engine steps, its checks decided by an exit code and its hooks score ✅.
A result that rests on an agent's judgement scores 🟡, however complete it looks. A cell keeps the benchmark's score when
what it rests on is built, or when a ticket of the roadmap's phases P0 to P9 delivers it; such a cell is marked
`ships in 1.0.0`. Any other cell shows only what is built.

The sources were read on the dates given beside each link. The facts of the benchmark of 2026-12-23 carry that date, and
a fact that only an earlier read gives carries the date of that read, from the first week of December.

Each chart is one SVG with its own opaque light background, and its table sits beside it. So the chart reads on a light
page, a dark page and any Markdown preview. Each cell of a grid holds its symbol, so no score rests on colour alone.

The limits are these. The contenders are read from their public sources and not run, except where the head-to-head
runs them. No controlled experiment has tested any tool against another, so every score says what a tool documents, not
how well it works.

This page was written by the project, with an AI assistant that also designs the engine. Check the sources before you
rely on a score.

To reproduce the measured rows, follow the commands of [the head-to-head](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/head-to-head/README.md).
A full run needs `HSCAFFOLD_BENCHMARK_FULL=1` and then `uv run pytest tests/e2e/benchmark/test_full.py`, with the versions
and the runs set as that page says. To bring this page up to date, run
`HSCAFFOLD_BENCHMARK_RENDER=1 uv run pytest tests/layout/documentation/benchmark/test_render.py`.

## The sources

<!-- benchmark:sources -->

- [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor)
- [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor)
- [https://blog.github.com/changelog/?label=copilot](https://blog.github.com/changelog/?label=copilot), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/hooks.md](https://code.claude.com/docs/en/hooks.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/plugins/org.md](https://code.claude.com/docs/en/plugins/org.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/plugins/plugin-evals](https://code.claude.com/docs/en/plugins/plugin-evals), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/settings.md](https://code.claude.com/docs/en/settings.md), read 2026-12-23 (vendor)
- [https://docs.devin.ai/product-guides/knowledge](https://docs.devin.ai/product-guides/knowledge), read 2026-12-23 (vendor)
- [https://docs.devin.ai/release-notes/overview](https://docs.devin.ai/release-notes/overview), read 2026-12-23 (vendor)
- [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents](https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/copilot-memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/automations/learn-from-past-work.md](https://docs.tessl.io/automations/learn-from-past-work.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md](https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md](https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md), read 2026-12-23 (vendor)
- [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), read 2026-12-23 (vendor)
- [https://github.com/Pimzino/spec-workflow-mcp](https://github.com/Pimzino/spec-workflow-mcp), read 2026-12-23 (vendor)
- [https://github.com/SuperClaude-Org/SuperClaude_Framework](https://github.com/SuperClaude-Org/SuperClaude_Framework), read 2026-12-23 (vendor)
- [https://github.com/Wirasm/prp](https://github.com/Wirasm/prp), read 2026-12-23 (vendor)
- [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor)
- [https://github.com/affaan-m/ECC](https://github.com/affaan-m/ECC), read 2026-12-23 (vendor)
- [https://github.com/anomalyco/opencode](https://github.com/anomalyco/opencode), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), read 2026-12-23 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/config.yml](https://github.com/buildermethods/agent-os/blob/main/config.yml), read 2026-12-23 (vendor)
- [https://github.com/code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent), read 2026-12-23 (vendor)
- [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-23 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx](https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx), read 2026-12-23 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), read 2026-12-23 (vendor)
- [https://github.com/gemini-cli-extensions/conductor](https://github.com/gemini-cli-extensions/conductor), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md](https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md](https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold](https://github.com/gpbcom/harness-scaffold), read 2026-12-30 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md), read 2026-12-23 (vendor)
- [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-23 (vendor)
- [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills), read 2026-12-23 (vendor)
- [https://github.com/obra/superpowers](https://github.com/obra/superpowers), read 2026-12-23 (vendor)
- [https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md](https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor)
- [https://github.com/prime-radiant-inc/superpowers-evals](https://github.com/prime-radiant-inc/superpowers-evals), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/README.md](https://github.com/ruvnet/ruflo/blob/main/README.md), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md](https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/releases](https://github.com/ruvnet/ruflo/releases), read 2026-12-23
- [https://github.com/snarktank/ai-dev-tasks](https://github.com/snarktank/ai-dev-tasks), read 2026-12-23 (vendor)
- [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor)
- [https://jules.google/docs/changelog/](https://jules.google/docs/changelog/), read 2026-12-23 (vendor)
- [https://kiro.dev/changelog/](https://kiro.dev/changelog/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/enterprise/governance/](https://kiro.dev/docs/enterprise/governance/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/steering/](https://kiro.dev/docs/steering/), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/agent-configuration/agents-md.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/changelog](https://learn.chatgpt.com/docs/changelog), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/enterprise/managed-configuration.md](https://learn.chatgpt.com/docs/enterprise/managed-configuration.md), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/hooks.md](https://learn.chatgpt.com/docs/hooks.md), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/agents/](https://opencode.ai/docs/agents/), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/config/](https://opencode.ai/docs/config/), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md](https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json](https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://registry.npmjs.org/@pimzino/spec-workflow-mcp](https://registry.npmjs.org/@pimzino/spec-workflow-mcp), read 2026-12-23
- [https://registry.npmjs.org/@tessl/cli](https://registry.npmjs.org/@tessl/cli), read 2026-12-23 (vendor)
- [https://www.thoughtworks.com/radar/tools/openspec](https://www.thoughtworks.com/radar/tools/openspec), read 2026-12-23
- [https://www.thoughtworks.com/radar/tools/pi](https://www.thoughtworks.com/radar/tools/pi), read 2026-12-23

<!-- /benchmark:sources -->

## Install Harness-Scaffold

Install the engine with the command of the user manual:

```bash
uv tool install harness-scaffold
```

The [user manual](../manual/index.md) explains what the engine does, and its [install page](../manual/install.md) gives
the full steps. A promotional video comes with the first published release.
