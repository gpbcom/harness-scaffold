# Harness-Scaffold and the other agent harnesses

Harness-Scaffold keeps the work of an AI coding agent checked, from the specifications to a reviewed commit. This page
puts it beside the other agent harnesses and spec-driven tools. Every score comes from a public source, and every
source carries the date it was read.

<!-- benchmark:figures -->

Sources read on 2026-12-30. Version scored: 1.0.0.

| Key figure | Value |
| --- | --- |
| Other tools scored | 32 |
| Criteria | 42 |
| Sources cited | 417 |

<!-- /benchmark:figures -->

## What Harness-Scaffold does best

The engine reaches the top score on the rows behind these five capabilities, and other tools share that score on each
of them. For each one, a near contender and its source are named, so that the comparison can be checked.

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

The design is the harness that the project the engine was extracted from is built with, and this repository's own bootstrap harness runs it today. The
figures below are those harnesses' and not the engine's: the engine is the generic form of that harness, and it does not
yet run its own tickets. The saving the engine brings is not measured.

<!-- benchmark:evidence -->

| Figure | Value | Basis |
| --- | --- | --- |
| Tokens used by the source project's harness in its phase P0 | 1.24 billion | The project's own measurement of the source project's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
| Tickets delivered in the source project's phase P0 | 25 | The project's own measurement of the source project's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
| Tokens of the coordinating agent, which the engine replaces with code | 754 million | The project's own measurement of the source project's harness, the harness Harness-Scaffold generalises, on its phase P0, read on 2026-12-03. The saving the engine brings is not measured. |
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
| Specifications | Spec Kitty |
| Execution | Harness-Scaffold, Kiro, oh-my-openagent |
| Control | Codex CLI, GitHub Copilot, Grok Build (formerly Cursor), Devin, Factory |
| Team and product | BMAD Method, Codex CLI, GitHub Copilot, Grok Build (formerly Cursor), Antigravity CLI, Devin, Factory |
| Operations | Claude Code, OpenCode, Pi |
| Measured by the head-to-head | none |
| Ambiguity, wording and scale | Harness-Scaffold, OpenSpec, GSD Core, Kiro |

<!-- /benchmark:best-for -->

### Which tool, by context

<!-- benchmark:contexts -->

