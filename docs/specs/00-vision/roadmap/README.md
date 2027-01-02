🏠 [Harness-Scaffold specifications](../../README.md) › 🎯 [Vision](../README.md) › 🛣️ Roadmap

# 🛣️ Roadmap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

The roadmap is proposed (Proposed) from the founding interview: eleven phases, P0 to P10, built in the order their
dependencies need, the last one moving the project the engine was extracted from onto the engine
([D26](../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)). Each ticket is `T<phase>.<nn>` and is worked
with the harness method itself: written, planned, approved, run, reviewed, committed once. Each ticket names its real
prerequisites, the tickets that build what it uses, in the ticket graph ([D48](../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)), and a sprint only groups tickets for
reading: a ticket starts as soon as its prerequisites are merged and the start rule allows it, as many at once as the
machine allows, under the team's cap ([D33](../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)).
Until the engine runs its own tickets
after P5, Harness-Scaffold is built with a copy of the source project's harness
([D34](../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

## 🛣️ Phases

| Phase | Name | Delivers | Capabilities | Epics | Tickets |
|---|---|---|---|---|---|
| P0 | [Foundations](phases/01-p0-foundations.md) | The repository, its rules and CI on three operating systems, the engine's core, the terminal kit and a first frozen binary | T1, T9 (foundations of T10 and T11) | 4 | 11 |
| P1 | [Managed files and AI coding tools](phases/02-p1-managed-files-and-ai-tools.md) | Generated files that stay managed and upgradable, at project or global scope, for Claude Code, Codex, Gemini CLI and Cursor | F3, T5, T7, T13 | 3 | 12 |
| P2 | [Language packs and project setup](phases/03-p2-language-packs-and-init.md) | `hscaffold init` sets up an empty Python, TypeScript or mixed project step by step, and replays from `harness.yaml`, and the requirements interview defines what the project needs | F1, F11, T2 | 3 | 13 |
| P3 | [Rules and specifications](phases/04-p3-rules-and-specifications.md) | Rules with their enforcers rendered for each AI coding tool, the specifications module with its templates, checks and retro-specs, and the mock-ups and screenshots of graphical interfaces | F4, F7, F10, T12, T13 | 6 | 38 |
| P4 | [Git hosts, project management and credentials](phases/05-p4-git-hosts-project-management-and-credentials.md) | The adapters of GitHub, GitLab, Bitbucket and plain Git, of GitHub Projects, Jira and GitLab boards, and the keyring | T3, T4, T8 | 3 | 17 |
| P5 | [Orchestrator and tickets](phases/06-p5-orchestrator-and-tickets.md) | Tickets planned and run by agents in parallel through any AI coding tool's headless mode, verified, reviewed and committed once, and the specifications generated from the interview record | F5, F11 (UC-F4-04), T6 | 4 | 31 |
| P6 | [Board, GitFlow and release](phases/07-p6-board-gitflow-and-release.md) | The board kept in step with the tickets on every project-management tool, GitFlow with automerge, the release, and several people working together | F6, F9 | 4 | 16 |
| P7 | [Project adoption](phases/08-p7-project-adoption.md) | `hscaffold adopt` installs the harness on an existing project, its rules extracted from four sources and confirmed, and its screens reverse engineered | F2, F10, T12 | 3 | 11 |
| P8 | [QA persona fleet](phases/09-p8-qa-persona-fleet.md) | A generic QA persona fleet that tests a product black-box from its specifications, with deterministic verdicts | F8 | 1 | 7 |
| P9 | [Distribution, documentation and 1.0](phases/10-p9-distribution-and-documentation.md) | Every install channel, the user manual and the technical documentation, one path for every agent call, Claude Desktop and ChatGPT Desktop, the engine extensible at every level with the bootstrap harness's improvements and optional releases, its promotion, no model field a dictionary, faster tickets with the same gates, every command in the catalogue and specifications that follow the code, a project moved with its specifications and its open tickets, every stage whatever the harness and the AI tool, and the 1.0.0 release | T10, T11 (T1 to T8, T12, T13, F2, F3, F4, F5, F6) | 13 | 89 |
| P10 | [The source project on Harness-Scaffold](phases/11-p10-simpleerp-on-harness-scaffold.md) | The source project's harness replaced by the engine with no stop of its work, its open tickets carried over and its specifications converted, with no redundant code left, and a real ticket run end to end | All | 1 | 7 |

**Total: 11 phases, 45 epics, 252 tickets.**

```mermaid
flowchart LR
    P0[P0 Foundations] --> P1[P1 Managed files and AI tools]
    P0 --> P2[P2 Language packs and init]
    P1 --> P2
    P2 --> P3[P3 Rules and specifications]
    P0 --> P4[P4 Git hosts, PM and credentials]
    P3 --> P5[P5 Orchestrator and tickets]
    P4 --> P5
    P5 --> P6[P6 Board, GitFlow and release]
    P5 --> P7[P7 Project adoption]
    P3 --> P7
    P5 --> P8[P8 QA persona fleet]
    P6 --> P9[P9 Distribution, docs and 1.0]
    P7 --> P9
    P8 --> P9
    P9 --> P10[P10 The source project on Harness-Scaffold]
```

## 🎫 Epics and tickets

### P0 Foundations

- **E0.1 Repository and rules:** T0.01 Repository layout, uv workspace and Apache-2.0 licence · T0.02 Coding rules of the source project's AGENT.md and their convention tests · T0.03 CI on Windows, macOS and Linux · T0.04 Bootstrap harness to build Harness-Scaffold
- **E0.2 Engine core:** T0.05 Package, entry point and `hscaffold --version` · T0.06 `harness.yaml` model and its validation · T0.07 Registry of language packs and adapters · T0.08 Logging and error messages
- **E0.3 Terminal and packaging:** T0.09 Terminal kit: theme, prompts, progress bars, plain and non-interactive output · T0.10 First frozen binary built by cx_Freeze on the three operating systems
- **E0.4 Documentation base:** T0.11 README skeleton with the logo placeholder, and the MkDocs Material site skeleton

### P1 Managed files and AI coding tools

- **E1.1 Managed files:** T1.01 Template rendering · T1.02 Manifest of managed files · T1.03 Overrides folder merged at generation · T1.04 Drift check of hand-edited files
- **E1.2 AI coding tool adapters:** T1.05 AI coding tool adapter interface and its two scopes · T1.06 Claude Code adapter · T1.07 Codex adapter · T1.08 Gemini CLI adapter · T1.09 Cursor adapter · T1.11 Settings of each AI coding tool, managed key by key, and its whole folder accounted for · T1.12 Antigravity CLI adapter
- **E1.3 Lifecycle commands:** T1.10 `upgrade`, `uninstall` and `doctor`

### P2 Language packs and project setup

- **E2.1 Language packs:** T2.01 Language pack interface · T2.02 Python pack: uv, ruff, mypy, pytest · T2.03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright · T2.04 Several packs in one repository
- **E2.2 Setup wizard:** T2.05 Wizard steps and their prompts · T2.06 Summary and `harness.yaml` written · T2.07 Generation of the skeleton and the harness with progress bars · T2.08 Replay from `harness.yaml` with no question · T2.09 Resume of an interrupted setup · T2.13 The `init` command wired end to end, with the resume
- **E2.3 Requirements interview:** T2.10 Question catalogue of the requirements interview, functional and technical, and its coverage of the source project · T2.11 Interview skill rendered for each AI coding tool, writing `INTERVIEW.md` · T2.12 Interview check, resume, and the technical answers carried into `harness.yaml`

### P3 Rules and specifications

- **E3.1 Rules and enforcement:** T3.01 Rule index, rule pages and enforcement registry · T3.02 Rules rendered for each AI coding tool · T3.03 Hooks that format and check edited files, per language pack · T3.04 Byte budget of what every session loads · T3.13 Hook catalogue: Git and ownership guards, session sync, CI role guard and status line · T3.23 Rules in any language: rule files, enforcer kinds and their examples · T3.24 Structural rules through a multi-language syntax-tree engine · T3.25 A rule added from the chat · T3.26 Rule packs, rules turned off with their reason, and adoption backlogs · T3.31 The common layer for any AI coding tool: `AGENTS.md` and Agent Skills
- **E3.2 Specifications:** T3.05 Specifications folder from the templates · T3.06 Page creation with its next free ID · T3.07 Specification checks: sections, IDs, links, navigation · T3.08 Retro-specs: inventory per language pack, coverage and gate
- **E3.3 UI mock-ups and screenshots:** T3.09 Graphical interfaces declared and GUI screen specifications · T3.10 HTML mock-ups of every screen state from the screen, entity and persona specifications · T3.11 Screenshots of the mock-ups per device and theme · T3.12 Mock-up and screenshot checks
- **E3.4 Bootstrap harness V2:** T3.14 Fix routing: blocking findings reach their owners, unfinished agents retried · T3.15 The done check's verdict file, and the last worktree of a task kept · T3.16 Progress report states and turn counts · T3.17 A verified assignee before a ticket is planned or run · T3.18 The plan written from the planner's answer, and approvals never silent · T3.19 Board moves update the tickets that waited on them · T3.20 Workflow constants and agent tiers as provider-neutral data · T3.21 Credit check shared by the repositories of the machine · T3.22 Finish and refresh rebuild a ticket's commits on `origin/develop`
- **E3.5 Specification safety checks:** T3.32 Clarification questions in place of refusals · T3.33 Wording rules and measurable quality words · T3.34 Glossary and terminology drift · T3.35 What a change touches: `spec impact` · T3.36 Contradictions across the specifications · T3.37 Change proposals as deltas, opt-in
- **E3.6 Packs, upgrades and approvals:** T3.27 Packs from a Git repository, versioned, signed and pinned · T3.28 A generic language pack · T3.29 Three-way merge of an overridden managed file at upgrade · T3.30 Every write approved by the person, never into the engine's own repository

### P4 Git hosts, project management and credentials

- **E4.1 Credentials:** T4.01 Credentials in the OS keyring, overridden by environment variables · T4.16 Skills and hooks scanned before they are written
- **E4.2 Git hosts:** T4.02 Git host adapter interface · T4.03 GitHub adapter · T4.04 GitLab adapter · T4.05 Bitbucket adapter · T4.06 Plain Git adapter · T4.07 CI pipeline per Git host · T4.17 Pipelines of projects with images, an API or front ends
- **E4.3 Project management:** T4.08 Project-management adapter interface · T4.09 GitHub Projects adapter · T4.10 Jira adapter · T4.11 GitLab issues and boards adapter · T4.12 Linear adapter · T4.13 Trello adapter · T4.14 Notion adapter · T4.15 Shortcut adapter

### P5 Orchestrator and tickets

- **E5.1 Orchestrator:** T5.01 Task graph and waves · T5.02 Agent runs through each AI coding tool's headless mode · T5.03 Worktrees and hand-offs · T5.04 Run journal and resume · T5.05 Progress report every two minutes
- **E5.2 Tickets:** T5.06 Open and plan a ticket · T5.07 Run and integrate a ticket · T5.08 Done check from the language packs · T5.09 Review and the person's push approval · T5.10 Finish: one commit and its pull request · T5.11 Groups of tickets and the start rule · T5.12 Timings, tokens and the efficiency report · T5.21 Review lenses in parallel · T5.22 Plan questions: `covers`, the data model and the Compose file · T5.23 A verified assignee before a ticket is planned or run · T5.24 Fix routing, retries and the verdict file · T5.25 Progress states, turn counts and what each step ran on · T5.27 Parity with the bootstrap harness · T5.30 The icons of every generated document, from one list · T5.31 This repository's specification and ticket pages restyled from the icon list
- **E5.3 Specifications from the interview:** T5.13 Specifications generated from `INTERVIEW.md` by writer and reviewer agents · T5.28 Interview facilitation: panel, elicitation, PRFAQ and three bands · T5.29 The data model drafted from the personas and entities, and enforced
- **E5.4 Workflows as data:** T5.15 Workflow packs: step kinds, the pack schema and the `default` pack · T5.16 One model catalogue per provider, and generic reasoning levels · T5.17 Provider neutrality checked on every adapter · T5.18 The `quick` and `thorough` packs, chosen per ticket · T5.19 Workflow commands: update, new, check and explain · T5.20 Agent kinds routed to several AI coding tools · T5.26 An adapter for an open, multi-provider coding agent

### P6 Board, GitFlow and release

- **E6.1 Board:** T6.01 Board created from the roadmap · T6.02 Cards moved as tickets progress · T6.03 Board in the terminal · T6.14 A card move updates the tickets that waited on it · T6.15 The efficiency report of an epic
- **E6.2 GitFlow and release:** T6.04 Publish a branch with its automerge pull request · T6.05 Branch verdicts and prune · T6.06 Release with its changelog and notes · T6.07 Customer issue forms and the approval label · T6.16 Open pull requests rebased after a merge
- **E6.3 Working as a team:** T6.08 People and their approval roles · T6.09 Claim a ticket · T6.10 Start rule across every person's tickets · T6.11 Approvals by the people named for them · T6.12 Everyone's work in progress
- **E6.4 Commands from the chat:** T6.13 Every harness command a skill of each AI coding tool

### P7 Project adoption

- **E7.1 Extraction:** T7.01 Scan of an existing project · T7.02 Rules of the AI coding tool instructions · T7.03 Rules of the linter and formatter configuration · T7.04 What CI, hooks and branch protection enforce · T7.05 Code conventions inferred by an agent · T7.11 Importers from BMAD and OpenSpec
- **E7.2 Adoption:** T7.06 Review and confirmation of the proposed rules · T7.07 Installation on the adopted project, with backups
- **E7.3 Screens of an existing application:** T7.08 Screens of a running application found · T7.09 Screenshots of an existing application · T7.10 Screen specifications drawn from the code and the screenshots

### P8 QA persona fleet

- **E8.1 Fleet:** T8.01 Fleet contracts · T8.02 Personas from the specifications · T8.03 Scenarios of a release · T8.04 Isolated runner · T8.05 Deterministic verdicts · T8.06 Reports and bugs filed through the project-management adapter · T8.07 Replay of a reported bug

### P9 Distribution, documentation and 1.0

- **E9.1 Distribution:** T9.01 Binaries for every platform · T9.02 PyPI package · T9.03 Homebrew tap · T9.04 winget and Scoop · T9.05 Install scripts · T9.06 Checksums and signing · T9.07 One release pipeline for every channel · T9.13 A plugin in the AI coding tools' marketplaces · T9.14 Telemetry, opt-in and off by default
- **E9.2 Documentation:** T9.08 User manual · T9.09 Technical documentation and guides to write a pack or an adapter · T9.10 Documentation site published at each release · T9.11 README with the owner's logo
- **E9.3 Release:** T9.12 Release 1.0 · T9.15 The head-to-head against BMAD and OpenSpec · T9.70 Publish 1.0.0
- **E9.4 Agent calls and runnables:** T9.16 Error and retry decorators of `core` · T9.17 One agent kind per role · T9.18 A throwaway worktree for read-only calls · T9.19 The one-shot agent call, with its credit, journal and cost · T9.20 The AI tool adapters tell a rate-limit answer · T9.21 Adoption and QA agent calls on the one-shot call · T9.22 Specification and interview agent calls on the one-shot call · T9.23 Ticket and rule agent calls on the one-shot call · T9.24 The HTTP exchange runnable, asynchronous on httpx · T9.25 The Git host adapters as coroutines · T9.26 The project-management adapters as coroutines · T9.27 The other runnables: telemetry, the QA proxy probe and the packaging commands · T9.28 The rules of the agent calls and the runnables · T9.29 Every agent of a ticket wave takes its credit share · T9.71 No field of a Pydantic model is a dictionary
- **E9.5 Claude Desktop and ChatGPT Desktop:** T9.30 The desktop capabilities of the adapters and the notification sink · T9.31 Pull request comments, answers and a lease push on every Git host · T9.32 The pull request watch, its status and the sorting of comments · T9.33 The comment fixer, through the ticket flow and the person's code review · T9.34 The QA fleet on a pull request's build · T9.35 The read-only `hscaffold` MCP server · T9.36 One plugin bundle for both desktop apps, and the setup skill · T9.37 The skills for the apps' scheduled tasks, and the scheduled mark
- **E9.6 Extensible at every level:** T9.38 Team-owned files and name clashes at adoption · T9.39 MCP and settings files merged key by key, TOML included, and MCP servers checked · T9.40 Pluggable capture · T9.41 The pack index and pack licences · T9.42 Generated files that follow the vendors' practice: guards, commands and byte budget · T9.43 Untrusted content in agent briefs · T9.44 Neutral agent and skill packs rendered into every adapter · T9.45 Layered packs that extend another, with a three-way merge · T9.46 Each step records what shaped its agent · T9.47 Pack kinds for skills, hooks and MCP servers · T9.48 A company level, by source · T9.49 A personal level for the method, on one's own tickets · T9.50 Writing Claude Code runs in the tool's sandbox · T9.51 A replay suite and a plain-session baseline · T9.52 Propose an override upwards
- **E9.7 The bootstrap harness's improvements in the engine:** T9.53 The machine throttle and the heavy checks · T9.54 The watch and the progress report · T9.55 Re-runs and plan checks · T9.56 Blocker claims proved before a file changes hands · T9.57 The start rule and groups · T9.58 The roadmap's parallel plan · T9.59 Review and verdicts · T9.60 Finish and the fix-up commit · T9.61 Git calls, the branch sync and the board refresh · T9.62 Git hooks and agent hooks · T9.63 Lessons and document checks
- **E9.8 Optional releases:** T9.64 Release definitions and their check · T9.65 A release's artefacts, built by the language packs · T9.66 The release note and the flow from a reached step to a published release
- **E9.9 Promotion:** T9.67 The published benchmark · T9.68 The promotional screencast and its render · T9.69 The README links the manual, the benchmark and the screencast · T9.81 The screencast in colour, with every command and its menu
- **E9.10 Faster tickets, same gates:** T9.72 The push run reuses the passing verdict of the ticket's own tree · T9.73 The queues of a run, measured · T9.74 Only what a fix changed, verified between full runs · T9.75 Plans that own every file their tasks need · T9.76 The test job of the generated pipelines split into shards
- **E9.11 Commands and specifications in step with the code:** T9.77 Every command a person runs in the catalogue, and the test that finds one left out · T9.78 The specifications kept in step with the code by every ticket
- **E9.12 Moving a project with its specifications and its tickets:** T9.79 Specifications of any layout converted through a spec profile · T9.80 The open tickets of another harness carried over
- **E9.13 Every stage whatever the harness and the AI tool:** T9.82 The engine's ticket folder set in its configuration · T9.83 Adoption reads the instructions, settings and hooks of every AI tool · T9.84 Every tool's hooks, role guard in CI and status line, or their fallback · T9.85 Structured output, sandbox, tokens, MCP client, rule layout and rate-limit answers on every tool, or their fallback · T9.86 Harness profiles and the generic carry-over · T9.87 BMAD, OpenSpec and any method imported through a spec profile · T9.88 An unknown harness or specification layout found by the scan, its profile drafted by an agent · T9.89 No project named before P10

### P10 The source project on Harness-Scaffold

- **E10.1 Migration:** T10.01 The source project's harness mapped to `harness.yaml` and overrides · T10.02 Adoption run on the source project and its review · T10.03 `<project>_harness` replaced by the engine, its redundant code removed · T10.04 QA fleet of the source project moved onto F8 · T10.05 A real ticket of the source project run end to end on the engine · T10.06 The source project's specifications converted to the engine's format · T10.07 The switch rehearsed on a copy, every open ticket carried over

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 🗓️ |  | [Phases](phases/README.md) | 🔄 |

---

⬅️ [Glossary](../glossary.md) · ⬆️ [Up](../README.md)