| Context | Use | Why | Where Harness-Scaffold stands |
| --- | --- | --- | --- |
| A team that must change its method often, across AI tools, and keep its controls | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | Packs are data, merged three ways at an upgrade, and the controls stay in place whatever a pack changes. | Built, with the upgrades and overrides row at ✅: a manifest with hashes, overrides, a drift check and a three-way merge at upgrade; and five AI tools configured fully. |
| A company that must push one policy to every developer now | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://registry.npmjs.org/@github/copilot), [Kiro](https://kiro.dev/changelog/), [Tessl](https://docs.tessl.io/automations/overview.md) | Admin consoles, locks and device-management pushes are delivered today, and Tessl's install policies apply at three levels. | Built: each AI tool's settings are merged key by key (the settings and hooks row at ✅). A company level read from a Git repository, with locked keys, is not built yet (ships in 1.0.0, T9.48). There is no admin console and no device-management push, so a company pushes its policy through each tool. |
| A team that wants the harness to learn from its sessions now | [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [Tessl](https://docs.tessl.io/automations/overview.md), [Backpass](https://registry.npmjs.org/backpass), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) | Automatic or human-gated learning is built in these tools, and the host's memory keeps notes between sessions. | Not built: Harness-Scaffold has no memory and reads no transcript. Its levers come from counted facts in the phase reports, and a person writes each lesson. |
| Testing whether a skill or prompt change helps | [Tessl](https://docs.tessl.io/automations/overview.md), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) | These tools have evaluations with baselines built today; GitHub Copilot's Evals are in preview. | Partly built: a suite replays three reference tickets on the changed and the current version of a pack, a brief or a tier (`tests/e2e/replay/`). It runs with stand-in agents, and its runs with the real tools are not made yet. No test of whether a skill's description triggers, and no blind A/B. |
| The lightest start, for small changes | [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills) | These tools carry little process, so a small change needs few steps. | Heavy by default: learning-curve-and-process-weight is 🟡. A quick pack for a small ticket keeps the plan approval and the code review, and ships in 1.0.0. |
| A full SDLC method, with discovery | [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | BMAD covers discovery with its persona agents; Harness-Scaffold runs the tickets with gates, and BMAD's method can be imported into it. | Built: spec-model and ids-and-traceability are ✅, with one page per item and a gate on code that no specification covers. Discovery is 🟡 on elicitation and defining the needs. |
| Several vendors' agents in one run, today | [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [GitHub Copilot](https://registry.npmjs.org/@github/copilot), [oh-my-claudecode](https://registry.npmjs.org/oh-my-claude-sisyphus) | Cross-runtime execution is built in these tools, so one run can use agents from several vendors. | Built (ai-tools ✅): `orchestrator.routing` runs each agent kind on its own tool of `ai-tools` (`src/hscaffold/engine/orchestrator/routing/`), so one run can use the agents of several vendors. By default, every kind runs on the first tool. |
| Local or open-weight models | [Codex CLI](https://learn.chatgpt.com/docs/changelog), [OpenCode](https://github.com/anomalyco/opencode), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0) | These tools have providers for local and open-weight models built in, and GSD Core runs reviewer lanes on them. | Built through one adapter: OpenCode runs the packs on any provider it reaches, local models included (`src/hscaffold/extension/adapter/ai/opencode/`). No cell scores local or open-weight models. |
| A regulated team, where every rule needs proof | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | Each rule is proved on a broken and a clean example, each has an enforcer that is not an agent, and each run keeps a record. | Built: rule-enforcement and deterministic-gates are ✅, with a non-agent enforcer for each rule and fixed commands decided by exit code. |
| A solo developer on one tool | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Superpowers](https://github.com/obra/superpowers), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2) | The tool's own features cover most of the need, and a skill pack or a light change format adds the rest with nothing to orchestrate. | Not the best fit: the engine's default is the heaviest read, and it needs a repository with specifications to run. |

<!-- /benchmark:contexts -->

### Combinations

<!-- benchmark:combinations -->

| Combination | Tools | How | Why |
| --- | --- | --- | --- |
| Harness-Scaffold with Tessl | [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold), [Tessl](https://docs.tessl.io/automations/overview.md) | Tessl evaluates and distributes skills, and Harness-Scaffold runs the tickets with those skills under its gates. | Each tool does the part it does best, and neither has to build the other's. |
| BMAD or OpenSpec imported into Harness-Scaffold | [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | The team keeps its discovery in BMAD or its deltas in OpenSpec, and the importer brings them into Harness-Scaffold to run. | The importer for each is built (T7.11), so the method moves without a rewrite. |
| Superpowers or mattpocock/skills as a skill pack | [Superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills), [Harness-Scaffold](https://github.com/gpbcom/harness-scaffold) | The skills of the two tools become a skill pack, which runs under Harness-Scaffold's gates. | This needs a pack kind for skills, which is not built yet (ships in 1.0.0, T9.47). Until then, the team installs the skills by hand. |
| Any of them on Claude Code or Codex with managed settings | [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog) | The method runs on Claude Code or Codex, and the organisation's managed settings hold the policy for every developer. | Both platforms deliver managed settings with locks, so a company's policy is set once for each developer. |

<!-- /benchmark:combinations -->

## The matrix by group

Each group of the matrix has one score grid, with the tools as rows and its criteria as columns. Each cell is coloured
and holds its symbol, with a legend under the grid. Below the grids, one stacked bar per tool counts its ✅, 🔌, 🟡
and ❌ cells out of the criteria compared, and each segment shows its number. The bars are sorted by their ✅ count. A
Harness-Scaffold cell marked `ships in 1.0.0` rests on a ticket of the roadmap's phases P0 to P9.

<!-- benchmark:matrix -->

![How many of the 32 criteria counted each scored tool scores ✅, 🔌, 🟡 or ❌, as one stacked bar per tool, the bars sorted by their ✅.](chart/matrix.svg)

| Tool | ✅ | 🔌 | 🟡 | ❌ | Compared |
| --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | 17 | 0 | 11 | 0 | 28 of 32 |
| GSD Core | 14 | 0 | 8 | 1 | 23 of 32 |
| Kiro | 14 | 0 | 8 | 0 | 22 of 32 |
| Factory | 14 | 0 | 5 | 4 | 23 of 32 |
| Devin | 14 | 0 | 4 | 5 | 23 of 32 |
| GitHub Copilot | 13 | 0 | 5 | 5 | 23 of 32 |
| Codex CLI | 12 | 2 | 6 | 4 | 24 of 32 |
| Spec Kitty | 12 | 1 | 6 | 0 | 19 of 32 |
| Claude Code | 12 | 1 | 5 | 6 | 24 of 32 |
| Grok Build (formerly Cursor) | 12 | 0 | 6 | 5 | 23 of 32 |
| BMAD Method | 11 | 2 | 10 | 1 | 24 of 32 |
| Antigravity CLI | 11 | 2 | 7 | 3 | 23 of 32 |
| oh-my-openagent | 11 | 0 | 8 | 4 | 23 of 32 |
| Everything Claude Code (ECC) | 10 | 2 | 12 | 0 | 24 of 32 |
| Tessl | 9 | 5 | 5 | 5 | 24 of 32 |
| OpenCode | 9 | 3 | 4 | 8 | 24 of 32 |
| Spec Kit | 8 | 6 | 10 | 0 | 24 of 32 |
| oh-my-claudecode | 8 | 0 | 14 | 1 | 23 of 32 |
| Gemini CLI | 7 | 4 | 8 | 5 | 24 of 32 |
| mattpocock/skills | 7 | 0 | 13 | 5 | 25 of 32 |
| Jules | 7 | 0 | 7 | 10 | 24 of 32 |
| Superpowers | 6 | 0 | 13 | 6 | 25 of 32 |
| Pi | 5 | 13 | 3 | 3 | 24 of 32 |
| OpenSpec | 5 | 1 | 13 | 6 | 25 of 32 |
| PRPs (Wirasm/prp) | 5 | 0 | 15 | 3 | 23 of 32 |
| spec-workflow-mcp | 5 | 0 | 11 | 8 | 24 of 32 |
| Conductor | 4 | 0 | 10 | 8 | 22 of 32 |
| Ruflo | 3 | 4 | 12 | 2 | 21 of 32 |
| Task Master | 3 | 0 | 17 | 4 | 24 of 32 |
| Agent OS | 2 | 0 | 9 | 13 | 24 of 32 |
| AI Dev Tasks | 2 | 0 | 7 | 14 | 23 of 32 |
| SuperClaude | 1 | 2 | 16 | 4 | 23 of 32 |
| Backpass | 1 | 0 | 8 | 15 | 24 of 32 |

**Identity**

![Score grid of the group Identity, with 33 tools as rows and 6 criteria as columns, every cell of which the table below gives.](chart/grid-identity.svg)

| Tool | Form factor | Licence | Maturity | Install and platforms | AI tools | Languages |
| --- | --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | ➖ Python engine and the `hscaffold` command, which runs workflow packs and generates each AI tool's files as managed files (`src/hscaffold/command/`, `src/hscaffold/engine/managed/`). ([evidence](../technical/architecture.md#overview)) | ➖ Apache-2.0, as the footer of the technical documentation states. ([evidence](../technical/architecture.md)) | ➖ Version 1.0.0; `hscaffold release` runs every suite and writes the changelog and the release notes. ([evidence](../manual/f06-board-gitflow-and-release.md#release-a-version)) | ✅ Binary, PyPI, Homebrew, winget and Scoop channels, and install scripts with checksums and signing (`packaging/`); one release pipeline for every channel and a plugin in the Claude Code and Codex marketplaces (ships in 1.0.0, T9.07, T9.13). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | ✅ Adapters for Claude Code, Codex, Gemini, Cursor and Antigravity, and the `AGENTS.md` common layer for any other tool (`src/hscaffold/extension/adapter/ai/`); an adapter for an open multi-provider coding agent (ships in 1.0.0, T5.26). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ Python and TypeScript language packs, and a generic pack whose commands the project declares (`src/hscaffold/extension/pack/`); rules in any language. ([evidence](../technical/architecture.md)) |
| BMAD Method | ➖ Skills pack, npx installer, modules; optional BMad Loop CLI | ➖ MIT with a trademark notice | ➖ 57k stars, about 170 contributors, 3 releases in 20 days | ➖ npx; native plugin marketplaces of Claude Code, Codex, Copilot and Cursor | ➖ Claude Code, Codex, Cursor, Copilot CLI, Qwen, Antigravity and any skills tool | ➖ Any |
| Spec Kit | ➖ Python CLI, integrations, extensions, presets, workflow engine | ➖ MIT | ➖ 157k stars, about 391 contributors, GitHub-backed | ➖ uv; three OS; PowerShell 7 from the next minor | ✅ 43 built-in integrations plus 1 community (the previous benchmark said 48) | ➖ Any |
| OpenSpec | ➖ Node CLI, skills, schemas, presets | ➖ MIT | ➖ 78k stars, Radar Trial | ➖ curl, PowerShell, npm, brew | ✅ 30 or more (vendor) | ➖ Any |
| GSD Core | ➖ npx installer of commands, agents, skills and a `gsd-tools` CLI | ➖ MIT | ➖ 12.5k stars (64k archived) | ➖ npx, Node | ✅ Many runtimes, a `capability.json` each | ➖ Any |
| Kiro | ➖ Proprietary IDE, CLI, web | ➖ Proprietary | ➖ AWS; IDE released almost daily | ➖ Installer per OS; account | ➖ Itself | ➖ Any |
| Superpowers | ➖ Skills plugin | ➖ MIT | ➖ 343k stars | ➖ Plugin per harness, in both vendors' marketplaces | ✅ About 15 | ➖ Any |
| Ruflo | ➖ npm CLI, MCP, daemon, plugins | ➖ MIT | ➖ 85k stars, 15 releases in 20 days | ➖ npx; SLSA provenance | ➖ Claude Code, Codex, Grok Build, Antigravity | ➖ Any |
| Task Master | ➖ MCP server plus CLI | ➖ MIT plus Commons Clause | ➖ 29k stars, no release since 2026-03-31 | ➖ npm or MCP add | ➖ Many editors | ➖ Any |
| Claude Code | ➖ The AI tool itself | ➖ Commercial | ➖ Vendor product, about 21 versions in 20 days | ➖ Native | ➖ Itself | ➖ Any |
| Codex CLI | ➖ Local terminal agent from OpenAI, beside a desktop app, an IDE extension and cloud tasks | ➖ Apache License 2.0 for the CLI repository | ➖ 140,049 stars and 22,180 forks on 2026-12-25; latest release 0.180.0 on 2026-12-23 | ➖ Install script, npm or Homebrew; macOS, Linux and Windows | ➖ Itself: it is the AI tool; it can import a Claude Code or Cursor setup | ➖ Any; the CLI page names no language limit |
| GitHub Copilot | ➖ Terminal agent, desktop app, IDE integrations and a cloud agent on GitHub, under one subscription | ➖ Proprietary: GitHub's own licence to install and run the CLI | ➖ Commercial service; 11.5k stars for the CLI repository on 2026-12-10 | ➖ Script, Homebrew, WinGet or npm; Linux, macOS and Windows; needs a Copilot subscription | ➖ Itself: it is the AI tool, in the terminal, IDEs and GitHub | ➖ Any; the how-to index names no language limit |
| Tessl | ➖ CLI, plugin registry, web app and cloud loops that run skills on a repository | ➖ No open-source licence identifier; the npm package points to its own LICENSE.md | ➖ Five CLI releases in December 2026, latest 0.131.0; no star count read | ➖ Shell script, Homebrew or winget; npm deprecated; Mac, Linux and Windows | ✅ The CLI sets up nine named coding agents, plus its own agent | ➖ Any; plugins carry context, not code tied to one language |
| Everything Claude Code (ECC) | ➖ Plugin and npm installer of agents, skills, commands, hooks and rules | ➖ MIT, as the README states | ➖ 329.2k stars, 5,971 commits, latest release 2.2.3 of 2026-10-01 | ➖ Plugin command or npx with Node 18; Linux, macOS, and Windows with limitations | ✅ Claude Code first, then Codex, Cursor, OpenCode, Gemini and many more, with uneven coverage | ➖ Any; rule packs for TypeScript, Python, Go, Swift, PHP and ArkTS |
| SuperClaude | ➖ Python package that installs slash commands, agents and modes into Claude Code | ➖ MIT, as the README states | ➖ 23.9k stars and 2.0k forks on a copy of October 2026; v4.3.1 in November 2026 | ➖ pipx, pip, npm or git clone; Linux, macOS and Windows | ➖ Claude Code only; sibling projects serve Gemini and Qwen | ➖ Any; commands are prompts not tied to one language |
| PRPs (Wirasm/prp) | ➖ Claude Code plugin of skills and agents; the skills can also be copied | ➖ MIT, as the README states | ➖ 2.3k stars, 601 forks and no release, on a copy of October 2026 | ➖ Claude Code plugin marketplace, or copied skill folders; systems not stated | ➖ Claude Code, with skill variants for Codex | ➖ Any; validation uses the commands of the project |
| Spec Kitty | ➖ A Python CLI that installs slash commands for AI coding agents | ➖ EUPL-1.2 or later on the main branch; MIT for releases up to 4.0.0rc9 | ➖ 1.8k stars, 208 forks, 22,544 commits; ten stable 3.2 releases from June to September 2026 | ➖ uv or pipx, Python 3.11 or later; Linux, macOS, or WSL2 on Windows | ✅ Its documentation lists 12 agents, among them Claude Code, Codex, Cursor and Copilot | ➖ Any; the README names no language limit |
| Agent OS | ➖ Markdown slash commands, standards profiles and shell scripts copied into a project | ➖ MIT | ➖ 5.5k stars, 828 forks, 132 commits; version 3.0 dates from January 2026 | ➖ A Git clone in the home folder, then a project script; full steps need an email address | ➖ Claude Code, Cursor, Antigravity, Windsurf, Gemini, Copilot and tools that read file references | ➖ Any language and any framework |
| Conductor | ➖ A plugin of six skills for Antigravity and Claude Code | ➖ Apache-2.0 | ➖ 3.9k stars, 311 forks, 133 commits; no release count on the page | ➖ One plugin command in Antigravity, or a marketplace in Claude Code; no system named | ➖ Antigravity and Claude Code | ➖ Any; the person sets the language, database and frameworks |
| AI Dev Tasks | ➖ Two Markdown prompt files, one for a PRD and one for a task list | ➖ Apache-2.0 | ➖ 7.8k stars, 1.7k forks, 65 commits, no release | ➖ Clone the repository or copy the files; nothing to install on any system | ➖ Any assistant that reads files; the README names Amp, Claude Code and Windsurf | ➖ Any; the README names no language |
| Grok Build (formerly Cursor) | ➖ Desktop app (Agents Window), terminal agent, headless mode and cloud agents | ➖ Apache 2.0 for the terminal agent's first-party code; no licence seen for the desktop app | ➖ 28,473 stars for the terminal agent; nine CLI and four desktop releases in December | ➖ Shell or PowerShell installer; macOS, Linux and Windows; separate desktop download | ➖ Itself; it also reads Claude Code hooks and rule files | ➖ Any; guides for Python, JavaScript, TypeScript, Swift, Java and C# |
| Gemini CLI | ➖ Open-source terminal agent with a headless mode and extensions | ➖ Apache License 2.0 | ➖ 110,384 stars; weekly releases; replaced by Antigravity CLI for unpaid and Google One users | ➖ npm, Homebrew, MacPorts or Anaconda; Node.js 20; macOS, Windows and Ubuntu | ➖ Itself: it is the AI tool | ➖ Any; the docs index names no language limit |
| Antigravity CLI | ➖ Terminal agent (agy), beside a desktop app, mobile, web, IDE extensions and an SDK | ➖ Google's terms of service; the README states no open-source licence | ➖ Ten CLI releases, 1.5.21 to 1.5.30, by 12 December; star count not seen | ➖ Shell, PowerShell or CMD installer; macOS, Windows, Linux and ChromeOS | ➖ Itself: it is the AI tool | ➖ Any; the docs index names no language limit |
| Devin | ➖ Cloud agent with a web app, a desktop IDE and a terminal CLI | ➖ Proprietary, used under platform terms | ➖ Commercial service; desktop 3.18.13 on 2026-12-25, several point releases a week in December | ➖ Hosted; CLI by script, Homebrew or PowerShell; desktop on Mac, Windows and Linux | ➖ Itself; can read rules and skills from Claude Code and Cursor | ➖ Any; the pages read state no limit |
| Factory | ➖ Desktop and web app, terminal CLI, SDK and chat integrations around one agent, Droid | ➖ Proprietary, all rights reserved | ➖ Commercial; CLI went from 1.5.0 on 2026-11-06 to 1.42.0 on 2026-12-25 | ➖ Script, Homebrew or npm; macOS, Linux and Windows; account needed | ➖ Itself; imports agents and compatible plugins from Claude Code | ➖ Any; the pages read state no limit |
| Jules | ➖ Hosted cloud agent with a web app, a CLI and an API; discontinued | ➖ Hosted Google service; its FAQ states no licence | ➖ Discontinued: read-only since 11 November 2026; last feature entry in March 2026 | ➖ Web app with a GitHub account; optional CLI through npm; tasks run on Ubuntu | ➖ Itself: it is the AI tool | ➖ Any; works best with JavaScript, TypeScript, Python, Go, Java and Rust |
| spec-workflow-mcp | ➖ MCP server with a web dashboard and a VS Code extension | ➖ GPL-3.0 | ➖ 4.3k stars, 361 forks, 425 commits; the maintainer announces a break | ➖ npx in the MCP client settings; dashboard also in Docker | ✅ Setup given for nine MCP clients, among them Claude Code, Cursor, Codex and OpenCode | ➖ Any; its own interface has 11 human languages |
| mattpocock/skills | ➖ Set of agent skills, as a plugin or copied files | ➖ MIT | ➖ 329.3k stars, 27.7k forks; v1.3.2 is the last release seen | ➖ Plugin or npx skills, then one setup skill per repository | ✅ Plugins for four tools; npx skills covers Cursor, OpenCode, Devin, Windsurf, Amp and Pi | ➖ Any; the README states no language limit |
| OpenCode | ➖ Open-source terminal agent, with a desktop app and a web version | ➖ MIT licence, open source | ➖ 229.5k stars on 2026-11-27; contributor count not shown on the page read | ➖ Script, npm, Homebrew, Arch packages, mise or Nix; macOS, Linux and Windows | ➖ Itself: it is the AI tool, with a choice of model providers | ➖ Any; the docs index names no language limit |
| Pi | ➖ Terminal coding agent, with an SDK, RPC mode and packages | ➖ MIT | ➖ 118.2k stars, 15.1k forks, 7,131 commits when read | ➖ Install script or npm, on macOS, Linux and Windows; Node.js 22.19 | ➖ Itself, with many model providers | ➖ Any; the README states no language limit |
| oh-my-openagent | ➖ Standalone terminal agent on a fork of Pi; OpenCode and Codex editions | ➖ Sustainable Use License 1.0, source available | ➖ 70.4k stars, 5.8k forks, 26,001 commits when read | ➖ Install script, PowerShell, bun or npm, on macOS, Linux and Windows | ➖ Itself, plus editions for OpenCode and Codex | ➖ Any; adds language server and AST tools |
| oh-my-claudecode | ➖ Claude Code plugin with skills, agents and hooks, and an npm CLI | ➖ MIT | ➖ 40.6k stars, 3.6k forks, 6,073 commits when read | ➖ Claude Code marketplace or npm; tmux on macOS and Linux, psmux on Windows | ➖ Claude Code; team workers also on Codex, Gemini, Antigravity, Grok, Cursor and Muse | ➖ Any; the README states no language limit |
| Backpass | ➖ CLI that proposes edits to agent instruction files and skills from past sessions | ➖ MIT | ➖ 1.5k stars, 126 forks, 145 commits; still version 0.1 | ➖ npm or npx, Node 22.5 or later with `acpx`; paths verified on macOS and Linux | ➖ Reads sessions of seven tools, among them Claude Code, Codex, OpenCode and Cursor CLI | ➖ Any; it reads session transcripts and instruction files, not source code |

**Specifications**

![Score grid of the group Specifications, with 33 tools as rows and 8 criteria as columns, every cell of which the table below gives.](chart/grid-specifications.svg)

| Tool | Spec model | IDs and traceability | Elicitation | Defining the needs | Semantic ambiguity | Entities and data model | Personas | Brownfield and reverse engineering |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | ✅ One page per item with its ID, sections, links and flowcharts checked (`src/hscaffold/module/spec/`); delta changes, opt-in (`src/hscaffold/module/spec/change/`). ([evidence](../manual/f04-specifications.md)) | ✅ IDs checked, and a gate on code the specifications do not cover (`src/hscaffold/module/spec/coverage/`); `hscaffold spec impact` (`src/hscaffold/module/spec/impact/`); `covers` in plan tasks (`src/hscaffold/module/ticket/plan/`). ([evidence](../manual/f04-specifications.md)) | 🟡 The requirements interview, facilitated by a panel of role agents, with objectives in three bands (`src/hscaffold/module/setup/interview/`); a test keeps the technical coverage of its topics. ([evidence](../manual/f11-requirements-interview.md)) | 🟡 An interview record cannot be confirmed until every topic has a state (`src/hscaffold/module/setup/`); the pages are drafted by writer and reviewer agents, and a person reads them. ([evidence](../manual/f11-requirements-interview.md)) | 🟡 Scripts find vague words, placeholders, missing measures, glossary drift and contradiction candidates (`src/hscaffold/module/spec/wording/`, `src/hscaffold/module/spec/contradiction/`); they only ask and never block a change, and an agent confirms each contradiction. ([evidence](../manual/f04-specifications.md)) | 🟡 Entity pages, a gate on unspecified states, and a data model drafted by agents and enforced by the engine (`src/hscaffold/module/spec/`); every entity used and named once (ships in 1.0.0, T3.38). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)) | 🟡 Persona pages named by use cases and screens, and checked by the engine (`src/hscaffold/module/spec/`); used and named once (ships in 1.0.0, T3.38); the pages are written by agents. ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)) | 🟡 A scan of an existing repository, rules taken from its instructions, linters and CI (`src/hscaffold/module/adoption/`); installation with backups after a review of the proposed rules (ships in 1.0.0, T7.07); conventions inferred by agents and screen specifications drawn from code, as proposals (ships in 1.0.0, T7.05, T7.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md)) |
| BMAD Method | ✅ Ticket tree, PRD, architecture; EARS criteria (7.2) | ✅ `covers`, `after`, and requirement IDs traced to review with `tickets.py trace` (7.2) | ✅ Deepest; a brief that adapts to the stakes (7.2) | ✅ Brief and PRD, three bands | 🟡 Tags, open questions, rubric | 🟡 Shared nouns | ❌ By design | ✅ Deep recon |
| Spec Kit | ✅ Constitution; spec, plan, tasks | 🟡 By convention; LLM `analyze` | 🟡 `clarify` | ✅ Prioritised stories, `FR-nnn`, success criteria | ✅ Markers, `clarify`, `analyze` (prompts) | ✅ `data-model.md` | 🟡 Journeys | 🟡 `init --here` |
| OpenSpec | ✅ Living specs plus deltas | 🟡 Requirement names; `validate` | 🟡 `explore` | 🟡 Proposal | 🟡 `validate` keywords | ❌ No entity or data model section in the default schema; design only covers significant data model changes | ❌ None in the default schema, the skills page, the glossary or the guide to writing specs | ✅ Brownfield-first |
| GSD Core | ✅ `.planning/` per phase | 🟡 REQ-IDs, coverage gate | ✅ Questioning, ambiguity score | ✅ Requirements with out of scope | ✅ Ambiguity gate scored by the agent | 🟡 Schema-drift gate | ❌ None in the README, the docs index or the requirement and specification templates | ✅ Onboard, map |
| Kiro | ✅ EARS, design, tasks | 🟡 IDE links | 🟡 Chat drafting | ✅ EARS stories | ✅ Solver over formalised requirements | 🟡 Design data models | 🟡 Stories name the user | 🟡 Steering; imports Claude Code and Codex memories |
| Superpowers | 🟡 Design doc and plan, skipped for small fixes (7.1) | 🟡 Requirements carry no IDs; the agent checks that each has a task | ✅ Brainstorming | 🟡 Goals and non-goals | 🟡 Builder-guess check | ❌ No entity or data model section in the README or the brainstorming skill | ❌ No product user personas in the README or the brainstorming skill | 🟡 The agent reads the existing project before asking; no lasting analysis is written |
| Ruflo | 🟡 A SPARC skill names specification to completion phases, followed by agents from prompts | 🟡 The specification agent template numbers requirements; the SPARC plugin reports a traceability matrix | ❌ No interview or questions to the person in the README, user guide or specification agent | 🔌 SPARC plugin | ❌ The specification agent advises against vague terms, but nothing looks for them | 🔌 SPARC | ❔ Unknown in the sources read on 2026-12-23. | 🟡 Pretraining learns codebase patterns and a worker maps structure; no specifications are written |
| Task Master | 🟡 PRD to tasks | 🟡 Task IDs | ❌ The PRD page advises chatting with an LLM; no interview command | 🟡 PRD templates | 🟡 Glossary heading | 🟡 Template section | 🟡 Template heading | 🟡 `migrate` |
| Claude Code | ❌ No specification model in the docs index; SPEC.md is a free-form file | ❌ No requirement IDs or tracing in the docs index or best practices | 🟡 Plan mode | ❌ No brief or PRD feature; best practices only suggest prompting for a SPEC.md | 🟡 Asks | ❌ No data model specification in the docs index or common workflows | ❌ No product user personas in the docs index or common workflows | 🟡 The init command analyses the codebase and writes a CLAUDE.md, not specifications |
| Codex CLI | ❌ No model of requirements, design and tasks documents in the docs index | ❌ No requirement IDs or traces in the docs index or the best practices guide | 🟡 Plan mode asks clarifying questions before it plans; the user can ask to be interviewed | 🟡 A published use case gives a prompt that drafts a requirements document; no built-in format | 🟡 On request it questions a vague idea before coding; no check for contradictory requirements | ❌ No entity or data model document in the docs index | ❌ No product user personas in the docs index | 🟡 The init command scaffolds an instruction file; prompts map a code base, without writing specifications |
| GitHub Copilot | ❌ No requirements, design and tasks documents in the how-to index; plan mode writes one plan | ❌ No requirement IDs or traces in the how-to index or the plan mode page | 🟡 Plan mode asks clarifying questions, then waits for approval before it implements | 🟡 From a prompt it drafts a parent issue with sub-issues; no brief or story format | 🟡 The plan agent is told to list open questions on ambiguous requirements; no check for contradictions | ❌ No entity or data model document in the how-to index | ❌ No product user personas in the how-to index | 🟡 The init command prepares instructions for a repository; the cloud agent answers questions about existing code |
| Tessl | 🔌 Its own spec-driven-development plugin adds Markdown spec files with targets and linked tests | 🔌 The plugin links requirements to tests and files; no requirement IDs in its format | 🔌 The plugin has the agent interview the stakeholder, one question per message | 🔌 The plugin writes functional requirements from an interview; no PRD or user stories described | 🔌 The plugin's requirement skill asks the agent to clarify ambiguous requirements before coding | ❌ No entity or data model step in the docs index or the spec plugin format | ❌ No product user personas in the docs index or the spec plugin | 🟡 Loops read past reviews and agent runs, then propose rules and skills; no code analysis into specs |
| Everything Claude Code (ECC) | 🟡 Prompt commands write a PRD file and a plan file; no separate requirements or design documents | 🟡 One skill numbers acceptance criteria and tables their evidence, by instruction only | ✅ The PRD command questions the person in several rounds before writing | ✅ The PRD command records the problem, users, success metrics and what is not built | 🟡 The plan prompt tells the agent to stop and ask when requirements are unclear | 🟡 A capability skill lists data model implications in its contract, with no model document | 🟡 The PRD prompt asks for the most important user, with role and context | ✅ A skill analyses an unfamiliar code base and writes an onboarding guide with an architecture map |
| SuperClaude | 🟡 Prompts produce a requirements brief, a design and a workflow, with no fixed document model | ❌ No requirement IDs or trace in the README or the command guide | ✅ A brainstorm command and mode question the person in a Socratic dialogue | 🟡 A requirements agent can write a PRD on request; no fixed template described | 🟡 A simulated expert panel critiques a specification for clarity and testability, by prompt | 🟡 The design command can draw a database diagram, by prompt | 🟡 A requirements agent example includes user personas in a PRD; no persona step | 🟡 An index command writes a short project index from the code; no specifications from it |
| PRPs (Wirasm/prp) | 🟡 Prompt skills write a PRD file and a plan file; no separate requirements or design documents | 🟡 The agent maps each acceptance criterion to an observation; no requirement IDs described | ✅ The PRD skill questions the person phase by phase and waits for answers | ✅ The PRD skill records the problem, users, success metrics and what is not built | 🟡 The plan prompt tells the agent to ask when ambiguity would change the result | 🟡 A skill draws entity or class diagrams beside a plan when data changes | 🟡 The PRD prompt asks for the most important user, with role and context | 🟡 A skill documents how the code works, one question at a time, not as specifications |
| Spec Kitty | ✅ Each mission has a specification, a plan, tasks and work package files | ✅ Work packages cite requirement IDs, and a gate reports malformed or unknown ones | ✅ A discovery interview opens every run and holds it until the person answers | ✅ The specification holds user stories, requirements and acceptance criteria | ✅ Prompts find underspecified areas, and an analysis compares specification, plan and tasks | ✅ The plan step writes a data model file for software missions | ❔ Not on the README or command pages read; the documentation is too large to conclude | ❔ Not on the README, PyPI or command pages read; the documentation is too large to conclude |
| Agent OS | 🟡 A dated folder of plan, scope, standards and references; the plan itself comes from plan mode | ❌ None in the README, the changelog or the page on shaping specifications | 🟡 Two commands ask questions, one on the product and one on the feature | 🟡 A command writes the mission, roadmap and tech stack; no requirements or success criteria | 🟡 Prompted questions clarify a feature's scope; nothing looks for contradictions | ❌ None in the README or the page on shaping specifications | 🟡 The mission file names target users, without detailed personas | ✅ A command reads the code base and writes its patterns as standards files |
| Conductor | ✅ Each track has a specification and a plan, beside product, tech stack and workflow files | 🟡 Each track has an ID; the skill gives requirements none | 🟡 Its prompts ask two to four questions per track, and interview the person at setup | ✅ The specification holds functional and other requirements, acceptance criteria and what is out of scope | 🟡 The agent asks clarifying questions; no check looks for contradictions | ❌ None in the README or in the skill that writes specifications | 🟡 The product file names the users, without detailed personas | ✅ Setup scans an existing project read-only and infers its stack for the context files |
| AI Dev Tasks | 🟡 A PRD outline and a task list, with no design document | 🟡 The prompt numbers the PRD's requirements; no link from tasks back to them was found | 🟡 The prompt asks three to five clarifying questions before it writes the PRD | ✅ The PRD holds goals, user stories, numbered requirements, non-goals and success metrics | 🟡 The prompt looks for critical gaps in the request and lists open questions | ❌ None in the README or the PRD prompt | ❌ None in the PRD prompt, which only sets a junior developer as the reader | ❔ The README is silent, and the file of the task prompt could not be opened |
| Grok Build (formerly Cursor) | ❌ No specification documents in the docs index or the plan mode page | ❌ No requirement IDs or traces in the docs index or the plan mode page | 🟡 Plan mode asks clarifying questions before it writes a plan | 🟡 The product manager guide shows prompts that draft specs; no brief or story format | 🟡 The terminal agent may enter plan mode when a task looks ambiguous | ❌ No entity or data model document in the docs index | ❌ The product manager guide and docs index describe no product user personas | 🟡 The agent writes documentation from existing code when prompted |
| Gemini CLI | 🔌 The Conductor extension writes a spec and a plan for each track of work | ❌ No requirement IDs or traces in the docs index or the plan mode page | 🟡 Plan mode may ask questions or offer options before it drafts a plan | 🔌 The Conductor extension records product goals and detailed requirements | ❌ No check for unclear or contradictory requirements in the plan mode page or docs index | ❌ No entity or data model document in the docs index | 🟡 The Conductor extension notes the product's users in its context file; no persona format | 🟡 The init command analyses the folder and writes a context file, not specifications |
| Antigravity CLI | 🔌 The Conductor plugin adds spec and plan files; built-in plans are single artifacts | ❌ No requirement IDs in the docs index, plan or teamwork pages | ✅ The grill-me command interviews the person one question at a time | 🟡 Teamwork drafts requirement blocks with testable criteria; no product brief or user stories | 🟡 Plan mode starts an interview when the agent finds the request ambiguous | ❌ No entity or data model document in the docs index, plan or teamwork pages | ❌ No product user personas in the docs index; SDK personas describe agents | 🟡 Plan mode reads the existing code and writes a plan, not specifications of that code |
| Devin | ❌ No model of requirements, design and tasks in the docs index; plan mode writes one plan file | ❌ No requirement IDs or traces in the docs index or the planning pages | 🟡 Plan mode asks clarifying questions before it writes the plan | ❌ Takes a product requirements document as input; no feature that writes one was found | 🟡 Confidence scores and questions show unclear tasks; no check of contradictory requirements | ❌ No entity or data model document in the docs index | ❌ No product user personas in the docs index | ✅ DeepWiki generates documentation, diagrams and source links from a repository |
| Factory | 🟡 Spec Mode saves one approved plan as Markdown; no defined requirements, design and tasks documents | ❌ No requirement IDs in the Spec Mode, Missions planning or Workstreams pages | 🟡 Spec Mode may ask clarifying questions; the fuller Missions interview is being deprecated | ❌ The person states outcome and constraints; no brief, story or requirements document is described | ❌ No check for unclear or contradictory requirements in the Spec Mode or planning pages | ❌ No entity or data model document in the Spec Mode or AutoWiki pages | 🟡 QA setup asks for user personas, for tests only, not for specifications | ✅ AutoWiki writes pages on architecture, modules, APIs and conventions from the code |
| Jules | ❌ No specification documents in the docs index; only a plan for each task | ❌ No requirement IDs or traces in the docs index or planning page | 🟡 The agent asks clarifying questions while it plans a task | ❌ No brief, user story or success criteria feature in the docs index | 🟡 The agent asks for feedback when a prompt is unclear to it | ❌ No entity or data model document in the docs index | ❌ No product user personas in the docs index | 🟡 It reads the existing code to plan a task, but writes no specification from it |
| spec-workflow-mcp | ✅ Requirements, design and tasks documents, each from a template | 🟡 Tasks name their requirements in a field; a missing delimiter is only a warning | ❌ Generates requirements from a request; no interview or questions in the guides or workflow prompt | ✅ User stories with acceptance criteria, aligned with a product document | ❌ No check for unclear or contradictory requirements in the README, guides or workflow prompt | 🟡 The design template has a data models section for the agent to fill | 🟡 The product steering document lists target users and personas | 🟡 The prompt tells the agent to look for reusable patterns in the code before designing |
| mattpocock/skills | 🟡 One spec template and tickets, written by the agent from the conversation | 🟡 User stories are numbered; review quotes spec lines, with no ID check | ✅ Grilling interviews the person along a design tree, with recommended answers | ✅ Spec holds the problem, solution, user stories and what is out of scope | 🟡 Grilling and the glossary skill question unclear terms, by prompt only | 🟡 Domain modelling writes a glossary of terms; schema changes are one spec bullet | 🟡 Each user story names an actor; no persona document | 🟡 Scans a code base for refactoring opportunities; writes no specification from it |
| OpenCode | ❌ None in the current docs index; a community plugin is listed only in the V1 docs | ❌ No requirement IDs or traces in the docs index | 🟡 A question tool lets the agent put questions to the user; no interview method | ❌ No brief, story or requirements document in the docs index | ❌ No check for unclear or contradictory requirements in the docs index or the agents page | ❌ No entity or data model document in the docs index | ❌ No product user personas in the docs index | 🟡 The Plan agent explores existing code on request; no documented command writes specifications from it |
| Pi | 🔌 A community package adds Spec Kit's spec, plan and tasks commands | ❌ No requirement IDs in the README or the docs index | 🔌 A community package asks clarification questions about the spec | 🔌 A community package writes a feature specification from a description | 🔌 A community package looks for ambiguities and inconsistencies between spec, plan and tasks | 🔌 A community package's plan command produces data models | ❌ No product personas in the README or the docs index | ❌ No code base analysis command in the README or the docs index |
| oh-my-openagent | 🟡 A work plan with acceptance criteria and QA scenarios; no requirements document | ❌ Plan tasks are numbered; the orchestration guide has no requirement IDs | 🟡 A planner explores the code, then asks only the decisions left to the owner | 🟡 The plan lists acceptance criteria; no brief, PRD or user stories | 🟡 A consultant agent looks for ambiguities in the plan, by prompt | ❌ No data model step in the README, orchestration guide or features reference | ❌ No product personas in the README, orchestration guide or features reference | 🟡 A skill writes AGENTS.md context files from the code base; no specifications |
| oh-my-claudecode | 🟡 An interview spec and a PRD of stories, written by prompts | 🟡 Stories carry IDs and are verified one by one; no trace to code | ✅ Deep interview questions the person before any code is written | ✅ Interview spec states goal and non-goals; the PRD holds stories with acceptance criteria | ✅ Deep interview scores ambiguity, as judged by the agent, before execution | 🟡 The interview spec has a table of key entities, fields and relationships | ❌ No product personas in the README or the reference | 🟡 A skill writes AGENTS.md context files from the code base; no specifications |
| Backpass | ❌ It handles agent instructions only; no specification documents in the README | ❌ Edits cite session quotes; no requirement IDs in the README | ❌ It learns from transcripts; it does not question the person about needs | ❌ No brief, stories or requirements in the README | ❌ It reports overlap between instructions and skills, not unclear requirements | ❌ No entities or data model in the README | ❌ No product user personas in the README | 🟡 Starts an instruction file where none exists and learns from sessions, not from the code |

**Execution**

![Score grid of the group Execution, with 33 tools as rows and 4 criteria as columns, every cell of which the table below gives.](chart/grid-execution.svg)

| Tool | Planning graph | Parallel execution and worktrees | Who runs the agents | Headless or CI |
| --- | --- | --- | --- | --- |
| Harness-Scaffold | 🟡 A planner agent drafts the plan; waves, file ownership, the plan check and the plan's questions are run by the engine (`src/hscaffold/module/ticket/plan/`). ([evidence](../manual/f05-tickets.md)) | ✅ Waves run in their own git worktrees (`src/hscaffold/engine/orchestrator/worktree/`), with hand-offs and limits on the agents at once. ([evidence](../manual/f05-tickets.md)) | ✅ The Python engine runs each agent through its tool's headless mode, with a journal to resume a run (`src/hscaffold/module/ticket/run/`); the step performers are wired to the workflow pack (ships in 1.0.0, T5.07). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ Replay from `harness.yaml` and pipelines for each Git host (`src/hscaffold/extension/adapter/git/`); Antigravity needs cached credentials, which `agy login --no-browser` obtains. ([evidence](../manual/f01-project-setup.md)) |
| BMAD Method | 🟡 Stories with `after` | ✅ An `orchestrator` setting runs parallel workers in worktrees (7.3, one day old) | ➖ The chat; BMad Loop | 🟡 Loop contract |
| Spec Kit | 🟡 `[P]` marks | 🔌 Community | ➖ The chat; workflow engine | ✅ Workflow engine, resume |
| OpenSpec | ❌ Checklist | 🟡 One store checkout per worktree (2.4.0); no runner | ➖ The chat | 🟡 `--json` |
| GSD Core | ✅ Waves, plan checker | ✅ Waves, optional worktrees | ➖ A top-level chat agent | 🟡 Autonomous mode, autopause |
| Kiro | ✅ Dependency waves | ✅ Parallel subagents (CLI 3.10.3) | ➖ Kiro | ✅ Headless CLI; untrusted headless runs (3.11.0) |
| Superpowers | 🟡 Bite-sized tasks | 🟡 Subagent per task | ➖ The chat | ❌ No headless or CI mode in the README; claude -p serves only its own tests |
| Ruflo | 🟡 Swarms | ✅ Swarms (vendor) | ➖ The chat, a daemon | 🟡 A headless variable and background workers exist; the user guide shows no CI run |
| Task Master | ✅ `next` | 🟡 Loop | ➖ The chat; `tm loop` | 🟡 The loop command runs each task in a fresh Claude Code session, with JSON output; no CI use is described |
| Claude Code | 🟡 Workflows, agent teams | ✅ Subagents up to 64, workflows | ➖ Itself; workflows resume after a failure (2.1.345) | ✅ `-p`, SDK, Action |
| Codex CLI | 🟡 Plan mode proposes an execution plan; no task dependencies or waves are described | ✅ Subagents run in parallel, and a flag starts a session in a managed worktree | ➖ The chat session, `codex exec` in a script, or cloud tasks | ✅ `codex exec` runs in scripts and CI, with JSON output and a GitHub Action |
| GitHub Copilot | 🟡 In fleet mode an agent identifies dependencies between subtasks; no written task graph is described | ✅ A fleet command runs subagents in parallel; another command creates a git worktree | ➖ The chat session, or a cloud agent on GitHub Actions | ✅ A prompt option runs one task, then exits, with a non-zero status when interrupted |
| Tessl | ❌ Loops chain triggers and actions; no task plan with dependencies in the docs index | 🟡 Several cloud runs may go at once under a concurrency limit; no worktrees described | ➖ Tessl's cloud runs loops on triggers; a person can also launch agents from the CLI | ✅ The Tessl agent runs non-interactively with print and JSON output, and loops run in the cloud |
| Everything Claude Code (ECC) | 🟡 PRD phases carry depends and parallel columns that the agent fills and reads | ✅ A worktree service predicts merge conflicts and cleans up the worktrees of parallel agents | ➖ The chat of the host tool; its loop commands and skills repeat runs | 🟡 A skill documents loops over Claude Code's print mode; the host tool does the headless run |
| SuperClaude | 🟡 Prompt commands plan a workflow with dependencies and split epics into subtasks | 🟡 Prompts ask for parallel tasks where possible; no worktrees in the docs read | ➖ The Claude Code chat, through instructions in context files | ❌ No headless or CI mode in the README or the command guide |
| PRPs (Wirasm/prp) | 🟡 PRD phases have depends and parallel columns, and plans order tasks, by prompt | 🟡 The README shows how a person runs PRD phases in separate worktrees by hand | ➖ The chat, or a loop script that starts a fresh headless session per stage | ✅ A loop script runs plan, implementation and review in headless sessions and can resume |
| Spec Kitty | ✅ Work packages carry dependencies, which a command finalises from a YAML file | ✅ Agents work in separate Git worktrees, so work packages can run in parallel | ➖ The chat, guided by a next command; an optional external orchestrator | 🔌 A separate orchestrator package drives agents through work packages, four at once by default |
| Agent OS | ❌ Version 3 retired its task breakdown and leaves to-do lists to the AI tool | ❌ Version 3 retired orchestration, and the changelog names no replacement | ➖ The chat of the AI tool, in its plan mode | ❌ None in the README, the changelog or the workflow page |
| Conductor | 🟡 A plan of ordered phases, tasks and sub-tasks, without stated dependencies | ❌ None in the README; the implement skill takes tasks one by one | ➖ The chat of Antigravity or Claude Code, through skills | ❌ None in the README; its flow waits for the person's approvals |
| AI Dev Tasks | ❌ A two-level checklist worked in order; neither the README nor the prompt index states dependencies | ❌ The README has one agent work through one sub-task at a time | ➖ The person, in the chat of their AI tool | ❌ None in the README; the person confirms before sub-tasks are written |
| Grok Build (formerly Cursor) | 🟡 Plans list tasks and workflow scripts order agents; no task dependency model | ✅ Parallel sessions and subagents run in isolated git worktrees | ➖ The chat, JavaScript workflow scripts, or cloud agents | ✅ Headless mode runs in scripts and CI with JSON output |
| Gemini CLI | ❌ The built-in todo list is a flat checklist; its page names no dependencies | 🟡 Sessions can run in separate worktrees; experimental and off by default | ➖ The chat: the main agent calls subagents, or the user names one | ✅ Headless mode returns text or JSON, with documented exit codes |
| Antigravity CLI | 🟡 Teamwork's agent writes a plan with milestones and dependency flow; no checked task graph | ✅ Workflow scripts run agents in parallel, each in its own git worktree | ➖ The chat, a coordinator agent, or a Python workflow script | ✅ Headless mode takes one prompt and returns text, JSON or streamed JSON |
| Devin | 🟡 Scripted workflows have stages fed by earlier ones; plans show no task dependencies | ✅ Managed sessions run in parallel in their own machines; desktop sessions can use worktrees | ➖ Its cloud, a coordinator session, or the local CLI and desktop app | ✅ The CLI has a print mode that answers one prompt and exits |
| Factory | 🟡 The orchestrator records deliverables as tasks; the tasks page shows no dependencies | ✅ Workstreams run agents in parallel; a flag puts a session in its own worktree | ➖ The chat session, a workstream orchestrator, automations or `droid exec` | ✅ `droid exec` runs one task without a person and exits non-zero on a refused action |
| Jules | ❌ Plans are step lists; the planning page names no dependencies or waves | ✅ Parallel sessions each ran in their own virtual machine, without git worktrees | ➖ Google's cloud service, one virtual machine for each task | ✅ An API and scheduled tasks ran it without a person |
| spec-workflow-mcp | 🟡 A task breakdown lists dependencies and order; no waves are computed | 🟡 Worktrees share one specification folder; it starts no agents itself | ➖ The person's chat in an MCP client | ❌ No unattended mode; approval needs a person in the dashboard or the extension |
| mattpocock/skills | ✅ Tickets carry blocking edges, and agents work the unblocked frontier | ✅ Implementer subagents run in the background, each in its own worktree and branch | ➖ The chat, which delegates to subagents | ❌ No headless or CI mode in the README |
| OpenCode | ❌ The Plan agent explores and plans; no task dependencies, and todo lists are off by default | ✅ Subagents run in the background, and the terminal interface lists and creates git worktrees | ➖ A shared local server, driven from the chat or `opencode run` | ✅ `opencode run` answers without the interface and can print JSON for scripts |
| Pi | 🔌 A community package writes dependency-ordered tasks; the core has no plan mode | 🔌 A community package adds concurrent subagents and isolated worktrees | ➖ The Pi process, from its terminal, a script or the SDK | ✅ Print and JSON modes run a prompt, then exit; RPC and SDK too |
| oh-my-openagent | ✅ Tasks declare what blocks them, and unblocked tasks run in parallel | ✅ Background agents run in parallel, and each plan wave has its own worktree | ➖ The main agent of the session, which delegates to background agents | ✅ A run command works non-interactively and returns exit codes |
| oh-my-claudecode | 🟡 The team lead's prompt adds blocking links between tasks, which teammates respect | ✅ Team workers run in parallel; worktrees for them are opt-in | ➖ The Claude Code chat; tmux workers for the other command lines | 🟡 Terminal commands work in CI; the workflow skills need an active session |
| Backpass | ❌ It plans no development work; no tasks in the README | 🟡 A setting runs several transcript analyses at once; it runs no coding agents | ➖ The person runs the CLI, which calls models through installed agent tools | 🟡 Analysis prints plain lines in CI; applying edits expects a person or a decisions list |

**Control**

![Score grid of the group Control, with 33 tools as rows and 6 criteria as columns, every cell of which the table below gives.](chart/grid-control.svg)

| Tool | Deterministic gates | Rule enforcement | AI tool settings and hooks | Review | Git workflow and pull requests | PM and board |
| --- | --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | ✅ Fixed commands run by the engine decide by exit code: the done check on the change merged onto its target (`src/hscaffold/module/ticket/done/`), and the specification, drift and coverage gates (`src/hscaffold/module/spec/coverage/`). ([evidence](../manual/f05-tickets.md)) | ✅ A rule index and pages, and a registry with a non-agent enforcer for each rule (`src/hscaffold/module/rule/enforcer/`); rules proved on a broken and a clean example, enforcer kinds and rule packs (`src/hscaffold/module/rule/pack/`). ([evidence](../manual/f07-rules-and-enforcement.md)) | ✅ Five tools configured fully, their settings merged key by key (`src/hscaffold/engine/managed/`), and a hook catalogue (`src/hscaffold/module/rule/hook/`); MCP files merged key by key for every tool, TOML included, guards that refuse when they are missing or crash, and team-owned files that never drift (ships in 1.0.0, T9.38, T9.39, T9.42). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | 🟡 A read-only reviewer agent, with two rounds before the person decides, and the person's code review recorded (`src/hscaffold/module/ticket/review/`); review lenses run in parallel (ships in 1.0.0, T5.21). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ GitFlow with one commit and one automerge pull request per ticket (`src/hscaffold/module/ticket/finish/`), branch verdicts (`src/hscaffold/module/board/branch/`), and open pull requests rebased after a merge (`src/hscaffold/module/board/branch/rebase/`). ([evidence](../manual/f06-board-gitflow-and-release.md)) | ✅ Adapters for GitHub Projects, Jira, GitLab, Linear, Trello, Notion and Shortcut (`src/hscaffold/extension/adapter/pm/`), and a board created from the roadmap (`src/hscaffold/module/board/`); cards moved as tickets progress and the board shown in the terminal (ships in 1.0.0, T6.02, T6.03). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)) |
| BMAD Method | 🟡 `tickets.py`; reviews are prompts | 🟡 `rules.toml` with globs, prompts | 🔌 TEA hooks for Claude Code | ✅ Rewritten with effort levels and `review_model` (7.3) | 🟡 Local commits; refuses `main` without consent | 🟡 Mappings for Jira, Linear, GitHub Issues, Notion, Trello |
| Spec Kit | 🟡 Gate steps; hooks | 🟡 Constitution | 🟡 Its hooks in ten tools' configs | 🟡 `analyze` | 🔌 Git extension | 🔌 Jira, GitHub Issues |
| OpenSpec | ✅ Structural `validate` | 🟡 Rules in config | ❌ Writes skill folders only; the supported tools page names no settings, permissions or hooks | 🟡 `verify` | ❌ By design it runs no git; the person commits and opens the pull request | 🟡 A lifecycle action the team writes can move a linked issue, if its agent already has a Linear integration |
| GSD Core | 🟡 Mixed | 🟡 Guard hooks | ✅ Hooks wired per runtime; settings for Claude Code | ✅ Verifier | ✅ Atomic commits, `/gsd-ship` with `gh` | ❔ Unknown in the sources read on 2026-12-23. |
| Kiro | ✅ Hooks | ✅ Steering, hooks, managed policy | ✅ Native | ✅ Reviewer, timing configurable | ✅ Kiro Web creates a feature branch, commits, opens pull requests and answers review comments | 🟡 A label or comment on a GitHub issue starts the web agent; other trackers go through MCP |
| Superpowers | 🟡 Approval and review gates are prompts; helper scripts refuse only bad input | 🟡 Skills state mandatory rules that the agent reads; no mechanism blocks a breach | 🟡 One hook | ✅ Fix loop, five rounds at most | 🟡 Branches off `main` (7.1) | ❌ No tracker or board link in the README; plans stay in files |
| Ruflo | 🟡 Four gates refuse risky operations, in a guidance package installed separately as alpha | 🟡 The separate guidance package compiles CLAUDE.md into rules; otherwise agents read them | ✅ Claude Code settings; keeps others' since v3.84 | 🟡 A GitHub skill prompts several agents to review a pull request | 🟡 GitHub skills guide agents to review and merge pull requests | 🟡 A skill covers GitHub issues and boards; a claims board shows who holds an issue |
| Task Master | 🟡 TDD autopilot refuses to advance on failing tests, from results the agent reports | 🟡 Rule files are installed for the agent to read; only the TDD flow enforces its order | 🟡 Rule profiles write files for several tools; hooks are installed for Kiro | ❌ No code review step in the README, command reference or TDD guide | 🟡 TDD autopilot creates a branch and commits each subtask; it opens no pull request | 🟡 Paid cloud |
| Claude Code | ✅ Hooks you write | ✅ Mechanism; no catalogue | ✅ Mechanism | ✅ `/code-review`, Code Review | ✅ Creates branches in worktrees and pull requests, and links sessions to them | 🔌 MCP |
| Codex CLI | ✅ Hooks you write can deny a tool call by exit code; a failing hook lets it run | ✅ Command rules block by prefix, and administrator requirements hold over users; AGENTS.md is only read | ✅ Native settings, command rules and lifecycle hooks at system, user and project level | ✅ A review command checks uncommitted changes, a commit or a base branch | ✅ From an app worktree, a chat can commit, push its branch and open a pull request | ✅ A first-party Linear integration takes assigned issues and posts progress; the CLI reaches Linear through MCP |
| GitHub Copilot | ✅ Hooks you write block a tool call by decision or exit code; timeouts let it run | ✅ Managed deny rules block operations for all users; instruction files are only read | ✅ Native settings, permissions and hooks, for a user, a repository or an enterprise | ✅ Copilot reviews pull requests on GitHub, and a CLI command reviews local changes | ✅ The cloud agent creates branches, commits and pull requests; a CLI command manages pull requests | ✅ Sessions start from GitHub issues, natively; Jira, Linear and Azure Boards need an integration |
| Tessl | 🟡 Verifiers and reviews fail a CI check by exit code, but a model does the judging | 🟡 Agents read the rules; verifiers judged by a model can check them in CI | ✅ Writes plugin hooks and MCP servers into each agent's own configuration and removes them on uninstall | ✅ Tessl Code Review publishes a GitHub review and a check run on pull requests | ✅ Loops turn a labelled issue into a pull request and answer its reviews | ✅ GitHub, Linear and Jira tickets can start loops through built-in providers |
| Everything Claude Code (ECC) | ✅ Shipped hooks block tool calls by exit code, for example a commit with critical issues | 🟡 The agent reads the rule files; hooks enforce only some checks | ✅ The installer registers its hooks in Claude Code's settings and keeps existing entries | ✅ Commands review local changes or a pull request, with reviewers per language | ✅ Commands commit the chosen files and open a GitHub pull request | 🟡 Commands sync GitHub epics; a Jira command reads and updates tickets, through MCP or REST |
| SuperClaude | 🟡 Task mode asks the agent to check quality gates between phases, by prompt | 🟡 Rules are instructions in context files that the agent reads | 🟡 Writes instruction files and MCP configurations for Claude Code; no hooks in the install guide | 🟡 Commands analyse code quality and security; no dedicated review agent in the guide | 🟡 A git command writes conventional commit messages; no pull request flow described | ❌ No tracker or board in the README; its PM agent manages sessions, not tickets |
| PRPs (Wirasm/prp) | 🟡 An optional loop command decides by exit code; otherwise the agent's own marker counts | 🟡 Project guidelines are a file that the agent reads | ❌ No settings, permissions or hooks set up for the AI tool in the README | ✅ Specialist agents review a pull request, scaled to its risk, and post the result | ✅ Skills create a branch, commit the work and open a pull request | 🟡 Skills read tracker issues and post findings to GitHub issues; no board |
| Spec Kitty | ✅ The accept command checks subtasks, clarifications, artefacts, paths and a clean tree | 🟡 Governance text reaches agents; version 4 takes it from a separate Charter service | ❔ The agents page shows command folders per tool, and nothing on hooks or permissions | ✅ A review command records feedback and moves the work package on or back | 🟡 Creates branches and worktrees, merges and pushes; no pull request step on the pages read | 🟡 A local kanban board in 3.x; version 4 removed the hosted tracker flows |
| Agent OS | ❌ None in the README, the changelog or the workflow page | 🟡 Commands inject the relevant standards into the context; only the agent applies them | ❌ None in the README, changelog or update page; it installs only slash commands | ❌ None in the README or the workflow page, which stops at building and refining standards | ❌ None in the README or the workflow page | ❌ None in the README or the workflow page; the roadmap is a Markdown file |
| Conductor | ❌ None in the README; approvals and test runs are instructions in the skills | 🟡 The review prompt marks style guide breaches as high severity; the agent applies it | ❌ None in the README; the plugin holds skills and rules files | ✅ A review command checks code against the plan and guidelines, and runs the tests | 🟡 Commits track changes and reverts by track, phase or task; no pull requests in the README | ❌ None in the README; tracks are listed in a Markdown registry |
| AI Dev Tasks | ❌ No script or hook in the repository; the pause before sub-tasks is a prompt instruction | ❌ No project rules in the README or either prompt | ❌ None in the README; the repository holds only prompts, a README and a licence | ❌ No review by an agent in the README; the person reviews each change | 🟡 The task prompt adds a first task that creates a feature branch | ❌ None in the README; tasks stay in a Markdown file |
| Grok Build (formerly Cursor) | ✅ Hooks block an action by exit code 2 and can fail closed | ✅ Administrators pin settings that users cannot override; written rules are still read by the agent | ✅ Native settings, permissions and hooks, with Claude Code hooks also loaded | ✅ Bugbot reviews pull requests, and Agent Review checks local changes | ✅ The GitHub integration creates working branches, pull requests and review comments | ✅ The Linear integration starts cloud agents from issues and reports their status |
| Gemini CLI | ✅ Hooks can block a tool call by exit code or JSON decision | ✅ A policy engine denies tool calls, with an administrator tier above user rules | ✅ Native settings, policies and hooks at project, user and system level | 🔌 A separate GitHub Action reviews pull requests; the CLI lists no review command | 🟡 It can start in a new git worktree; no commit or pull request flow is documented | 🔌 A separate GitHub Action triages issues; no board feature in the docs |
| Antigravity CLI | ✅ Hooks can deny a tool call, though a hook that fails is ignored | ✅ Permission rules block actions, deny first; written rules are only read by the agent | ✅ Native permissions, settings and hooks, per workspace or for all projects | ✅ Swarm has a verifier agent that reviews diffs and runs tests | 🟡 The review pane commits and pushes branches; its page describes no pull requests | 🔌 MCP servers reach Linear, Notion and GitHub issues |
| Devin | ✅ Hooks you write can block a tool call or refuse a stop | ✅ Organisation deny and ask rules hold over project and user settings; written rules are only read | ✅ Native permissions, hooks, rules, skills and plugins | ✅ Devin Review reads pull requests and labels bugs by confidence | ✅ Prepares and opens pull requests, and can fix them after comments | ✅ First-party Jira and Linear integrations take assigned tickets |
| Factory | ✅ Hooks you write can block a tool call by exit code 2 | ✅ Permission rules and organisation policies are applied by the tool; AGENTS.md is only read | ✅ Native settings files, permission rules and hooks | ✅ `/review` returns findings ranked P0 to P3; a CI workflow reviews pull requests | ✅ Agents open pull requests, with auto-fix and optional auto-merge | ✅ First-party integrations; a Linear issue can be assigned to the agent |
| Jules | ❌ No hooks or gates in the docs index; waiting plans are approved by a timer | 🟡 The agent reads AGENTS.md; no mechanism that enforces it is documented | 🟡 Setup scripts and environment variables per repository; no hooks in the docs index | ✅ A critic agent reviews the work, and a second one reviews unattended plans | ✅ It pushes a branch, opens the pull request and answers its comments | 🟡 A label on a GitHub issue starts a task; Linear is reached through MCP |
| spec-workflow-mcp | ✅ Code checks the format of a tasks document and blocks its approval on errors | 🟡 Steering documents are guidance the agent reads; only the tasks format is checked | ❌ Only the MCP server entry is added; no hooks or permissions in the README or guides | ❌ People approve documents; no review of code in the README or workflow guide | ❌ The guide advises a branch per specification; the tool runs no git step | 🟡 Its own dashboard follows specifications and tasks; no tracker link was found |
| mattpocock/skills | ❌ No script, hook or exit code gate in the README | 🟡 A review subagent compares the diff with the repository's written standards | ❌ Setup writes instruction files only; the README mentions no hooks | ✅ Two parallel subagents review the diff against standards and against the spec | 🟡 Ticket branches merge into an integration branch, with an optional draft pull request | 🟡 Skills drive GitHub and GitLab issues by command line; Jira and Linear as prose |
| OpenCode | 🟡 Permission rules and policies block a tool call; a custom check needs a plugin | ✅ Policies refuse tool calls, and managed ones outrank project files; AGENTS.md is only read | ✅ Native layered settings and permission rules; hooks are written as plugins | 🔌 A GitHub Action reviews pull requests; the commands page shows review only as a custom example | 🔌 Through its GitHub Action, it works in a branch and submits a pull request | 🔌 The GitHub Action explains or fixes issues from a comment; no board feature in the docs |
| Pi | 🔌 An extension can block a tool call; the core ships no gate | 🟡 Context files are read by the agent; blocking takes an extension | 🟡 Native settings and lifecycle events, but no built-in permission system | 🔌 A community package adds a review command with a fixing loop | 🔌 A community package gives each feature a branch, and its gate opens the pull request | 🔌 Community package for Linear issues, projects and milestones |
| oh-my-openagent | ✅ Built-in hooks block tool calls, such as overwriting a file not yet read | ✅ Permissions deny commands per agent; written rules are injected by path | ✅ Native settings, agent permissions and built-in hooks that can be disabled | ✅ An independent reviewer checks each finished task, and a skill gates the result | ✅ Atomic commits by a git skill; options open and follow a pull request | ❌ No tracker or board in the README, features reference or orchestration guide |
| oh-my-claudecode | 🟡 A Stop hook keeps unfinished loops running; agents judge the quality | 🟡 A hook injects rules after tool calls for the agent to read | ✅ Registers its hook scripts and status line in Claude Code | ✅ Reviewer agents check each story's acceptance criteria, and the team loop fixes failures | 🟡 A git agent and a skill that assembles the pull request body | 🟡 Opens work sessions from GitHub issues and configured Jira projects; no board |
| Backpass | 🟡 Code checks its own proposed edits for quotes, sessions and size; it gates no other work | 🟡 It improves written instructions, which the agent still only reads | ❌ Edits instruction files and skills; no permissions or hooks in the README | ❌ It reviews agent instructions, not code | ❌ It writes files and leaves the person to read the diff; no commits or pull requests | ❌ No tracker or board in the README |

**Team and product**

![Score grid of the group Team and product, with 33 tools as rows and 4 criteria as columns, every cell of which the table below gives.](chart/grid-team.svg)

| Tool | Several people | Black-box QA | UI mock-ups and screenshots | Upgrades and overrides |
| --- | --- | --- | --- | --- |
| Harness-Scaffold | ✅ People and roles, claims, approvals by the people named and a verified assignee (`src/hscaffold/module/ticket/assignee/`, `src/hscaffold/module/ticket/approval/`); a start rule across machines (ships in 1.0.0, T6.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)) | 🟡 Fleet contracts, an isolated runner, verdicts by script, and bugs filed and replayed (`src/hscaffold/module/qa/`, `src/hscaffold/module/qa/verdict/`); the personas are played by agents. ([evidence](../manual/f08-qa-persona-fleet.md)) | 🟡 Screenshots per device and theme with their checks (`src/hscaffold/module/spec/screenshot/`), and the screens of a running app found; mock-ups of every screen state are drawn by agents (`src/hscaffold/module/spec/mockup/`), and screens drawn from code are proposals (ships in 1.0.0, T7.10). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md)) | ✅ A manifest with hashes, overrides, a drift check and a three-way merge at upgrade (`src/hscaffold/engine/managed/`, `src/hscaffold/module/lifecycle/upgrade/`); team-owned files are never rewritten and never drift (ships in 1.0.0, T9.38). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) |
| BMAD Method | ✅ Team and personal customisation, workspace layer | 🔌 TEA; `bmad-qa-generate-e2e-tests` retired (7.3) | 🟡 UX agent | ✅ Sparse overrides survive; setup moves them on renames |
| Spec Kit | 🟡 Shared `.specify/`, bundles | 🔌 A community extension checks acceptance criteria through a browser or the command line | 🔌 Community extensions generate wireframes for sign-off or read Figma designs | ✅ Refresh only untouched files, block on edits |
| OpenSpec | 🟡 Stores (beta) | 🔌 A community schema defines end-to-end test runbooks and records each run | ❌ None in the default schema, the skills page or the community list | 🟡 Asks before replacing edits (2.4.1) |
| GSD Core | 🟡 Project settings are committed and shared; no roles or claims found, and no team guide | 🟡 UAT | ✅ UI contract, Playwright or Chrome MCP | ✅ Local patches reapplied interactively |
| Kiro | ✅ Organisation sign-in | 🟡 Property tests | ❔ Unknown in the sources read on 2026-12-23. | ✅ Auto-update |
| Superpowers | ❌ No shared configuration, roles or claims in the README | ❌ No testing of the running product from its specification in the README or skill list | ✅ A bundled local web server shows mock-ups in the browser during brainstorming | ✅ Plugin updates |
| Ruflo | ❔ Unknown in the sources read on 2026-12-23. | 🔌 The browser plugin records and replays UI tests on a running site | 🔌 The browser plugin compares screenshots of two sessions; it draws no mock-ups | 🟡 Install manifest (v3.84) |
| Task Master | 🟡 Each person can have a tagged task list; shared briefs need the Hamster service | ❌ No testing of the running product in the README or command reference | ❌ No mock-ups or screenshots in the README or command reference | 🟡 The CLI updates itself and keeps user text in CLAUDE.md; no override layer found |
| Claude Code | 🟡 Managed settings | ❌ Browser checks verify its own changes; no testing from a product specification | ✅ The desktop app takes and checks screenshots of the running app after edits | ✅ Native installs update in the background; settings files, channels and version pins control it |
| Codex CLI | ✅ Administrators set managed policies, with overrides for users, groups or roles | 🔌 The Computer Use plugin clicks through a running application; the flows come from the prompt | 🔌 A use case makes mock-ups with image and design plugins; the browser is absent from the CLI | ✅ The CLI updates itself; user settings and override files live outside the install |
| GitHub Copilot | ✅ Enterprise settings hold over members' preferences, with a settings file for each team | ❌ The cloud agent can use web pages in its sandbox, but no testing from a specification is described | ✅ The cloud agent takes screenshots through a Playwright server that is on by default | ✅ A command updates the CLI; user, repository and path instructions are kept apart and combined |
| Tessl | ✅ Organisations and workspaces with separate roles for each member | ❌ No testing of the running product in the docs index; evals test skills | ❌ No mock-up or screenshot feature in the docs index or web changelog | 🟡 Updates by command; hand-edited MCP entries and hooks stay, edits to plugin files not covered |
| Everything Claude Code (ECC) | 🟡 Epic issues can be claimed and team memories committed; no organisation level or roles | 🔌 A skill tests a staging site in a browser, through a separate browser MCP server | 🔌 A skill compares screenshots at three widths with baselines, through a browser MCP server | 🟡 The installer keeps user-owned skill folders with a warning; no override layer described |
| SuperClaude | ❌ No team configuration, roles or claims in the README or install guide | 🔌 The test command runs end-to-end tests through the Playwright MCP server | 🔌 The Magic MCP server generates UI components; no screenshot check in the guide | 🟡 Upgrades through pip and an update command; the guide does not say edits are kept |
| PRPs (Wirasm/prp) | ❌ No team configuration, roles or claims in the README | ❌ No testing of the running product from its specification in the README | 🟡 Plans may hold a before and after diagram of the user flow; no screenshots | 🟡 The plugin updates centrally; no way to override a skill is described |
| Spec Kitty | 🟡 Work packages separate developers' work; no roles or organisation level on the pages read | ❔ Not on the README or command pages read; the documentation is too large to conclude | ❔ Not on the README or command pages read; the documentation is too large to conclude | 🟡 An upgrade command migrates projects and may be re-run; nothing read on users' edits |
| Agent OS | 🟡 Teams share standards through the repository or a synced profile; no roles or claims | ❌ None in the README, the changelog or the workflow page | ❌ None produced or checked; it only stores mock-ups that the person supplies | 🟡 A commands-only update leaves standards alone; customised commands must be merged by hand |
| Conductor | 🟡 Shared project files hold the team's preferences; no roles or claims in the README | ❌ None in the README; the person tests the product by hand | ❌ None in the README | ❔ The README covers installation and removal, and says nothing about updates |
| AI Dev Tasks | ❌ None in the README or the repository's file list | ❌ None in the README; the task prompt only speaks of unit tests | ❌ None produced; the PRD prompt only links to mock-ups that exist | ❌ No update mechanism in the README; users edit their copy of the prompts |
| Grok Build (formerly Cursor) | ✅ Team rules that administrators can make mandatory, and single sign-on for teams | ❌ The browser tool tests pages on request, but not from a specification | ✅ The browser tool captures screenshots for visual regression tests; designers can build prototypes | ✅ The CLI updates itself, and configuration merges from five layers |
| Gemini CLI | 🟡 Administrators manage a system settings file; no team roles or claims described | ❌ A browser subagent automates web pages, but not from a specification | 🟡 The browser subagent can analyse screenshots; off by default and needs a visual model | ✅ Automatic updates are on by default, and workspace settings override user settings |
| Antigravity CLI | ✅ Team seats, and organisation policies set in an admin console | 🟡 An auditor agent runs an end-to-end pass on teamwork projects; no separate product testing | ✅ The browser subagent takes screenshots, and walkthroughs embed them as evidence | ✅ The CLI updates itself in the background; workspace and personal files stay separate |
| Devin | ✅ Organisations, custom roles and groups, with settings held at enterprise level | 🟡 Clicks through the running application, from a test plan drawn from the diff, not a specification | ✅ Takes screenshots and recordings, and compares the screen with the expected behaviour | ✅ The CLI updates itself; a local file holds overrides of the project settings |
| Factory | ✅ Settings at organisation, folder, project and user level; plugins shared by a team | 🟡 Tests the running application like a user, with flows chosen from the diff, not a specification | ✅ Automated QA attaches screenshots of the application to its report | ✅ The standalone CLI updates itself; local settings files merge over the shared ones |
| Jules | ❌ No team, role or organisation feature in the docs index or FAQ | ❌ It can render a web page to check its own work, but not from a specification | ✅ It renders the web app on request and returns a screenshot | ❌ Hosted service: the docs index describes no upgrades or override layers for users |
| spec-workflow-mcp | 🟡 A shared dashboard address for reviews; no built-in user accounts | ❌ The guide only recommends test types; nothing tests the running product | ❌ None in the README or the user and workflow guides | ✅ Templates in a user folder replace the defaults and survive updates |
| mattpocock/skills | 🟡 Sessions claim tickets by assignment; no organisation level or roles | ❌ No testing of the running product in the README's skill list | 🟡 Prototype skill builds several UI variations; no screenshot checks | 🟡 Plugins update themselves; edited copies are updated by hand |
| OpenCode | ✅ Company sign-in and managed configuration that users and projects cannot change | ❌ A desktop browser tool exists, but the docs describe no testing from a specification | 🟡 The agent can take screenshots and generate images; the browser needs the desktop app | ✅ A command upgrades it, and layered settings files keep values that do not conflict |
| Pi | 🟡 Project settings can declare packages; no organisation level or roles | 🔌 A community package tests a running target against sourced acceptance criteria | 🔌 A community package takes browser screenshots of a page for the model | ✅ Settings and prompts live outside the install; project files override personal ones |
| oh-my-openagent | 🟡 A project configuration file can be shared; no organisation level or claims | 🟡 Agents run the plan's QA scenarios on the product, beside code checks | ✅ Browser and visual QA skills take screenshots and check rendered pages | ✅ An update command; user and project files override the defaults by layer |
| oh-my-claudecode | 🟡 Project skills can be committed for the team; no organisation level | 🟡 A tester agent exercises a command line interactively; not tied to a specification | 🟡 A skill has the agent compare screenshots with a reference | 🟡 Setup overwrites the user's CLAUDE.md by default; a preserve mode is optional |
| Backpass | ❌ Joins one person's machines over SSH; the README sets team pooling aside | ❌ No product testing in the README | ❌ It has a page to review edits; no mock-ups or screenshots | 🟡 Refuses to overwrite a skill changed since its proposal; no upgrade process is described |

**Operations**

![Score grid of the group Operations, with 33 tools as rows and 4 criteria as columns, every cell of which the table below gives.](chart/grid-operations.svg)

| Tool | Progress and cost observability | Documentation | Learning curve and process weight | Lock-in |
| --- | --- | --- | --- | --- |
| Harness-Scaffold | ✅ A report every two minutes with each agent's state and turns (`src/hscaffold/module/ticket/progress/`), and tokens per agent kind and model; the cost from the catalogue's prices (ships in 1.0.0, T5.25), once the prices are catalogued. ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ✅ Technical documentation and guides to write a pack or an adapter (`docs/technical/`); the user manual, this site and the README, published at each release (ships in 1.0.0, T9.08, T9.10, T9.11). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)) | 🟡 Heavy by default; a `quick` workflow pack for a small ticket keeps the plan approval and the code review (ships in 1.0.0, T5.18). ([evidence](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)) | ➖ Low to medium: Markdown files, each tool's own files, Apache-2.0 and an uninstall; the engine, `harness.yaml` and the packs' schema are what a team keeps. ([evidence](../technical/architecture.md)) |
| BMAD Method | 🟡 Through `bmad-eval` and Loop | ✅ A full documentation site: start, scenarios, planning, building, customising and reference pages | ✅ Effort levels, routing by blast radius | ➖ Low |
| Spec Kit | 🔌 Community | ✅ Cheat sheet, environment reference | ➖ Medium; `lean` preset | ➖ Low |
| OpenSpec | 🟡 `openspec view` shows task progress per change; the pages read show no tokens or cost | 🟡 Several docs-lab pages are skeletons | ✅ Light; `propose` or `ff` | ➖ Low |
| GSD Core | 🟡 Session report with an estimate | ✅ Tutorials, how-to guides, reference and explanation pages behind one index | ➖ Heavy surface; `/gsd-quick` | ➖ Low |
| Kiro | 🟡 Credits, no tokens | ✅ A full site: IDE, CLI, web, specs, enterprise, security, reference and migration guides | ➖ Medium; Quick Spec | ➖ Medium to high |
| Superpowers | 🟡 Maintainer tool | 🟡 A README, release notes and a few pages per harness; no complete site | ✅ Light; short path (7.1) | ➖ Very low |
| Ruflo | ✅ Cost tracker | 🟡 A README, a status page and one long user guide; no complete site found | ➖ Heavy | ➖ Medium; `eject` exists |
| Task Master | 🟡 Task status is tracked; the research command shows tokens and estimated cost | ✅ A documentation site covers set-up, commands, task structure and the TDD workflow | ✅ Light | ➖ Low to medium |
| Claude Code | ✅ `/usage`, OTel cost per request | ✅ A complete documentation site with an index covering every feature area | ✅ None added | ➖ The vendor |
| Codex CLI | 🟡 Commands show session and account tokens; no cost per run was seen | ✅ Complete site with guides, command reference, use cases and a changelog | ✅ Light: one install command, then chat; plan mode is optional | ➖ Low to medium: open source with plain AGENTS.md files, while cloud tasks are hosted by OpenAI |
| GitHub Copilot | ✅ A usage command shows tokens per model, with credits on token-based billing accounts | ✅ Complete site with concepts, how-to guides, tutorials and reference pages | ➖ Medium; quick to start in a chat, with many surfaces and settings to learn | ➖ Medium to high: proprietary and hosted, though instructions and hooks are files in the repository |
| Tessl | ✅ Runs have a status and transcript; usage is split into platform charges and token costs | ✅ A documentation site with tutorials, reference, administration, support and changelogs | ➖ Medium; account, CLI, plugins, evals and loops to learn, one job at a time | ➖ Medium; skills are portable Markdown, but loops, reviews and evals need its cloud |
| Everything Claude Code (ECC) | ✅ Commands report local cost and token use, and the state of running loops | 🟡 A long README and Markdown guides in the repository; no documentation site found | ➖ Heavy; version 2.2.3 lists 68 agents, 293 skills and 94 commands | ➖ Low; MIT Markdown files and scripts, with an uninstall command |
| SuperClaude | 🟡 Task mode keeps progress across sessions by prompt; no token or cost report | 🟡 User, reference and developer guides in the repository; the project website was not read | ➖ Medium; 30 commands, 20 agents and 7 modes to choose from | ➖ Low; MIT Markdown files in the Claude Code folder, with an uninstall command |
| PRPs (Wirasm/prp) | 🟡 The loop writes its progress to a state file; no token or cost figures | 🟡 A README and the skill files; no documentation site found | ➖ Medium; PRD, plan, implement and review skills, or one loop command | ➖ Very low; MIT prompts, with Markdown artefacts in a folder in the home directory |
| Spec Kitty | 🟡 A local dashboard shows work packages by lane; no tokens or cost on the page | ✅ A site with tutorials, guides, reference and explanations; its pages lag behind the releases | ➖ Heavy; seven steps from specification to merge | ➖ Low; specifications, plans and tasks stay as files in the repository |
| Agent OS | ❌ None in the README, the changelog or the workflow page | 🟡 A site with a page per command, but installation steps sit behind an email form | ✅ Light: a few commands added to the usual way of working | ➖ Very low; standards and specifications are Markdown files in the project |
| Conductor | 🟡 A status command reads the track files; no count of tokens or cost | 🟡 A README and Google blog posts; no documentation site was found | ➖ Medium; setup, then a specification, a plan and a review per track | ➖ Low; its context, specifications and plans are Markdown files in the repository |
| AI Dev Tasks | 🟡 The agent ticks off sub-tasks in the Markdown list; no tokens or cost | 🟡 One README and the two prompts, with no documentation site | ✅ Light: copy two files, then write a PRD, a task list and the code | ➖ Very low; the PRD and the tasks are plain Markdown files in the project |
| Grok Build (formerly Cursor) | 🟡 A dashboard shows agent states and a command shows credits; no cost per run seen | ✅ Complete site with guides, learning pages, reference and troubleshooting | ➖ Medium; plain chat to start, with many surfaces and settings to learn | ➖ Medium: rules and skills are files, while Bugbot, cloud agents and team rules are hosted |
| Gemini CLI | 🟡 Session statistics and OpenTelemetry count tokens; the telemetry page shows no cost | ✅ Complete site with tutorials, feature pages, reference and changelog | ✅ Light: one npm command, then chat; plan mode is on by default | ➖ Low to medium: open source with plain context files, but built around Gemini models |
| Antigravity CLI | 🟡 Quota, credits and token counts are shown; no money cost per run seen | ✅ Complete site with CLI, features, learning, SDK, business and migration sections | ➖ Medium; quick to install, with many commands and several multi-agent modes | ➖ Medium: rules and skills are files in the repository, while the agent is a Google service |
| Devin | ✅ Session statistics show credits, compute units and tokens; progress streams into the session | ✅ Complete site with guides, reference, use cases and release notes | ➖ Medium; quick first session, large surface of cloud, desktop and CLI | ➖ Medium to high; hosted sessions and playbooks, though the code stays yours |
| Factory | ✅ `/cost`, a live token indicator, and tasks updated as agents report | ✅ Complete site with guides, CLI and API reference, and a changelog | ➖ Medium; quick CLI start, large surface of automations and controls | ➖ Medium; proprietary and hosted, though settings, droids and plans are files in the repository |
| Jules | 🟡 An activity feed shows completed steps; no token or cost display seen | ✅ Complete site with guides, API and CLI reference, FAQ and changelog | ✅ Light: connect GitHub, choose a repository and write a prompt | ➖ Medium: code stays in GitHub, but sessions and settings must be exported before shutdown |
| spec-workflow-mcp | 🟡 Live progress bars per specification; no tokens or cost | 🟡 A README and eight Markdown guides, without a documentation site | ➖ Medium; one npx line, then three documents to approve in turn | ➖ Low; specifications and logs stay as Markdown files in the project |
| mattpocock/skills | ❌ No progress or cost report in the README | 🟡 README and one page per skill; no documentation site in the README | ✅ Light; skills are used one at a time after one setup | ➖ Very low; skills are editable files, and specs live in the tracker |
| OpenCode | ✅ A statistics command shows cost and tokens; a setting shows tokens per turn | ✅ Complete site with configuration, command line, plugin and enterprise guides, and a changelog | ✅ Light: one install command, a provider to connect, then chat | ➖ Low: MIT, any model provider, and project guidance in a plain AGENTS.md file |
| Pi | ✅ The footer shows usage and cost; a session command gives totals | ✅ Complete docs: quick start, guides, and references for settings, CLI and SDK | ✅ Light; minimal core that leaves out subagents and plan mode | ➖ Low; MIT, sessions export to HTML or JSONL, extensions are Pi's own |
| oh-my-openagent | 🟡 The engine's footer shows cost and context; goal token counts are unused | ✅ Docs site with installation, orchestration, CLI, configuration and features | ➖ Medium; one keyword starts it, with many agents, skills and settings behind | ➖ Medium; plans are Markdown, but the licence limits use and the configuration is its own |
| oh-my-claudecode | ✅ The status line shows running work, with optional token totals | ✅ Docs site with guides, agent catalogue, CLI and configuration, plus a long reference | ➖ Medium; starts without configuration, but has many modes, agents and skills | ➖ Low to medium; MIT and Markdown files, but built around Claude Code |
| Backpass | 🟡 Live view of its own runs and token size of edits; no money cost | 🟡 A detailed README and a contributor guide; no documentation site found | ✅ Light; one command analyses, a second applies the edits you accept | ➖ Very low; its results are ordinary instruction files and skills |

**Measured by the head-to-head**

| Tool | Tokens used | Elapsed time | Minutes of the person | Defects found after the merge | Ambiguities found |
| --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | pending | pending | pending | pending | pending |
| BMAD Method | pending | pending | pending | pending | pending |
| Spec Kit | ❔ | ❔ | ❔ | ❔ | ❔ |
| OpenSpec | pending | pending | pending | pending | pending |
| GSD Core | ❔ | ❔ | ❔ | ❔ | ❔ |
| Kiro | ❔ | ❔ | ❔ | ❔ | ❔ |
| Superpowers | ❔ | ❔ | ❔ | ❔ | ❔ |
| Ruflo | ❔ | ❔ | ❔ | ❔ | ❔ |
| Task Master | ❔ | ❔ | ❔ | ❔ | ❔ |
| Claude Code | ❔ | ❔ | ❔ | ❔ | ❔ |
| Codex CLI | ❔ | ❔ | ❔ | ❔ | ❔ |
| GitHub Copilot | ❔ | ❔ | ❔ | ❔ | ❔ |
| Tessl | ❔ | ❔ | ❔ | ❔ | ❔ |
| Everything Claude Code (ECC) | ❔ | ❔ | ❔ | ❔ | ❔ |
| SuperClaude | ❔ | ❔ | ❔ | ❔ | ❔ |
| PRPs (Wirasm/prp) | ❔ | ❔ | ❔ | ❔ | ❔ |
| Spec Kitty | ❔ | ❔ | ❔ | ❔ | ❔ |
| Agent OS | ❔ | ❔ | ❔ | ❔ | ❔ |
| Conductor | ❔ | ❔ | ❔ | ❔ | ❔ |
| AI Dev Tasks | ❔ | ❔ | ❔ | ❔ | ❔ |
| Grok Build (formerly Cursor) | ❔ | ❔ | ❔ | ❔ | ❔ |
| Gemini CLI | ❔ | ❔ | ❔ | ❔ | ❔ |
| Antigravity CLI | ❔ | ❔ | ❔ | ❔ | ❔ |
| Devin | ❔ | ❔ | ❔ | ❔ | ❔ |
| Factory | ❔ | ❔ | ❔ | ❔ | ❔ |
| Jules | ❔ | ❔ | ❔ | ❔ | ❔ |
| spec-workflow-mcp | ❔ | ❔ | ❔ | ❔ | ❔ |
| mattpocock/skills | ❔ | ❔ | ❔ | ❔ | ❔ |
| OpenCode | ❔ | ❔ | ❔ | ❔ | ❔ |
| Pi | ❔ | ❔ | ❔ | ❔ | ❔ |
| oh-my-openagent | ❔ | ❔ | ❔ | ❔ | ❔ |
| oh-my-claudecode | ❔ | ❔ | ❔ | ❔ | ❔ |
| Backpass | ❔ | ❔ | ❔ | ❔ | ❔ |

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
| Spec Kit | 1 | 0 | 4 | 0 | 5 of 5 |
| Spec Kitty | 1 | 0 | 3 | 0 | 4 of 5 |
| oh-my-claudecode | 1 | 0 | 2 | 2 | 5 of 5 |
| Pi | 0 | 3 | 0 | 2 | 5 of 5 |
| Ruflo | 0 | 1 | 3 | 1 | 5 of 5 |
| Tessl | 0 | 1 | 2 | 2 | 5 of 5 |
| mattpocock/skills | 0 | 0 | 5 | 0 | 5 of 5 |
| Task Master | 0 | 0 | 4 | 1 | 5 of 5 |
| Everything Claude Code (ECC) | 0 | 0 | 4 | 1 | 5 of 5 |
| SuperClaude | 0 | 0 | 3 | 2 | 5 of 5 |
| PRPs (Wirasm/prp) | 0 | 0 | 3 | 2 | 5 of 5 |
| Conductor | 0 | 0 | 3 | 2 | 5 of 5 |
| spec-workflow-mcp | 0 | 0 | 3 | 2 | 5 of 5 |
| Superpowers | 0 | 0 | 2 | 3 | 5 of 5 |
| AI Dev Tasks | 0 | 0 | 2 | 3 | 5 of 5 |
| Grok Build (formerly Cursor) | 0 | 0 | 2 | 3 | 5 of 5 |
| Antigravity CLI | 0 | 0 | 2 | 3 | 5 of 5 |
| Claude Code | 0 | 0 | 1 | 4 | 5 of 5 |
| Codex CLI | 0 | 0 | 1 | 4 | 5 of 5 |
| GitHub Copilot | 0 | 0 | 1 | 4 | 5 of 5 |
| Agent OS | 0 | 0 | 1 | 4 | 5 of 5 |
| Gemini CLI | 0 | 0 | 1 | 4 | 5 of 5 |
| Devin | 0 | 0 | 1 | 4 | 5 of 5 |
| Factory | 0 | 0 | 1 | 4 | 5 of 5 |
| Jules | 0 | 0 | 1 | 4 | 5 of 5 |
| oh-my-openagent | 0 | 0 | 1 | 4 | 5 of 5 |
| OpenCode | 0 | 0 | 0 | 5 | 5 of 5 |
| Backpass | 0 | 0 | 0 | 5 | 5 of 5 |

**Ambiguity, wording and scale**

![Score grid of the group Ambiguity, wording and scale, with 33 tools as rows and 5 criteria as columns, every cell of which the table below gives.](chart/grid-ambiguity.svg)

| Tool | Finding and resolving ambiguity | Wording and vocabulary | Modelling complex business logic | Scale of the specification corpus | Traceability and change |
| --- | --- | --- | --- | --- | --- |
| Harness-Scaffold | ✅ Clarification questions in place of refusals, with vague words and missing measures found by script (`src/hscaffold/module/spec/clarification/`); a finding asks and never blocks a change. ([evidence](../manual/f04-specifications.md)) | ✅ Wording rules (SHALL or MUST, a scenario, no TBD, a length and a vague-word list), with a glossary and terminology drift (`src/hscaffold/module/spec/wording/`, `src/hscaffold/module/spec/glossary/`). ([evidence](../manual/f04-specifications.md)) | 🟡 Rule pages with examples and exceptions, and entity lifecycles under a gate (`src/hscaffold/module/spec/`); the edge and prohibition probes come from the facilitated interview, drafted by agents. ([evidence](../manual/f11-requirements-interview.md)) | 🟡 One item per page, a byte budget, a whole-tree check, and a contradiction search across the corpus from the ID graph (`src/hscaffold/module/spec/contradiction/`); an agent confirms each candidate pair. ([evidence](../manual/f04-specifications.md)) | ✅ Code-to-specification gate, `hscaffold spec impact`, deltas and `covers` (`src/hscaffold/module/spec/impact/`, `src/hscaffold/module/spec/change/`). ([evidence](../manual/f04-specifications.md)) |
| BMAD Method | 🟡 Prompts. | 🟡 Stories and PRDs use EARS clauses; no documented check of the wording and no glossary | 🟡 EARS (read in v7.2). | ✅ Sharding. | ✅ `covers`, drift, trace to review (read in v7.2). |
| Spec Kit | ✅ Markers, `clarify`, `analyze` (prompts). | 🟡 A checklist asks for testable, unambiguous requirements; no keyword syntax or glossary in the pages read | 🟡 The agent identifies edge cases by prompt; no rule or state model in the pages read | 🟡 One feature. | 🟡 `analyze` and `converge` report gaps by prompt; no core command updates plan and tasks after a change |
| OpenSpec | 🟡 The `explore` prompt questions the person before a proposal; no gate on unclear requirements | ✅ SHALL or MUST for requirements; strict validation fails scenarios without WHEN and THEN steps | 🟡 Scenarios should cover edge cases, by guidance only; no rule or state model | ✅ Living specs split by domain, updated from each change at archive; no search documented | ✅ Deltas. |
| GSD Core | ✅ Ambiguity gate. | 🟡 The specification template bars vague requirements, by prompt; no keyword syntax or glossary | ✅ Probes. | 🟡 Each milestone archives its roadmap and requirements to keep files small; no living specification | ✅ Coverage gate. |
| Kiro | ✅ Solver. | ✅ EARS. | ✅ Extracts properties from EARS requirements and tests them with random and boundary inputs | 🟡 One feature. | 🟡 Properties link to requirements and tasks; the person starts the task sync after a change |
| Superpowers | 🟡 The agent asks when an answer would change the build; no markers or gate | ❌ No rules on requirement wording, such as EARS or a glossary, in the design or plan skills | 🟡 TDD. | ❌ One dated design file per topic; no index, search or living specification | ❌ Plans are checked against the specification once; the skill covers no later change |
| Ruflo | ❌ No questions, markers or ambiguity gate in the README, user guide or SPARC plugin | 🟡 The specification agent asks for a definitions section and measurable terms, by prompt only | 🔌 The domain-driven design plugin scaffolds aggregates with invariants and events | 🟡 Its plugin indexes and searches decision records, not requirements | 🟡 An agent checks code changes against decision records; no requirement impact analysis |
| Task Master | ❌ A method page advises splitting vague features; no command finds or resolves them | 🟡 The RPG template asks for explicit dependencies and specific names, by guidance only | 🟡 The RPG template asks for inputs, outputs and behaviour of each feature | 🟡 Tagged lists separate work streams; PRDs themselves are plain files, not indexed | 🟡 A command rewrites later tasks after a change the person describes; no drift detection |
| Claude Code | 🟡 On request it interviews the person until a specification is clear; no gate | ❌ No requirement wording rules in the docs index or best practices | ❌ No modelling of business rules in the docs index or best practices | ❌ Scoped loading serves instructions and skills; no feature manages a set of specifications | ❌ No link from a changed specification to its dependants in the docs index |
| Codex CLI | 🟡 Plan mode asks questions; no marker or gate checks that open points are closed | ❌ No rules on requirement wording in the docs index or the best practices guide | ❌ No business rule, edge case or state modelling in the docs index | ❌ No specification corpus to organise or search in the docs index | ❌ Nothing in the docs index follows a changed specification to its dependents |
| GitHub Copilot | 🟡 Plans list open questions for the user to answer; no gate checks that they are closed | ❌ No rules on requirement wording in the how-to index or the plan mode page | ❌ No business rule, edge case or state modelling in the how-to index | ❌ No specification corpus to organise or search in the how-to index | ❌ Nothing in the how-to index follows a changed specification to its dependents |
| Tessl | 🟡 The plugin has the agent interview the stakeholder and wait for confirmed specs; no marker or gate | ❌ No wording rules for requirements in the docs index or the plugin's spec format | 🟡 The plugin's style guide only asks that specs describe edge cases and constraints | ❌ No sharding, search or limits for specifications in the docs index or spec format | 🔌 The plugin's review skill finds specs by changed files and adds undocumented behaviour to them |
| Everything Claude Code (ECC) | 🟡 A skill asks the agent to mark unresolved questions; no gate checks that they are cleared | 🟡 One skill bars vague words in acceptance criteria unless observable evidence is defined | 🟡 A capability skill lists business rules, invariants, states and transitions, by prompt | ❌ No sharding, search or limits for specifications in the README or command reference | 🟡 Implementation reports record deviations from the plan; nothing finds what depends on a changed specification |
| SuperClaude | 🟡 Brainstorming asks questions and the panel lists unclear requirements; nothing checks they are resolved | 🟡 The panel suggests measurable criteria and Given/When/Then wording, by prompt | 🟡 The panel asks for examples of behaviour as scenarios; no state or rule models | ❌ No sharding, search or limits for specifications in the README or command guide | ❌ No change tracking for specifications in the README or the command guide |
| PRPs (Wirasm/prp) | 🟡 Prompts ask about open uncertainties; no check that each one is resolved | ❌ No wording rules for requirements in the README or the plan and PRD skills | 🟡 A skill draws state diagrams for lifecycle rules beside a plan; no decision tables | ❌ No sharding, search or limits for specifications in the README | 🟡 Reports record deviations from the plan and the PRD tracks status; no check of dependants |
| Spec Kitty | ✅ Clarifications are recorded in the specification, and the accept gate refuses leftover markers | 🟡 A generated checklist has an agent judge clarity; no sentence syntax on the pages read | ❔ Not on the README or command pages read; the documentation is too large to conclude | 🟡 One folder per feature; no search or merged specifications on the pages read | 🟡 A gate reports stale requirement references, and an agent analyses coverage; nothing updates dependants |
| Agent OS | 🟡 Questions before planning clarify scope; no markers and no gate | ❌ Its wording advice covers coding standards; the specification page has none for requirements | ❌ None in the README or the page on shaping specifications | ❌ Dated specification folders without an index; the index file covers standards only | ❌ None in the README, the changelog or the page on shaping specifications |
| Conductor | 🟡 The agent keeps asking until the person says the information is enough; no markers | ❌ None in the README or in the skill that writes specifications | ❌ None in the README or in the skill that writes specifications | 🟡 One folder per track, a registry and an archive; no search or merged specifications | 🟡 The agent updates product documents after a track, once the person agrees |
| AI Dev Tasks | 🟡 The prompt asks about critical gaps, then lists what stays open; nothing checks it | 🟡 The prompt asks for explicit, unambiguous requirements without jargon; no syntax or glossary | ❌ None in the PRD prompt, which does not mention edge cases or states | ❌ One PRD file per feature; no index or search in the README or prompts | ❌ None in the README or the PRD prompt |
| Grok Build (formerly Cursor) | 🟡 The agent may ask questions while planning; no marker or gate checks that ambiguity is gone | ❌ No rules on requirement wording in the docs index or plan mode pages | ❌ No business rule or state modelling in the docs index | ❌ No specification corpus; plans are single files, saved in the home directory by default | 🟡 The agent compares documentation with the code when prompted; no requirement links |
| Gemini CLI | ❌ No ambiguity check, marker or gate in the plan mode page or docs index | ❌ No rules on requirement wording in the docs index or plan mode page | ❌ No business rule or state modelling in the docs index | ❌ No specification corpus; plans go to a temporary folder by default | 🟡 The Conductor extension updates its project context files when a track completes, by prompt |
| Antigravity CLI | 🟡 The interview goes through open design decisions, led by the agent without a check | ❌ No rules on requirement wording in the docs index, plan or teamwork pages | ❌ No business rule or state modelling in the docs index, plan or teamwork pages | ❌ No specification corpus features in the docs index, plan or teamwork pages | 🟡 The Conductor plugin updates its context and plan files as work completes, by prompt |
| Devin | 🟡 Asks questions during planning; no markers and no gate on open points | ❌ No rules on requirement wording and no glossary in the docs index | ❌ No decision tables, properties or edge case probes in the docs index | ❌ No specification corpus to manage; the wiki describes code | ❌ No link between a changed requirement and its dependents in the docs index |
| Factory | 🟡 Asks questions while planning, then waits for approval; no markers for open points | ❌ No wording rules or glossary in the Spec Mode page or a docs search | ❌ No decision tables, properties or edge case probes in the planning pages | ❌ Saves dated plan files; nothing to organise or search a large set | ❌ The wiki follows code changes; nothing follows a changed specification |
| Jules | 🟡 The agent asks and the person answers in chat; plans can also approve themselves | ❌ No rules on requirement wording in the docs index or planning page | ❌ No business rule or state modelling in the docs index | ❌ No specification corpus in the docs index | ❌ No link from specifications to dependent work in the docs index |
| spec-workflow-mcp | ❌ Reviewers can ask for revisions; nothing finds or tracks open questions | 🟡 The template gives WHEN and SHALL criteria; no documented check of the wording | 🟡 Conditional acceptance criteria and error scenarios in templates; no rules or state model | 🟡 Finished specifications can be archived; the guide advises splitting large ones | ❌ The guide says to ask for an update; dependents are not found |
| mattpocock/skills | 🟡 Interview questions resolve each decision; no check confirms that none is left | 🟡 A project glossary sets the terms that specs must use, by instruction only | 🟡 Throwaway prototypes let a person try business logic and state | 🟡 Wayfinder splits large work into decision tickets indexed by one map | 🟡 Review finds missing or unrequested behaviour; spec changes are not propagated |
| OpenCode | ❌ A question tool exists, but no page describes an ambiguity check, marker or gate | ❌ No rules on requirement wording in the docs index | ❌ No business rule, edge case or state modelling in the docs index | ❌ No specification corpus to organise or search in the docs index | ❌ Nothing in the docs index follows a changed specification to its dependents |
| Pi | 🔌 A community package asks about ambiguities and writes the answers into the spec | ❌ No rules on requirement wording in the README or the docs index | ❌ No business rule modelling in the README or the docs index | 🔌 A community package brings OpenSpec's main specs, updated from each change | 🔌 A community package applies OpenSpec change deltas to the main specs |
| oh-my-openagent | 🟡 Planner asks owner decisions, but adopts announced defaults when the intent is unclear | ❌ No requirement wording rules in the orchestration guide or features reference | ❌ No business rule modelling in the orchestration guide or features reference | ❌ One plan file per piece of work; no specification corpus in the guide | ❌ No propagation of specification changes in the orchestration guide or features reference |
| oh-my-claudecode | ✅ Asks questions until the agent's ambiguity score falls below a threshold | ❌ No requirement wording rules or glossary in the README or the reference | 🟡 The analyst agent's prompt lists edge cases; no rules or state model | ❌ One spec file per interview; the reference has no specification corpus | 🟡 Changed acceptance criteria are recorded in a ledger; dependents are not updated |
| Backpass | ❌ No search for unclear requirements in the README | ❌ No rules on requirement wording in the README | ❌ No business rules or state models in the README | ❌ It caps the size of instruction files; it keeps no specifications | ❌ Edits are tied to past sessions, not to specification changes |

<!-- /benchmark:ambiguity -->

What the roadmap still holds, after the first release, is listed below.

<!-- benchmark:coming-next -->

| Capability | Roadmap ticket |
| --- | --- |
| The engine runs a real ticket of the source project end to end, timed against the bootstrap harness | T10.05 |
| The source project's harness replaced by the engine, with its redundant code removed | T10.03 |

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

Made by GitHub. Version read: CLI 1.0.129 (2026-12-18, npm); changelog to 2026-12-21.

The AI coding agent of GitHub, with custom agents, skills, plugins, enterprise policies, third-party agents and memory.

- [https://registry.npmjs.org/@github/copilot](https://registry.npmjs.org/@github/copilot), read 2026-12-30 (vendor)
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

Read in: [https://registry.npmjs.org/@github/copilot](https://registry.npmjs.org/@github/copilot), read 2026-12-30 (vendor); [https://blog.github.com/changelog/?label=copilot](https://blog.github.com/changelog/?label=copilot), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents](https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/about-plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins), read 2026-12-23 (vendor); [https://docs.github.com/en/copilot/concepts/agents/copilot-memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory), read 2026-12-23 (vendor).

### Tessl

Made by Tessl. Version read: CLI 0.131.0 (2026-12-22, npm).

A registry of plugins of skills, rules, hooks and MCP servers, with evals, learning loops and install policies.

- [https://docs.tessl.io/automations/overview.md](https://docs.tessl.io/automations/overview.md), read 2026-12-30 (vendor)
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

- Its cloud loops can turn a ticket into a pull request, one job at a time; it plans no graph of tasks.
- The learning loops propose changes; a person accepts them.
- Its CLI is commercial, and its CLI repository is stale.

**When to choose it.** A team wants to evaluate and distribute skills with a security review and install policies, and runs the work with another tool.

Read in: [https://docs.tessl.io/automations/overview.md](https://docs.tessl.io/automations/overview.md), read 2026-12-30 (vendor); [https://registry.npmjs.org/@tessl/cli](https://registry.npmjs.org/@tessl/cli), read 2026-12-23 (vendor); [https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md](https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md), read 2026-12-23 (vendor); [https://docs.tessl.io/automations/learn-from-past-work.md](https://docs.tessl.io/automations/learn-from-past-work.md), read 2026-12-23 (vendor); [https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md](https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md), read 2026-12-23 (vendor).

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
- Its hooks block a tool call, and its commands write a PRD and a plan, but nothing links a specification to the code.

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

- [https://github.com/open-kitty/spec-kitty/blob/main/README.md](https://github.com/open-kitty/spec-kitty/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor)

**What it is.** A Python CLI after Spec Kit, with work-package lanes, worktrees, and review, accept and consolidate commands. Version 3.2.7; release candidate 4.0.0rc9.

**Strengths.**

- Mission definitions pinned by SHA-256.
- Retrospectives per mission, read by people.
- The 3.x line had an organisation doctrine layer and overrides.

**Gaps.**

- The main branch for 4.0 has no override tier, drops the hosted tracker flows and moves from MIT to EUPL-1.2.
- In transition: its layers change with the 4.0 release.

**When to choose it.** A team on Spec Kitty 3.x with work-package lanes and worktrees, or one that will follow its 4.0 release.

Read in: [https://github.com/open-kitty/spec-kitty/blob/main/README.md](https://github.com/open-kitty/spec-kitty/blob/main/README.md), read 2026-12-30 (vendor); [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor); [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor).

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

Made by Grok Build (documented at docs.grok.com). Version read: CLI 2.0.31 (2026-12-29), Desktop 3.36 (2026-12-23).

A commercial coding agent with rules, team rules, skills, subagents, hooks that can fail closed, workflows and Bugbot review.

- [https://raw.githubusercontent.com/xai-org/grok-build/main/README.md](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), read 2026-12-30 (vendor)
- [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor)

**What it is.** A commercial coding agent with rules, team rules, skills, subagents, hooks, JavaScript workflows and Bugbot review, formerly Cursor. CLI 2.0.31, Desktop 3.36.

**Strengths.**

- Team rules that cannot be disabled, and /etc/grok/requirements.toml pins that fail closed.
- It reads CLAUDE.md, .claude/rules/ and Claude Code's hooks, so a team's files work there as they are.

**Gaps.**

- The terminal agent is open source under Apache 2.0, but the desktop app, the cloud agents and the team rules are commercial; no learning or evaluation was found.

**When to choose it.** A team wants team rules and fail-closed pins in a commercial environment, and already keeps Claude Code's files.

Read in: [https://raw.githubusercontent.com/xai-org/grok-build/main/README.md](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), read 2026-12-30 (vendor); [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor); [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor); [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor); [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor).

### Gemini CLI

Made by Google (repository google-gemini/gemini-cli). Version read: CLI v0.74.1 (2026-12-17, npm).

Google's command-line coding agent, with skills, subagents, JSON hooks, plugins, rules, workflows and MDM admin settings.

- [https://registry.npmjs.org/@google/gemini-cli](https://registry.npmjs.org/@google/gemini-cli), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md](https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-23 (vendor)

**What it is.** Google's command-line coding agent, with skills, subagents, JSON hooks, plugins, rules, workflows and MDM admin settings. CLI v0.74.1.

**Strengths.**

- MDM admin settings for an organisation.
- The /learn command appends to rule files.

**Gaps.**

- Gemini models only.
- Kept for enterprise customers; individual access moved to Antigravity CLI on 2026-06-18.

**When to choose it.** A team on Google's models wants an admin-managed command-line agent that appends learnings to its rules.

Read in: [https://registry.npmjs.org/@google/gemini-cli](https://registry.npmjs.org/@google/gemini-cli), read 2026-12-30 (vendor); [https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md](https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md), read 2026-12-30 (vendor); [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-23 (vendor).

### Antigravity CLI

Made by Google (documented at antigravity.google). Version read: agy 1.6.3 (2026-12-23).

Google's command-line agent (agy), with skills, subagents, hooks, plugins, rules, workflows and headless output.

- [https://antigravity.google/docs/overview/](https://antigravity.google/docs/overview/), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor)
- [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor)

**What it is.** Google's command-line agent, agy, with skills, subagents, hooks, plugins, rules, workflows and headless output. Version agy 1.6.3.

**Strengths.**

- Headless output for scripts and continuous integration.
- Agent Plugins 1.1 are read.
- Its model list also holds Claude models.

**Gaps.**

- A Google service under Google's terms, with no open-source licence stated.

**When to choose it.** A team on Google's platform wants a command-line agent with headless output.

Read in: [https://antigravity.google/docs/overview/](https://antigravity.google/docs/overview/), read 2026-12-30 (vendor); [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor); [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor); [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor).

### Devin

Made by Devin (documented at devin.ai). Version read: Desktop 3.18.13 (2026-12-25); the cloud service states no version.

A cloud engineer customised by plugins of skills, rules, MCP and hooks at personal, organisation and enterprise layers.

- [https://docs.devin.ai/desktop/changelog](https://docs.devin.ai/desktop/changelog), read 2026-12-30 (vendor)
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

Read in: [https://docs.devin.ai/desktop/changelog](https://docs.devin.ai/desktop/changelog), read 2026-12-30 (vendor); [https://docs.devin.ai/release-notes/overview](https://docs.devin.ai/release-notes/overview), read 2026-12-23 (vendor); [https://docs.devin.ai/product-guides/knowledge](https://docs.devin.ai/product-guides/knowledge), read 2026-12-23 (vendor).

### Factory

Made by Factory (documented at factory.com). Version read: CLI v1.42.0 (2026-12-25).

Droids in the terminal, the web, Slack and CI, with custom droids and organisation hard limits.

- [https://docs.factory.com/missions/overview](https://docs.factory.com/missions/overview), read 2026-12-30 (vendor)
- [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor)

**What it is.** Droids in the terminal, the web, Slack and CI, with custom droids, Workstreams for long work, which replace the deprecated Missions, and organisation hard limits. CLI v1.42.0.

**Strengths.**

- Custom droids per project and per person, where the project wins; bring your own key.
- Imports .claude/agents/.

**Gaps.**

- Hosted and commercial, and no learning was found.

**When to choose it.** A team wants droids across terminal, web, Slack and CI, with organisation limits.

Read in: [https://docs.factory.com/missions/overview](https://docs.factory.com/missions/overview), read 2026-12-30 (vendor); [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-23 (vendor); [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor); [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor).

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

Made by Pimzino (repository Pimzino/spec-workflow-mcp). Version read: npm 2.2.5 (2026-03-02); changelog to 2.2.7 (2026-05-04).

An MCP server with an approval dashboard, templates and steering folders.

- [https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md](https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md), read 2026-12-30 (vendor)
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

Read in: [https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md](https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md), read 2026-12-30 (vendor); [https://github.com/Pimzino/spec-workflow-mcp](https://github.com/Pimzino/spec-workflow-mcp), read 2026-12-23 (vendor); [https://registry.npmjs.org/@pimzino/spec-workflow-mcp](https://registry.npmjs.org/@pimzino/spec-workflow-mcp), read 2026-12-23.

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

Made by earendil-works (repository earendil-works/pi). Version read: v1.12.0 (2026-12-25, npm).

A minimal, extensible agent harness with extensions, skills, prompt templates and packages.

- [https://registry.npmjs.org/@earendil-works/pi-coding-agent](https://registry.npmjs.org/@earendil-works/pi-coding-agent), read 2026-12-30 (vendor)
- [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-23 (vendor)
- [https://www.thoughtworks.com/radar/tools/pi](https://www.thoughtworks.com/radar/tools/pi), read 2026-12-23

**What it is.** A minimal, extensible agent harness that you can make your own, with extensions, skills, prompt templates and packages across providers. Version v1.12.0.

**Strengths.**

- Minimal and extensible, and multi-provider.
- It can write its own extensions, as the Radar notes.

**Gaps.**

- No permissions at all: a harness built on it has to bring them.
- No learning built in.

**When to choose it.** A team wants a minimal base to build its own harness on, and will add the permissions itself.

Read in: [https://registry.npmjs.org/@earendil-works/pi-coding-agent](https://registry.npmjs.org/@earendil-works/pi-coding-agent), read 2026-12-30 (vendor); [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-23 (vendor); [https://www.thoughtworks.com/radar/tools/pi](https://www.thoughtworks.com/radar/tools/pi), read 2026-12-23.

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

Made by Yeachan-Heo (repository Yeachan-Heo/oh-my-claudecode). Version read: v5.31.1 (2026-12-30, npm).

A team pipeline over tmux workers for several command-line agents, with per-role model routing.

- [https://registry.npmjs.org/oh-my-claude-sisyphus](https://registry.npmjs.org/oh-my-claude-sisyphus), read 2026-12-30 (vendor)
- [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor)

**What it is.** A team pipeline over tmux workers for several command-line agents, with per-role model routing. Version v5.31.1, MIT.

**Strengths.**

- Several command-line agents run in one team pipeline.
- A model routed per role.

**Gaps.**

- Its setup overwrites the person's CLAUDE.md by default; keeping it is an option.
- No learning or evaluation was found.

**When to choose it.** A team runs several command-line agents as parallel workers and routes a model to each role.

Read in: [https://registry.npmjs.org/oh-my-claude-sisyphus](https://registry.npmjs.org/oh-my-claude-sisyphus), read 2026-12-30 (vendor); [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor).

### Backpass

Made by kunchenguid (repository kunchenguid/backpass). Version read: v0.1.49 (2026-12-25, npm).

A command-line tool that proposes edits to AGENTS.md, CLAUDE.md and skills, with evidence from past agent sessions.

- [https://registry.npmjs.org/backpass](https://registry.npmjs.org/backpass), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md](https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-23 (vendor)

**What it is.** A command-line tool that reads past sessions of seven coding agents and proposes edits to AGENTS.md, CLAUDE.md and skills, each with quotes as evidence. Version v0.1.49, MIT.

**Strengths.**

- Every proposed edit carries a verbatim quote, and by default needs evidence from at least two sessions when it changes the text that is always loaded.
- Analysis never writes; one command applies the edits the person accepts.
- It can also remove an instruction, when the evidence shows that it does harm.

**Gaps.**

- It improves instructions only; it holds no specification and runs no work.
- No upgrade process and no documentation site were found.

**When to choose it.** A team wants a learning loop over its past sessions, and will check each proposal itself.

Read in: [https://registry.npmjs.org/backpass](https://registry.npmjs.org/backpass), read 2026-12-30 (vendor); [https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md](https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md), read 2026-12-30 (vendor); [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-23 (vendor).

<!-- /benchmark:tools -->

## Where others are a better fit

### When another tool fits better

The weak points below are the honest limits of the first release, each beside the tools that lead on it.

<!-- benchmark:better-fit -->

- **A fast lane for a small change.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [Superpowers](https://github.com/obra/superpowers), [Task Master](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [OpenCode](https://github.com/anomalyco/opencode), [Agent OS](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), [AI Dev Tasks](https://github.com/snarktank/ai-dev-tasks), [Gemini CLI](https://registry.npmjs.org/@google/gemini-cli), [Jules](https://jules.google/docs/changelog/), [mattpocock/skills](https://github.com/mattpocock/skills), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) or [Backpass](https://registry.npmjs.org/backpass) for a small change or a first week, with fewer steps than the heavy default (Jules shuts down on 2026-12-31). Rows: Learning curve and process weight.
- **A large community and an ecosystem of extensions.** Choose [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md) or [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) where a team wants many extensions, presets and contributors already in place.
- **Reach across many AI tools.** Choose [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md) or [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2) for a team that must run one method on many AI tools, with integrations already written.
- **A harness that learns from its sessions by itself.** Choose [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [Tessl](https://docs.tessl.io/automations/overview.md), [Backpass](https://registry.npmjs.org/backpass) or [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) where lessons come from sessions without a person writing each one.
- **Measuring whether a skill or prompt change helped.** Choose [Tessl](https://docs.tessl.io/automations/overview.md), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) or [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) with built evaluations, baselines and a cost per solve, where Harness-Scaffold's replay of three reference tickets is built, but its runs with the real tools are not made yet.
- **One company policy pushed to every developer.** Choose [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://registry.npmjs.org/@github/copilot), [Kiro](https://kiro.dev/changelog/), [Grok Build (formerly Cursor)](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), [OpenCode](https://github.com/anomalyco/opencode) or [Tessl](https://docs.tessl.io/automations/overview.md) with managed settings, locks and device-management pushes that are delivered today.
- **Removing guidance that models no longer need.** Choose [Superpowers](https://github.com/obra/superpowers), [Agent OS](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0) or [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md) where the record of pruning, with its results, is already kept and published.
- **Scanning skills and tool output for prompt injection.** Choose [Tessl](https://docs.tessl.io/automations/overview.md) or [Ruflo](https://github.com/ruvnet/ruflo/releases) with a security review before an install, and a scan of MCP output.
- **Interviews and a written statement of the needs.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Superpowers](https://github.com/obra/superpowers), [Ruflo](https://github.com/ruvnet/ruflo/releases), [Tessl](https://docs.tessl.io/automations/overview.md), [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [SuperClaude](https://github.com/SuperClaude-Org/SuperClaude_Framework), [PRPs (Wirasm/prp)](https://github.com/Wirasm/prp), [Spec Kitty](https://github.com/open-kitty/spec-kitty/blob/main/README.md), [Conductor](https://github.com/gemini-cli-extensions/conductor), [AI Dev Tasks](https://github.com/snarktank/ai-dev-tasks), [Gemini CLI](https://registry.npmjs.org/@google/gemini-cli), [Antigravity CLI](https://antigravity.google/docs/overview/), [spec-workflow-mcp](https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md), [mattpocock/skills](https://github.com/mattpocock/skills), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) or [oh-my-claudecode](https://registry.npmjs.org/oh-my-claude-sisyphus) where an interview and a document of the needs come first, built in or through an extension. Rows: Elicitation, Defining the needs.
- **Ambiguous needs, data models and complex rules.** Choose [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Ruflo](https://github.com/ruvnet/ruflo/releases), [Tessl](https://docs.tessl.io/automations/overview.md), [Spec Kitty](https://github.com/open-kitty/spec-kitty/blob/main/README.md), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) or [oh-my-claudecode](https://registry.npmjs.org/oh-my-claude-sisyphus) where a step of the tool asks about unclear needs, models the data or tests complex rules. Rows: Semantic ambiguity, Entities and data model, Modelling complex business logic.
- **Existing code and large specification corpora.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [Agent OS](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), [Conductor](https://github.com/gemini-cli-extensions/conductor), [Devin](https://docs.devin.ai/desktop/changelog), [Factory](https://docs.factory.com/missions/overview) or [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) where the work starts from code without specifications, or from a very large set of pages. Rows: Brownfield and reverse engineering, Scale of the specification corpus.
- **A graph of the tasks and their dependencies.** Choose [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Task Master](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), [Spec Kitty](https://github.com/open-kitty/spec-kitty/blob/main/README.md), [mattpocock/skills](https://github.com/mattpocock/skills), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) or [oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) where the tool already plans the tasks as a graph, built in or through an extension. Rows: Planning graph.
- **A review of the code by an agent.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Kiro](https://kiro.dev/changelog/), [Superpowers](https://github.com/obra/superpowers), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://registry.npmjs.org/@github/copilot), [OpenCode](https://github.com/anomalyco/opencode), [Tessl](https://docs.tessl.io/automations/overview.md), [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [PRPs (Wirasm/prp)](https://github.com/Wirasm/prp), [Spec Kitty](https://github.com/open-kitty/spec-kitty/blob/main/README.md), [Conductor](https://github.com/gemini-cli-extensions/conductor), [Grok Build (formerly Cursor)](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), [Gemini CLI](https://registry.npmjs.org/@google/gemini-cli), [Antigravity CLI](https://antigravity.google/docs/overview/), [Devin](https://docs.devin.ai/desktop/changelog), [Factory](https://docs.factory.com/missions/overview), [Jules](https://jules.google/docs/changelog/), [mattpocock/skills](https://github.com/mattpocock/skills), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent), [oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) or [oh-my-claudecode](https://registry.npmjs.org/oh-my-claude-sisyphus) with a documented review step, where the engine scores its own reviewer lower because an agent judges. Rows: Review.
- **Black-box tests and screens.** Choose [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), [OpenSpec](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), [GSD Core](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), [Superpowers](https://github.com/obra/superpowers), [Ruflo](https://github.com/ruvnet/ruflo/releases), [Claude Code](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), [Codex CLI](https://learn.chatgpt.com/docs/changelog), [GitHub Copilot](https://registry.npmjs.org/@github/copilot), [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC), [SuperClaude](https://github.com/SuperClaude-Org/SuperClaude_Framework), [Grok Build (formerly Cursor)](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), [Antigravity CLI](https://antigravity.google/docs/overview/), [Devin](https://docs.devin.ai/desktop/changelog), [Factory](https://docs.factory.com/missions/overview), [Jules](https://jules.google/docs/changelog/), [Pi](https://registry.npmjs.org/@earendil-works/pi-coding-agent) or [oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent) where testers of the running product, mock-ups or screenshot checks already exist. Rows: Black-box QA, UI mock-ups and screenshots.

<!-- /benchmark:better-fit -->

Three weak points lead to no other tool, because no other tool can answer them. Adapters chase vendors who release every
week, so each vendor change is an adapter's work for one maintainer. The head-to-head against BMAD Method and OpenSpec is
not yet run, so its claims are claims until it is. And the engine does not yet run its own tickets, so its evidence comes
from the bootstrap harness.

## The method

The matrix has six groups: identity, specifications, execution, control, team and product, and operations. The
head-to-head measures form a seventh group, and the ambiguity, wording and scale section has its own. Each group holds
the criteria shown in its grid.

Every tool of this page is scored on every criterion but the measured ones. The same rule holds for each of them. A hook
that a team writes itself counts as native when the tool runs it and it can block. A first-party integration counts as
native. A capability that only the prompt of a skill asks for counts as prompt-only, unless the row is about that
interview, plan or review itself.

The legend, in order, is: ✅ for deterministic or native and documented, above 🔌 for an extension or integration, above
🟡 for prompt-only or partial, above ❌ for none. The symbols ❔ and ➖ are not compared: ❔ means no source read says, and
➖ marks a descriptive row that a tool has nothing to score on. A cell with two symbols is scored on the lower.

Harness-Scaffold is held to a stricter rule. Its engine steps, its checks decided by an exit code and its hooks score ✅.
A result that rests on an agent's judgement scores 🟡, however complete it looks. A cell keeps the benchmark's score when
what it rests on is built, or when a ticket of the roadmap's phases P0 to P9 delivers it; such a cell is marked
`ships in 1.0.0`. Any other cell shows only what is built.

The sources were read on the dates given beside each link. The scores added or explained on 2026-12-30 carry that date.
Some pages were read from a stored copy, up to a few weeks old. The facts of the benchmark of 2026-12-23 carry that date, and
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

- [http://oh-my-claudecode.dev/docs/](http://oh-my-claudecode.dev/docs/), read 2026-12-30 (vendor)
- [https://agent-plugins.org](https://agent-plugins.org), read 2026-12-23 (vendor)
- [https://antigravity.google/docs/business/gemini-admin-console/](https://antigravity.google/docs/business/gemini-admin-console/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/changelog/](https://antigravity.google/docs/changelog/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/cheatsheet/](https://antigravity.google/docs/cheatsheet/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/cli/best-practices/](https://antigravity.google/docs/cli/best-practices/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/cli/headless.md](https://antigravity.google/docs/cli/headless.md), read 2026-12-23 (vendor)
- [https://antigravity.google/docs/cli/headless/](https://antigravity.google/docs/cli/headless/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/cli/troubleshooting/](https://antigravity.google/docs/cli/troubleshooting/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/commands/grill-me/](https://antigravity.google/docs/commands/grill-me/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/dynamic-workflows/](https://antigravity.google/docs/dynamic-workflows/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/getting-started/](https://antigravity.google/docs/getting-started/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/home?hl=it](https://antigravity.google/docs/home?hl=it), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/learn/verification-and-guardrails/](https://antigravity.google/docs/learn/verification-and-guardrails/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/mcp/](https://antigravity.google/docs/mcp/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/migration/jules/](https://antigravity.google/docs/migration/jules/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/overview/](https://antigravity.google/docs/overview/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/permissions/](https://antigravity.google/docs/permissions/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/plan/](https://antigravity.google/docs/plan/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/review-changes/](https://antigravity.google/docs/review-changes/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/swarm/](https://antigravity.google/docs/swarm/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/teamwork/](https://antigravity.google/docs/teamwork/), read 2026-12-30 (vendor)
- [https://antigravity.google/docs/walkthrough/](https://antigravity.google/docs/walkthrough/), read 2026-12-30 (vendor)
- [https://antigravity.google/terms](https://antigravity.google/terms), read 2026-12-30 (vendor)
- [https://app.unpkg.com/@code-yeongyu/senpi@2026.11.21-2/files/README.md](https://app.unpkg.com/@code-yeongyu/senpi@2026.11.21-2/files/README.md), read 2026-12-30 (vendor)
- [https://app.unpkg.com/claude-flow@3.10.13/files/.claude/agents/sparc/specification.md](https://app.unpkg.com/claude-flow@3.10.13/files/.claude/agents/sparc/specification.md), read 2026-12-30 (vendor)
- [https://app.unpkg.com/task-master-ai@0.43.1/files/CHANGELOG.md](https://app.unpkg.com/task-master-ai@0.43.1/files/CHANGELOG.md), read 2026-12-30 (vendor)
- [https://awesome.ecosyste.ms/projects/github.com%2Fgoogle-gemini%2Fgemini-cli](https://awesome.ecosyste.ms/projects/github.com%2Fgoogle-gemini%2Fgemini-cli), read 2026-12-30
- [https://awesome.ecosyste.ms/projects/github.com%2Fxai-org%2Fgrok-build](https://awesome.ecosyste.ms/projects/github.com%2Fxai-org%2Fgrok-build), read 2026-12-30
- [https://blog.github.com/changelog/?label=copilot](https://blog.github.com/changelog/?label=copilot), read 2026-12-23 (vendor)
- [https://buildermethods.com/agent-os/adaptability](https://buildermethods.com/agent-os/adaptability), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/discover-standards](https://buildermethods.com/agent-os/discover-standards), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/installation](https://buildermethods.com/agent-os/installation), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/product-planning](https://buildermethods.com/agent-os/product-planning), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/profiles](https://buildermethods.com/agent-os/profiles), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/shape-spec](https://buildermethods.com/agent-os/shape-spec), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/updating](https://buildermethods.com/agent-os/updating), read 2026-12-30 (vendor)
- [https://buildermethods.com/agent-os/workflow](https://buildermethods.com/agent-os/workflow), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/README.md](https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/README.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/getting-started/installation.md](https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/getting-started/installation.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/agents.md](https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/agents.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/commands.md](https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/commands.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/modes.md](https://cdn.jsdelivr.net/gh/SuperClaude-Org/SuperClaude_Framework@master/docs/user-guide/modes.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md](https://cdn.jsdelivr.net/gh/google-gemini/gemini-cli@main/README.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/open-gsd/gsd-core@main/docs/CONFIGURATION.md](https://cdn.jsdelivr.net/gh/open-gsd/gsd-core@main/docs/CONFIGURATION.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/pimzino/spec-workflow-mcp@main/README.md](https://cdn.jsdelivr.net/gh/pimzino/spec-workflow-mcp@main/README.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/gh/priivacy-ai/spec-kitty@main/README.md](https://cdn.jsdelivr.net/gh/priivacy-ai/spec-kitty@main/README.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/npm/@opengsd/gsd-core@1.4.4/commands/gsd/complete-milestone.md](https://cdn.jsdelivr.net/npm/@opengsd/gsd-core@1.4.4/commands/gsd/complete-milestone.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/npm/@opengsd/gsd-core@1.4.4/gsd-core/templates/spec.md](https://cdn.jsdelivr.net/npm/@opengsd/gsd-core@1.4.4/gsd-core/templates/spec.md), read 2026-12-30 (vendor)
- [https://cdn.jsdelivr.net/npm/ecc-universal@2.2.3/commands/prp-plan.md](https://cdn.jsdelivr.net/npm/ecc-universal@2.2.3/commands/prp-plan.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/best-practices.md](https://code.claude.com/docs/en/best-practices.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/common-workflows.md](https://code.claude.com/docs/en/common-workflows.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/desktop.md](https://code.claude.com/docs/en/desktop.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/hooks.md](https://code.claude.com/docs/en/hooks.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/large-codebases.md](https://code.claude.com/docs/en/large-codebases.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/memory.md](https://code.claude.com/docs/en/memory.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/en/plugins/org.md](https://code.claude.com/docs/en/plugins/org.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/plugins/plugin-evals](https://code.claude.com/docs/en/plugins/plugin-evals), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/settings.md](https://code.claude.com/docs/en/settings.md), read 2026-12-23 (vendor)
- [https://code.claude.com/docs/en/setup.md](https://code.claude.com/docs/en/setup.md), read 2026-12-30 (vendor)
- [https://code.claude.com/docs/llms.txt](https://code.claude.com/docs/llms.txt), read 2026-12-30 (vendor)
- [https://cognition.com/legal/platform-terms-of-service](https://cognition.com/legal/platform-terms-of-service), read 2026-12-30 (vendor)
- [https://developers.googleblog.com/conductor-introducing-context-driven-development-for-gemini-cli/](https://developers.googleblog.com/conductor-introducing-context-driven-development-for-gemini-cli/), read 2026-12-30 (vendor)
- [https://developers.googleblog.com/conductor-update-introducing-automated-reviews/](https://developers.googleblog.com/conductor-update-introducing-automated-reviews/), read 2026-12-30 (vendor)
- [https://developers.googleblog.com/en/evolving-spec-driven-development-conductor-now-supports-antigravity/](https://developers.googleblog.com/en/evolving-spec-driven-development-conductor-now-supports-antigravity/), read 2026-12-30 (vendor)
- [https://docs.bmad-method.org/index.md](https://docs.bmad-method.org/index.md), read 2026-12-30 (vendor)
- [https://docs.bmad-method.org/reference/ticket-tree.md](https://docs.bmad-method.org/reference/ticket-tree.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/cli](https://docs.devin.ai/cli), read 2026-12-30 (vendor)
- [https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md](https://docs.devin.ai/cli/extensibility/hooks/lifecycle-hooks.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/cli/reference/commands](https://docs.devin.ai/cli/reference/commands), read 2026-12-30 (vendor)
- [https://docs.devin.ai/cli/reference/configuration/config-file](https://docs.devin.ai/cli/reference/configuration/config-file), read 2026-12-30 (vendor)
- [https://docs.devin.ai/cli/reference/permissions.md](https://docs.devin.ai/cli/reference/permissions.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/desktop/changelog](https://docs.devin.ai/desktop/changelog), read 2026-12-30 (vendor)
- [https://docs.devin.ai/desktop/devin-local/customizations](https://docs.devin.ai/desktop/devin-local/customizations), read 2026-12-30 (vendor)
- [https://docs.devin.ai/desktop/devin-local/modes](https://docs.devin.ai/desktop/devin-local/modes), read 2026-12-30 (vendor)
- [https://docs.devin.ai/enterprise/security-access/custom-roles.md](https://docs.devin.ai/enterprise/security-access/custom-roles.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/essential-guidelines/sdlc-integration](https://docs.devin.ai/essential-guidelines/sdlc-integration), read 2026-12-30 (vendor)
- [https://docs.devin.ai/essential-guidelines/when-to-use-devin](https://docs.devin.ai/essential-guidelines/when-to-use-devin), read 2026-12-30 (vendor)
- [https://docs.devin.ai/integrations/linear.md](https://docs.devin.ai/integrations/linear.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/llms.txt](https://docs.devin.ai/llms.txt), read 2026-12-30 (vendor)
- [https://docs.devin.ai/product-guides/knowledge](https://docs.devin.ai/product-guides/knowledge), read 2026-12-23 (vendor)
- [https://docs.devin.ai/release-notes/2025](https://docs.devin.ai/release-notes/2025), read 2026-12-30 (vendor)
- [https://docs.devin.ai/release-notes/overview](https://docs.devin.ai/release-notes/overview), read 2026-12-23 (vendor)
- [https://docs.devin.ai/use-cases/gallery/prd-to-tickets](https://docs.devin.ai/use-cases/gallery/prd-to-tickets), read 2026-12-30 (vendor)
- [https://docs.devin.ai/work-with-devin/advanced-capabilities](https://docs.devin.ai/work-with-devin/advanced-capabilities), read 2026-12-30 (vendor)
- [https://docs.devin.ai/work-with-devin/computer-use](https://docs.devin.ai/work-with-devin/computer-use), read 2026-12-30 (vendor)
- [https://docs.devin.ai/work-with-devin/deepwiki.md](https://docs.devin.ai/work-with-devin/deepwiki.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/work-with-devin/devin-review.md](https://docs.devin.ai/work-with-devin/devin-review.md), read 2026-12-30 (vendor)
- [https://docs.devin.ai/work-with-devin/dynamic-workflows](https://docs.devin.ai/work-with-devin/dynamic-workflows), read 2026-12-30 (vendor)
- [https://docs.factory.com/](https://docs.factory.com/), read 2026-12-30 (vendor)
- [https://docs.factory.com/automations/wiki/overview](https://docs.factory.com/automations/wiki/overview), read 2026-12-30 (vendor)
- [https://docs.factory.com/autonomy-and-safety/specification-mode](https://docs.factory.com/autonomy-and-safety/specification-mode), read 2026-12-30 (vendor)
- [https://docs.factory.com/changelog/release-notes](https://docs.factory.com/changelog/release-notes), read 2026-12-30 (vendor)
- [https://docs.factory.com/cli/configuration/custom-droids](https://docs.factory.com/cli/configuration/custom-droids), read 2026-12-23 (vendor)
- [https://docs.factory.com/cli/configuration/settings](https://docs.factory.com/cli/configuration/settings), read 2026-12-23 (vendor)
- [https://docs.factory.com/delegations/linear](https://docs.factory.com/delegations/linear), read 2026-12-30 (vendor)
- [https://docs.factory.com/docs/workstreams/overview](https://docs.factory.com/docs/workstreams/overview), read 2026-12-30 (vendor)
- [https://docs.factory.com/docs/workstreams/pull-requests](https://docs.factory.com/docs/workstreams/pull-requests), read 2026-12-30 (vendor)
- [https://docs.factory.com/droid-cli/quickstart](https://docs.factory.com/droid-cli/quickstart), read 2026-12-30 (vendor)
- [https://docs.factory.com/droid-cli/settings](https://docs.factory.com/droid-cli/settings), read 2026-12-30 (vendor)
- [https://docs.factory.com/droid-exec/overview](https://docs.factory.com/droid-exec/overview), read 2026-12-30 (vendor)
- [https://docs.factory.com/enterprise/hierarchical-settings-and-org-control](https://docs.factory.com/enterprise/hierarchical-settings-and-org-control), read 2026-12-30 (vendor)
- [https://docs.factory.com/harness/hooks](https://docs.factory.com/harness/hooks), read 2026-12-30 (vendor)
- [https://docs.factory.com/harness/plugins](https://docs.factory.com/harness/plugins), read 2026-12-30 (vendor)
- [https://docs.factory.com/harness/subagents](https://docs.factory.com/harness/subagents), read 2026-12-30 (vendor)
- [https://docs.factory.com/missions/overview](https://docs.factory.com/missions/overview), read 2026-12-30 (vendor)
- [https://docs.factory.com/software-factory/automated-qa](https://docs.factory.com/software-factory/automated-qa), read 2026-12-30 (vendor)
- [https://docs.factory.com/software-factory/code-review](https://docs.factory.com/software-factory/code-review), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-plugins](https://docs.github.com/en/copilot/concepts/agents/about-plugins), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents](https://docs.github.com/en/copilot/concepts/agents/about-third-party-agents), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/cloud-agent/mcp-and-cloud-agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/mcp-and-cloud-agent), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/copilot-cli/comparing-cli-features](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/comparing-cli-features), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/copilot-cli/fleet](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/fleet), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/concepts/agents/copilot-memory](https://docs.github.com/en/copilot/concepts/agents/copilot-memory), read 2026-12-23 (vendor)
- [https://docs.github.com/en/copilot/how-tos](https://docs.github.com/en/copilot/how-tos), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/how-tos/administer-copilot/manage-for-enterprise/use-managed-settings/override-settings-for-teams](https://docs.github.com/en/copilot/how-tos/administer-copilot/manage-for-enterprise/use-managed-settings/override-settings-for-teams), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/how-tos/copilot-cli/cli-best-practices](https://docs.github.com/en/copilot/how-tos/copilot-cli/cli-best-practices), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-plan-mode](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-plan-mode), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/research-plan-iterate](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/research-plan-iterate), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/how-tos/github-copilot-app/managing-issues-and-pull-requests](https://docs.github.com/en/copilot/how-tos/github-copilot-app/managing-issues-and-pull-requests), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/reference/enterprise-administrators/enterprise-managed-settings](https://docs.github.com/en/copilot/reference/enterprise-administrators/enterprise-managed-settings), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/reference/hooks-reference](https://docs.github.com/en/copilot/reference/hooks-reference), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/tutorials/modernizing-legacy-code-with-github-copilot](https://docs.github.com/en/copilot/tutorials/modernizing-legacy-code-with-github-copilot), read 2026-12-30 (vendor)
- [https://docs.github.com/en/copilot/tutorials/plan-a-project](https://docs.github.com/en/copilot/tutorials/plan-a-project), read 2026-12-30 (vendor)
- [https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/agents/cloud-agent/about-cloud-agent](https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/agents/cloud-agent/about-cloud-agent), read 2026-12-30 (vendor)
- [https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-plan-mode](https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-plan-mode), read 2026-12-30 (vendor)
- [https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-on-github/use-copilot-agents/copilot-code-review](https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-on-github/use-copilot-agents/copilot-code-review), read 2026-12-30 (vendor)
- [https://docs.grok.com/build](https://docs.grok.com/build), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/agent/plan-mode](https://docs.grok.com/build/agents-window/agent/plan-mode), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/agent/tools/browser](https://docs.grok.com/build/agents-window/agent/tools/browser), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/bugbot](https://docs.grok.com/build/agents-window/bugbot), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/guides/documentation](https://docs.grok.com/build/agents-window/guides/documentation), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/guides/product-managers](https://docs.grok.com/build/agents-window/guides/product-managers), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/help/ai-features/plan-mode](https://docs.grok.com/build/agents-window/help/ai-features/plan-mode), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/hooks](https://docs.grok.com/build/agents-window/hooks), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/hooks.md](https://docs.grok.com/build/agents-window/hooks.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/agents-window/integrations/github](https://docs.grok.com/build/agents-window/integrations/github), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/integrations/linear](https://docs.grok.com/build/agents-window/integrations/linear), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/learn/creating-features](https://docs.grok.com/build/agents-window/learn/creating-features), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/rules](https://docs.grok.com/build/agents-window/rules), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/agents-window/rules.md](https://docs.grok.com/build/agents-window/rules.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/cli/headless-scripting](https://docs.grok.com/build/cli/headless-scripting), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/enterprise](https://docs.grok.com/build/enterprise), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/enterprise.md](https://docs.grok.com/build/enterprise.md), read 2026-12-23 (vendor)
- [https://docs.grok.com/build/features/project-rules](https://docs.grok.com/build/features/project-rules), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/features/workflows](https://docs.grok.com/build/features/workflows), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/features/worktrees](https://docs.grok.com/build/features/worktrees), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/modes-and-commands](https://docs.grok.com/build/modes-and-commands), read 2026-12-30 (vendor)
- [https://docs.grok.com/build/overview.md](https://docs.grok.com/build/overview.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/best-practices/advanced-tasks.md](https://docs.task-master.dev/best-practices/advanced-tasks.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/best-practices/configuration-advanced.md](https://docs.task-master.dev/best-practices/configuration-advanced.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/capabilities/rpg-method](https://docs.task-master.dev/capabilities/rpg-method), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/command-reference.md](https://docs.task-master.dev/command-reference.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/getting-started/quick-start/prd-quick](https://docs.task-master.dev/getting-started/quick-start/prd-quick), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/introduction.md](https://docs.task-master.dev/introduction.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/tdd-workflow/ai-agent-integration.md](https://docs.task-master.dev/tdd-workflow/ai-agent-integration.md), read 2026-12-30 (vendor)
- [https://docs.task-master.dev/tdd-workflow/quickstart.md](https://docs.task-master.dev/tdd-workflow/quickstart.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/](https://docs.tessl.io/), read 2026-12-30 (vendor)
- [https://docs.tessl.io/administrators/roles.md](https://docs.tessl.io/administrators/roles.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/automations/event-sources.md](https://docs.tessl.io/automations/event-sources.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/automations/learn-from-past-work.md](https://docs.tessl.io/automations/learn-from-past-work.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/automations/overview.md](https://docs.tessl.io/automations/overview.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/changelog-cli.md](https://docs.tessl.io/changelog-cli.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/changelog-web.md](https://docs.tessl.io/changelog-web.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/codifying-and-enforcing/verify-agent-changes-in-ci.md](https://docs.tessl.io/codifying-and-enforcing/verify-agent-changes-in-ci.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md](https://docs.tessl.io/improving-your-skills/evaluate-skill-quality-using-scenarios.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/introduction-to-tessl/how-tessl-works](https://docs.tessl.io/introduction-to-tessl/how-tessl-works), read 2026-12-30 (vendor)
- [https://docs.tessl.io/introduction-to-tessl/installation.md](https://docs.tessl.io/introduction-to-tessl/installation.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/llms.txt](https://docs.tessl.io/llms.txt), read 2026-12-30 (vendor)
- [https://docs.tessl.io/reference/actions-triggers-schedules.md](https://docs.tessl.io/reference/actions-triggers-schedules.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/reference/cli-commands](https://docs.tessl.io/reference/cli-commands), read 2026-12-30 (vendor)
- [https://docs.tessl.io/reference/configuration.md](https://docs.tessl.io/reference/configuration.md), read 2026-12-30 (vendor)
- [https://docs.tessl.io/reference/glossary](https://docs.tessl.io/reference/glossary), read 2026-12-30 (vendor)
- [https://docs.tessl.io/support/faqs](https://docs.tessl.io/support/faqs), read 2026-12-30 (vendor)
- [https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md](https://docs.tessl.io/tutorials/protecting-against-insecure-skills.md), read 2026-12-23 (vendor)
- [https://docs.tessl.io/tutorials/setting-up-agentic-code-review.md](https://docs.tessl.io/tutorials/setting-up-agentic-code-review.md), read 2026-12-30 (vendor)
- [https://docsearch.algolia.com/mcp/docs/repo/snarktank/ai-dev-tasks](https://docsearch.algolia.com/mcp/docs/repo/snarktank/ai-dev-tasks), read 2026-12-30
- [https://esandorfi.github.io/ecc-explorer/catalog/commands/prp-implement/](https://esandorfi.github.io/ecc-explorer/catalog/commands/prp-implement/), read 2026-12-30
- [https://esandorfi.github.io/ecc-explorer/catalog/skills/](https://esandorfi.github.io/ecc-explorer/catalog/skills/), read 2026-12-30
- [https://geminicli.com/docs/](https://geminicli.com/docs/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/changelogs/](https://geminicli.com/docs/changelogs/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/cli-reference.md](https://geminicli.com/docs/cli/cli-reference.md), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/enterprise/](https://geminicli.com/docs/cli/enterprise/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/git-worktrees/](https://geminicli.com/docs/cli/git-worktrees/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/headless/](https://geminicli.com/docs/cli/headless/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/plan-mode/](https://geminicli.com/docs/cli/plan-mode/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/settings/](https://geminicli.com/docs/cli/settings/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/telemetry/](https://geminicli.com/docs/cli/telemetry/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/cli/tutorials/task-planning/](https://geminicli.com/docs/cli/tutorials/task-planning/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/core/subagents/](https://geminicli.com/docs/core/subagents/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/get-started/installation/](https://geminicli.com/docs/get-started/installation/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/hooks/](https://geminicli.com/docs/hooks/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/reference/commands/](https://geminicli.com/docs/reference/commands/), read 2026-12-30 (vendor)
- [https://geminicli.com/docs/reference/policy-engine/](https://geminicli.com/docs/reference/policy-engine/), read 2026-12-30 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/presets.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/schemas.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md](https://github.com/Fission-AI/OpenSpec/blob/main/docs-lab/customize/skills.md), read 2026-12-23 (vendor)
- [https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.4.2), read 2026-12-23 (vendor)
- [https://github.com/Pimzino/spec-workflow-mcp](https://github.com/Pimzino/spec-workflow-mcp), read 2026-12-30 (vendor)
- [https://github.com/Pimzino/spec-workflow-mcp/blob/main/docs/USER-GUIDE.md](https://github.com/Pimzino/spec-workflow-mcp/blob/main/docs/USER-GUIDE.md), read 2026-12-30 (vendor)
- [https://github.com/Pimzino/spec-workflow-mcp/blob/main/docs/WORKFLOW.md](https://github.com/Pimzino/spec-workflow-mcp/blob/main/docs/WORKFLOW.md), read 2026-12-30 (vendor)
- [https://github.com/SuperClaude-Org/SuperClaude_Framework](https://github.com/SuperClaude-Org/SuperClaude_Framework), read 2026-12-30 (vendor)
- [https://github.com/Wirasm/prp](https://github.com/Wirasm/prp), read 2026-12-30 (vendor)
- [https://github.com/Yeachan-Heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), read 2026-12-23 (vendor)
- [https://github.com/affaan-m/ECC](https://github.com/affaan-m/ECC), read 2026-12-30 (vendor)
- [https://github.com/affaan-m/ECC/releases](https://github.com/affaan-m/ECC/releases), read 2026-12-30 (vendor)
- [https://github.com/anomalyco/opencode](https://github.com/anomalyco/opencode), read 2026-12-30 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/customize/customize-bmad.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/learn/learn-and-adjust.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/toolsmith/bmad-eval.md), read 2026-12-23 (vendor)
- [https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.3.0), read 2026-12-23 (vendor)
- [https://github.com/buildermethods/agent-os](https://github.com/buildermethods/agent-os), read 2026-12-30 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), read 2026-12-30 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/README.md](https://github.com/buildermethods/agent-os/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/buildermethods/agent-os/blob/main/config.yml](https://github.com/buildermethods/agent-os/blob/main/config.yml), read 2026-12-23 (vendor)
- [https://github.com/code-yeongyu/oh-my-openagent](https://github.com/code-yeongyu/oh-my-openagent), read 2026-12-30 (vendor)
- [https://github.com/earendil-works/pi](https://github.com/earendil-works/pi), read 2026-12-30 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/README.md](https://github.com/eyaltoledano/claude-task-master/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx](https://github.com/eyaltoledano/claude-task-master/blob/main/apps/docs/capabilities/loop.mdx), read 2026-12-23 (vendor)
- [https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md](https://github.com/eyaltoledano/claude-task-master/blob/main/docs/configuration.md), read 2026-12-23 (vendor)
- [https://github.com/gemini-cli-extensions/conductor](https://github.com/gemini-cli-extensions/conductor), read 2026-12-30 (vendor)
- [https://github.com/gemini-cli-extensions/conductor/blob/main/README.md](https://github.com/gemini-cli-extensions/conductor/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/github/copilot-cli](https://github.com/github/copilot-cli), read 2026-12-30 (vendor)
- [https://github.com/github/copilot-cli/blob/main/LICENSE.md](https://github.com/github/copilot-cli/blob/main/LICENSE.md), read 2026-12-30 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md](https://github.com/github/spec-kit/blob/main/docs/how-to/customization.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md](https://github.com/github/spec-kit/blob/main/docs/overview/catalogs.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overlays.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md](https://github.com/github/spec-kit/blob/main/docs/workflows/overview.md), read 2026-12-23 (vendor)
- [https://github.com/github/spec-kit/blob/main/spec-driven.md](https://github.com/github/spec-kit/blob/main/spec-driven.md), read 2026-12-30 (vendor)
- [https://github.com/google-github-actions/run-gemini-cli](https://github.com/google-github-actions/run-gemini-cli), read 2026-12-30 (vendor)
- [https://github.com/gpbcom/harness-scaffold](https://github.com/gpbcom/harness-scaffold), read 2026-12-30 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P0.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P1.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P2.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P4.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/HARNESS-EFFICIENCY-P8.md), read 2026-12-23 (vendor)
- [https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/tickets/LESSONS.md), read 2026-12-23 (vendor)
- [https://github.com/kunchenguid/backpass](https://github.com/kunchenguid/backpass), read 2026-12-30 (vendor)
- [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills), read 2026-12-30 (vendor)
- [https://github.com/obra/superpowers](https://github.com/obra/superpowers), read 2026-12-30 (vendor)
- [https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md), read 2026-12-23 (vendor)
- [https://github.com/obra/superpowers/blob/main/docs/README.opencode.md](https://github.com/obra/superpowers/blob/main/docs/README.opencode.md), read 2026-12-30 (vendor)
- [https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md](https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md), read 2026-12-30 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md](https://github.com/open-gsd/gsd-core/blob/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md](https://github.com/open-gsd/gsd-core/blob/main/docs/explanation/capability-overlay-model.md), read 2026-12-23 (vendor)
- [https://github.com/open-gsd/gsd-core/blob/next/docs/README.md](https://github.com/open-gsd/gsd-core/blob/next/docs/README.md), read 2026-12-30 (vendor)
- [https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0](https://github.com/open-gsd/gsd-core/releases/tag/v1.25.0), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty](https://github.com/open-kitty/spec-kitty), read 2026-12-30 (vendor)
- [https://github.com/open-kitty/spec-kitty/blob/main/README.md](https://github.com/open-kitty/spec-kitty/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/installation/upgrade-to-4-0.md), read 2026-12-23 (vendor)
- [https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9](https://github.com/open-kitty/spec-kitty/releases/tag/v4.0.0rc9), read 2026-12-23 (vendor)
- [https://github.com/openai/codex](https://github.com/openai/codex), read 2026-12-30 (vendor)
- [https://github.com/prime-radiant-inc/superpowers-evals](https://github.com/prime-radiant-inc/superpowers-evals), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/README.md](https://github.com/ruvnet/ruflo/blob/main/README.md), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md](https://github.com/ruvnet/ruflo/blob/main/docs/USERGUIDE.md), read 2026-12-23 (vendor)
- [https://github.com/ruvnet/ruflo/blob/main/plugins/ruflo-browser/README.md](https://github.com/ruvnet/ruflo/blob/main/plugins/ruflo-browser/README.md), read 2026-12-30 (vendor)
- [https://github.com/ruvnet/ruflo/releases](https://github.com/ruvnet/ruflo/releases), read 2026-12-23
- [https://github.com/snarktank/ai-dev-tasks](https://github.com/snarktank/ai-dev-tasks), read 2026-12-30 (vendor)
- [https://github.com/snarktank/ai-dev-tasks/blob/main/README.md](https://github.com/snarktank/ai-dev-tasks/blob/main/README.md), read 2026-12-30 (vendor)
- [https://github.com/snarktank/ai-dev-tasks/blob/main/create-prd.md](https://github.com/snarktank/ai-dev-tasks/blob/main/create-prd.md), read 2026-12-30 (vendor)
- [https://github.com/yeachan-heo/oh-my-claudecode](https://github.com/yeachan-heo/oh-my-claudecode), read 2026-12-30 (vendor)
- [https://github.github.com/spec-kit/community/extensions.html](https://github.github.com/spec-kit/community/extensions.html), read 2026-12-30 (vendor)
- [https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/879e6d04aecab4bc3fb31361ce38fcc46c5a0756/src/tools/spec-workflow-guide.ts](https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/879e6d04aecab4bc3fb31361ce38fcc46c5a0756/src/tools/spec-workflow-guide.ts), read 2026-12-30
- [https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/templates/design-template.md](https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/templates/design-template.md), read 2026-12-30
- [https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/templates/requirements-template.md](https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/templates/requirements-template.md), read 2026-12-30
- [https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/user-templates/README.md](https://glama.ai/mcp/servers/@Pimzino/spec-workflow-mcp/blob/d5cb55ed65957b3415525c889212569aac8adf54/.spec-workflow/user-templates/README.md), read 2026-12-30
- [https://grok.com/product/build/changelog](https://grok.com/product/build/changelog), read 2026-12-23 (vendor)
- [https://jules.google/docs/](https://jules.google/docs/), read 2026-12-30 (vendor)
- [https://jules.google/docs/changelog](https://jules.google/docs/changelog), read 2026-12-30 (vendor)
- [https://jules.google/docs/changelog/](https://jules.google/docs/changelog/), read 2026-12-23 (vendor)
- [https://jules.google/docs/cli/reference](https://jules.google/docs/cli/reference), read 2026-12-30 (vendor)
- [https://jules.google/docs/environment/](https://jules.google/docs/environment/), read 2026-12-30 (vendor)
- [https://jules.google/docs/faq/](https://jules.google/docs/faq/), read 2026-12-30 (vendor)
- [https://jules.google/docs/review-plan/](https://jules.google/docs/review-plan/), read 2026-12-30 (vendor)
- [https://jules.google/docs/running-tasks/](https://jules.google/docs/running-tasks/), read 2026-12-30 (vendor)
- [https://kiro.dev/changelog/](https://kiro.dev/changelog/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/](https://kiro.dev/docs/), read 2026-12-30 (vendor)
- [https://kiro.dev/docs/enterprise/governance/](https://kiro.dev/docs/enterprise/governance/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/specs/correctness/](https://kiro.dev/docs/specs/correctness/), read 2026-12-30 (vendor)
- [https://kiro.dev/docs/steering/](https://kiro.dev/docs/steering/), read 2026-12-23 (vendor)
- [https://kiro.dev/docs/web/github/](https://kiro.dev/docs/web/github/), read 2026-12-30 (vendor)
- [https://kiro.dev/docs/web/using-the-agent/creating-tasks/](https://kiro.dev/docs/web/using-the-agent/creating-tasks/), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/agent-configuration/agents-md.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/agent-configuration/subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/changelog](https://learn.chatgpt.com/docs/changelog), read 2026-12-23 (vendor)
- [https://learn.chatgpt.com/docs/codex/cli.md](https://learn.chatgpt.com/docs/codex/cli.md), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/developer-commands?surface=cli](https://learn.chatgpt.com/docs/developer-commands?surface=cli), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/enterprise/managed-configuration.md](https://learn.chatgpt.com/docs/enterprise/managed-configuration.md), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/environments/git-worktrees.md](https://learn.chatgpt.com/docs/environments/git-worktrees.md), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/hooks.md](https://learn.chatgpt.com/docs/hooks.md), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/llms.txt](https://learn.chatgpt.com/docs/llms.txt), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/non-interactive-mode](https://learn.chatgpt.com/docs/non-interactive-mode), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/docs/third-party/linear.md](https://learn.chatgpt.com/docs/third-party/linear.md), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/guides/best-practices](https://learn.chatgpt.com/guides/best-practices), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/use-cases/all](https://learn.chatgpt.com/use-cases/all), read 2026-12-30 (vendor)
- [https://learn.chatgpt.com/use-cases/user-stories-to-ui-mocks](https://learn.chatgpt.com/use-cases/user-stories-to-ui-mocks), read 2026-12-30 (vendor)
- [https://newreleases.io/project/github/Priivacy-ai/spec-kitty/release/v3.2.4](https://newreleases.io/project/github/Priivacy-ai/spec-kitty/release/v3.2.4), read 2026-12-30
- [https://omo.dev/docs](https://omo.dev/docs), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/](https://opencode.ai/docs/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/agents.md](https://opencode.ai/docs/agents.md), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/agents/](https://opencode.ai/docs/agents/), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/build/plugins/server/](https://opencode.ai/docs/build/plugins/server/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/cli/](https://opencode.ai/docs/cli/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/cli/commands/](https://opencode.ai/docs/cli/commands/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/cli/tui/](https://opencode.ai/docs/cli/tui/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/config.md](https://opencode.ai/docs/config.md), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/config/](https://opencode.ai/docs/config/), read 2026-12-23 (vendor)
- [https://opencode.ai/docs/enterprise/](https://opencode.ai/docs/enterprise/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/instructions/](https://opencode.ai/docs/instructions/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/migrate-v1/](https://opencode.ai/docs/migrate-v1/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/policies/](https://opencode.ai/docs/policies/), read 2026-12-30 (vendor)
- [https://opencode.ai/docs/tools/](https://opencode.ai/docs/tools/), read 2026-12-30 (vendor)
- [https://opencode.ai/v1/docs/github](https://opencode.ai/v1/docs/github), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/cli](https://openspec.dev/docs/cli), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/community](https://openspec.dev/docs/community), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/core-concepts](https://openspec.dev/docs/core-concepts), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/lifecycle-actions](https://openspec.dev/docs/lifecycle-actions), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/quickstart](https://openspec.dev/docs/quickstart), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/schemas/spec-driven](https://openspec.dev/docs/schemas/spec-driven), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/skills](https://openspec.dev/docs/skills), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/supported-tools](https://openspec.dev/docs/supported-tools), read 2026-12-30 (vendor)
- [https://openspec.dev/docs/team-workflow](https://openspec.dev/docs/team-workflow), read 2026-12-30 (vendor)
- [https://pi.dev/packages/@diegopetrucci/pi-review](https://pi.dev/packages/@diegopetrucci/pi-review), read 2026-12-30
- [https://pi.dev/packages/@fink-andreas/pi-linear-tools](https://pi.dev/packages/@fink-andreas/pi-linear-tools), read 2026-12-30
- [https://pi.dev/packages/@prjct.app/pi-qa](https://pi.dev/packages/@prjct.app/pi-qa), read 2026-12-30
- [https://pi.dev/packages/@the-agency/pi-spec-kit?page=15](https://pi.dev/packages/@the-agency/pi-spec-kit?page=15), read 2026-12-30
- [https://pi.dev/packages/@tintinweb/pi-subagents?name=web](https://pi.dev/packages/@tintinweb/pi-subagents?name=web), read 2026-12-30
- [https://pi.dev/packages/openspec-pi?page=67](https://pi.dev/packages/openspec-pi?page=67), read 2026-12-30
- [https://pi.dev/packages/pi-dev-flow](https://pi.dev/packages/pi-dev-flow), read 2026-12-30
- [https://pi.dev/packages/pi-frontend-check](https://pi.dev/packages/pi-frontend-check), read 2026-12-30
- [https://priivacy-ai.github.io/spec-kitty](https://priivacy-ai.github.io/spec-kitty), read 2026-12-30 (vendor)
- [https://priivacy-ai.github.io/spec-kitty/reference/file-structure.html](https://priivacy-ai.github.io/spec-kitty/reference/file-structure.html), read 2026-12-30 (vendor)
- [https://priivacy-ai.github.io/spec-kitty/reference/slash-commands.html](https://priivacy-ai.github.io/spec-kitty/reference/slash-commands.html), read 2026-12-30 (vendor)
- [https://priivacy-ai.github.io/spec-kitty/reference/supported-agents.html](https://priivacy-ai.github.io/spec-kitty/reference/supported-agents.html), read 2026-12-30 (vendor)
- [https://pypi.org/project/spec-kitty-cli/](https://pypi.org/project/spec-kitty-cli/), read 2026-12-30 (vendor)
- [https://pypi.org/project/spec-kitty-cli/3.1.0/](https://pypi.org/project/spec-kitty-cli/3.1.0/), read 2026-12-30 (vendor)
- [https://pypi.org/project/spec-kitty-orchestrator/](https://pypi.org/project/spec-kitty-orchestrator/), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/Factory-AI/factory/main/README.md](https://raw.githubusercontent.com/Factory-AI/factory/main/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md](https://raw.githubusercontent.com/Pimzino/spec-workflow-mcp/main/CHANGELOG.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/Yeachan-Heo/oh-my-claudecode/HEAD/README.md](https://raw.githubusercontent.com/Yeachan-Heo/oh-my-claudecode/HEAD/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/Yeachan-Heo/oh-my-claudecode/HEAD/docs/REFERENCE.md](https://raw.githubusercontent.com/Yeachan-Heo/oh-my-claudecode/HEAD/docs/REFERENCE.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/HEAD/COMMANDS-QUICK-REF.md](https://raw.githubusercontent.com/affaan-m/ECC/HEAD/COMMANDS-QUICK-REF.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/HEAD/README.md](https://raw.githubusercontent.com/affaan-m/ECC/HEAD/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/main/commands/prp-prd.md](https://raw.githubusercontent.com/affaan-m/ECC/main/commands/prp-prd.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/main/hooks/README.md](https://raw.githubusercontent.com/affaan-m/ECC/main/hooks/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md](https://raw.githubusercontent.com/affaan-m/ECC/main/skills/continuous-learning-v2/SKILL.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md](https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/LICENSE.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/README.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/guide/overview.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/guide/overview.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/docs/reference/configuration.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/refs/heads/dev/docs/guide/orchestration.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/refs/heads/dev/docs/guide/orchestration.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/refs/heads/dev/docs/reference/features.md](https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/refs/heads/dev/docs/reference/features.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/earendil-works/pi/HEAD/README.md](https://raw.githubusercontent.com/earendil-works/pi/HEAD/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/github/copilot-cli/16604af55c440e9e6bac7ea14a6c48c1b0a7e0c9/README.md](https://raw.githubusercontent.com/github/copilot-cli/16604af55c440e9e6bac7ea14a6c48c1b0a7e0c9/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/github/spec-kit/main/docs/guides/evolving-specs.md](https://raw.githubusercontent.com/github/spec-kit/main/docs/guides/evolving-specs.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json](https://raw.githubusercontent.com/github/spec-kit/main/integrations/catalog.json), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md](https://raw.githubusercontent.com/google-antigravity/antigravity-cli/main/CHANGELOG.md), read 2026-12-23 (vendor)
- [https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md](https://raw.githubusercontent.com/kunchenguid/backpass/main/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/README.md](https://raw.githubusercontent.com/mattpocock/skills/main/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/code-review/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/code-review/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/implement-spec/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/implement-spec/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/prototype/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/prototype/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/to-spec/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/to-spec/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/to-tickets/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/to-tickets/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/triage/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/triage/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/wayfinder/SKILL.md](https://raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/wayfinder/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/obra/superpowers/HEAD/RELEASE-NOTES.md](https://raw.githubusercontent.com/obra/superpowers/HEAD/RELEASE-NOTES.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/obra/superpowers/refs/heads/main/skills/brainstorming/SKILL.md](https://raw.githubusercontent.com/obra/superpowers/refs/heads/main/skills/brainstorming/SKILL.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/ruvnet/claude-flow/HEAD/docs/STATUS.md](https://raw.githubusercontent.com/ruvnet/claude-flow/HEAD/docs/STATUS.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/ruvnet/claude-flow/HEAD/plugins/ruflo-adr/README.md](https://raw.githubusercontent.com/ruvnet/claude-flow/HEAD/plugins/ruflo-adr/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/ruvnet/ruflo/HEAD/docs/USERGUIDE.md](https://raw.githubusercontent.com/ruvnet/ruflo/HEAD/docs/USERGUIDE.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/ruvnet/ruflo/main/README.md](https://raw.githubusercontent.com/ruvnet/ruflo/main/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/ruvnet/ruflo/main/plugins/ruflo-sparc/README.md](https://raw.githubusercontent.com/ruvnet/ruflo/main/plugins/ruflo-sparc/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/xai-org/grok-build/main/README.md](https://raw.githubusercontent.com/xai-org/grok-build/main/README.md), read 2026-12-30 (vendor)
- [https://raw.githubusercontent.com/yeachan-heo/oh-my-claudecode/HEAD/skills/ralph/SKILL.md](https://raw.githubusercontent.com/yeachan-heo/oh-my-claudecode/HEAD/skills/ralph/SKILL.md), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/@earendil-works/pi-coding-agent](https://registry.npmjs.org/@earendil-works/pi-coding-agent), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/@github/copilot](https://registry.npmjs.org/@github/copilot), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/@google/gemini-cli](https://registry.npmjs.org/@google/gemini-cli), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/@pimzino/spec-workflow-mcp](https://registry.npmjs.org/@pimzino/spec-workflow-mcp), read 2026-12-23
- [https://registry.npmjs.org/@tessl/cli](https://registry.npmjs.org/@tessl/cli), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/backpass](https://registry.npmjs.org/backpass), read 2026-12-30 (vendor)
- [https://registry.npmjs.org/oh-my-claude-sisyphus](https://registry.npmjs.org/oh-my-claude-sisyphus), read 2026-12-30 (vendor)
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-diagram](https://tessl.io/registry/skills/github/Wirasm/prp/prp-diagram), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-implement--prp-implement](https://tessl.io/registry/skills/github/Wirasm/prp/prp-implement--prp-implement), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-loop](https://tessl.io/registry/skills/github/Wirasm/prp/prp-loop), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-plan](https://tessl.io/registry/skills/github/Wirasm/prp/prp-plan), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-prd](https://tessl.io/registry/skills/github/Wirasm/prp/prp-prd), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-prd/review](https://tessl.io/registry/skills/github/Wirasm/prp/prp-prd/review), read 2026-12-30
- [https://tessl.io/registry/skills/github/Wirasm/prp/prp-review](https://tessl.io/registry/skills/github/Wirasm/prp/prp-review), read 2026-12-30
- [https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/deep-interview](https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/deep-interview), read 2026-12-30
- [https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/project-session-manager](https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/project-session-manager), read 2026-12-30
- [https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/team](https://tessl.io/registry/skills/github/Yeachan-Heo/oh-my-claudecode/team), read 2026-12-30
- [https://tessl.io/registry/skills/github/affaan-m/ECC/autonomous-loops](https://tessl.io/registry/skills/github/affaan-m/ECC/autonomous-loops), read 2026-12-30
- [https://tessl.io/registry/skills/github/affaan-m/ECC/browser-qa](https://tessl.io/registry/skills/github/affaan-m/ECC/browser-qa), read 2026-12-30
- [https://tessl.io/registry/skills/github/affaan-m/ECC/intent-driven-development](https://tessl.io/registry/skills/github/affaan-m/ECC/intent-driven-development), read 2026-12-30
- [https://tessl.io/registry/skills/github/affaan-m/ECC/product-capability](https://tessl.io/registry/skills/github/affaan-m/ECC/product-capability), read 2026-12-30
- [https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor](https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor), read 2026-12-30
- [https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-implement](https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-implement), read 2026-12-30
- [https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-new-track](https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-new-track), read 2026-12-30
- [https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-review](https://tessl.io/registry/skills/github/gemini-cli-extensions/conductor/conductor-review), read 2026-12-30
- [https://tessl.io/registry/tessl-labs/spec-driven-development](https://tessl.io/registry/tessl-labs/spec-driven-development), read 2026-12-30 (vendor)
- [https://tessl.io/registry/tessl-labs/spec-driven-development/2.0.1/files/docs/spec-format.md](https://tessl.io/registry/tessl-labs/spec-driven-development/2.0.1/files/docs/spec-format.md), read 2026-12-30 (vendor)
- [https://tessl.io/registry/tessl-labs/spec-driven-development/files/index.md](https://tessl.io/registry/tessl-labs/spec-driven-development/files/index.md), read 2026-12-30 (vendor)
- [https://tessl.io/registry/tessl-labs/spec-driven-development/files/skills/work-review/SKILL.md](https://tessl.io/registry/tessl-labs/spec-driven-development/files/skills/work-review/SKILL.md), read 2026-12-30 (vendor)
- [https://tessl.io/registry/tessl-labs/spec-driven-development/files/spec-styleguide.md](https://tessl.io/registry/tessl-labs/spec-driven-development/files/spec-styleguide.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/README.md](https://unpkg.com/@earendil-works/pi-coding-agent/README.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/cli.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/cli.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/configuration.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/configuration.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/extensions.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/extensions.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/how-pi-works.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/how-pi-works.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/index.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/index.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/packages.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/packages.md), read 2026-12-30 (vendor)
- [https://unpkg.com/@earendil-works/pi-coding-agent/docs/usage.md](https://unpkg.com/@earendil-works/pi-coding-agent/docs/usage.md), read 2026-12-30 (vendor)
- [https://unpkg.com/ecc-universal@2.2.3/AGENTS.md](https://unpkg.com/ecc-universal@2.2.3/AGENTS.md), read 2026-12-30 (vendor)
- [https://unpkg.com/task-master-ai@0.43.0/dist/assets/AGENTS.md](https://unpkg.com/task-master-ai@0.43.0/dist/assets/AGENTS.md), read 2026-12-30 (vendor)
- [https://vibehackers.io/claude-code/agents/analyst-yeachan-heo](https://vibehackers.io/claude-code/agents/analyst-yeachan-heo), read 2026-12-30
- [https://www.gradually.ai/en/codex-statistics/](https://www.gradually.ai/en/codex-statistics/), read 2026-12-30
- [https://www.skills.sh/mattpocock/skills/grilling](https://www.skills.sh/mattpocock/skills/grilling), read 2026-12-30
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
