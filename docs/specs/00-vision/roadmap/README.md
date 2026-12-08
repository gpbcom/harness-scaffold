🏠 [Harness-Scaffold specifications](../../README.md) › 🎯 [Vision](../README.md) › 🛣️ Roadmap

# 🛣️ Roadmap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

The roadmap is proposed (Proposed) from the founding interview: eleven phases, P0 to P10, built in the order their
dependencies need, the last one moving SimpleERP onto the engine
([D26](../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)). Each ticket is `T<phase>.<nn>` and is worked
with the harness method itself: written, planned, approved, run, reviewed, committed once. Sprints are ordering groups
with no fixed length or dates: as many tickets run at once as the start rule and the machine allow, under the team's
cap ([D33](../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Until the engine runs its own tickets
after P5, Harness-Scaffold is built with a copy of SimpleERP's harness
([D34](../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

## Phases

| Phase | Name | Delivers | Capabilities | Epics | Tickets |
|---|---|---|---|---|---|
| P0 | [Foundations](phases/01-p0-foundations.md) | The repository, its rules and CI on three operating systems, the engine's core, the terminal kit and a first frozen binary | T1, T9 (foundations of T10 and T11) | 4 | 11 |
| P1 | [Managed files and AI coding tools](phases/02-p1-managed-files-and-ai-tools.md) | Generated files that stay managed and upgradable, at project or global scope, for Claude Code, Codex, Gemini CLI and Cursor | F3, T5, T7, T13 | 3 | 12 |
| P2 | [Language packs and project setup](phases/03-p2-language-packs-and-init.md) | `hscaffold init` sets up an empty Python, TypeScript or mixed project step by step, and replays from `harness.yaml`, and the requirements interview defines what the project needs | F1, F11, T2 | 3 | 12 |
| P3 | [Rules and specifications](phases/04-p3-rules-and-specifications.md) | Rules with their enforcers rendered for each AI coding tool, the specifications module with its templates, checks and retro-specs, and the mock-ups and screenshots of graphical interfaces | F4, F7, F10, T12, T13 | 3 | 13 |
| P4 | [Git hosts, project management and credentials](phases/05-p4-git-hosts-project-management-and-credentials.md) | The adapters of GitHub, GitLab, Bitbucket and plain Git, of GitHub Projects, Jira and GitLab boards, and the keyring | T3, T4, T8 | 3 | 11 |
| P5 | [Orchestrator and tickets](phases/06-p5-orchestrator-and-tickets.md) | Tickets planned and run by agents in parallel through any AI coding tool's headless mode, verified, reviewed and committed once, and the specifications generated from the interview record | F5, F11 (UC-F4-04), T6 | 3 | 14 |
| P6 | [Board, GitFlow and release](phases/07-p6-board-gitflow-and-release.md) | The board kept in step with the tickets on every project-management tool, GitFlow with automerge, the release, and several people working together | F6, F9 | 4 | 13 |
| P7 | [Project adoption](phases/08-p7-project-adoption.md) | `hscaffold adopt` installs the harness on an existing project, its rules extracted from four sources and confirmed, and its screens reverse engineered | F2, F10, T12 | 3 | 10 |
| P8 | [QA persona fleet](phases/09-p8-qa-persona-fleet.md) | A generic QA persona fleet that tests a product black-box from its specifications, with deterministic verdicts | F8 | 1 | 7 |
| P9 | [Distribution, documentation and 1.0](phases/10-p9-distribution-and-documentation.md) | Every install channel, the user manual and the technical documentation, and the 1.0 release | T10, T11 | 3 | 12 |
| P10 | [SimpleERP on Harness-Scaffold](phases/11-p10-simpleerp-on-harness-scaffold.md) | SimpleERP's harness replaced by the engine, with no redundant code left, and a real ticket run end to end | All | 1 | 5 |

**Total: 11 phases, 120 tickets.**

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
    P9 --> P10[P10 SimpleERP on Harness-Scaffold]
```

## Epics and tickets

### P0 Foundations

- **E0.1 Repository and rules:** T0.01 Repository layout, uv workspace and Apache-2.0 licence · T0.02 Coding rules of SimpleERP's AGENT.md and their convention tests · T0.03 CI on Windows, macOS and Linux · T0.04 Bootstrap harness to build Harness-Scaffold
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
- **E2.3 Requirements interview:** T2.10 Question catalogue of the requirements interview, functional and technical, and its coverage of SimpleERP · T2.11 Interview skill rendered for each AI coding tool, writing `INTERVIEW.md` · T2.12 Interview check, resume, and the technical answers carried into `harness.yaml`

### P3 Rules and specifications

- **E3.1 Rules and enforcement:** T3.01 Rule index, rule pages and enforcement registry · T3.02 Rules rendered for each AI coding tool · T3.03 Hooks that format and check edited files, per language pack · T3.04 Byte budget of what every session loads · T3.13 Hook catalogue: Git and ownership guards, session sync, CI role guard and status line
- **E3.2 Specifications:** T3.05 Specifications folder from the templates · T3.06 Page creation with its next free ID · T3.07 Specification checks: sections, IDs, links, navigation · T3.08 Retro-specs: inventory per language pack, coverage and gate
- **E3.3 UI mock-ups and screenshots:** T3.09 Graphical interfaces declared and GUI screen specifications · T3.10 HTML mock-ups of every screen state from the screen, entity and persona specifications · T3.11 Screenshots of the mock-ups per device and theme · T3.12 Mock-up and screenshot checks

### P4 Git hosts, project management and credentials

- **E4.1 Credentials:** T4.01 Credentials in the OS keyring, overridden by environment variables
- **E4.2 Git hosts:** T4.02 Git host adapter interface · T4.03 GitHub adapter · T4.04 GitLab adapter · T4.05 Bitbucket adapter · T4.06 Plain Git adapter · T4.07 CI pipeline per Git host
- **E4.3 Project management:** T4.08 Project-management adapter interface · T4.09 GitHub Projects adapter · T4.10 Jira adapter · T4.11 GitLab issues and boards adapter

### P5 Orchestrator and tickets

- **E5.1 Orchestrator:** T5.01 Task graph and waves · T5.02 Agent runs through each AI coding tool's headless mode · T5.03 Worktrees and hand-offs · T5.04 Run journal and resume · T5.05 Progress report every two minutes
- **E5.2 Tickets:** T5.06 Open and plan a ticket · T5.07 Run and integrate a ticket · T5.08 Done check from the language packs · T5.09 Review and the person's push approval · T5.10 Finish: one commit and its pull request · T5.11 Groups of tickets and the start rule · T5.12 Timings, tokens and the efficiency report
- **E5.3 Specifications from the interview:** T5.13 Specifications generated from `INTERVIEW.md` by writer and reviewer agents

### P6 Board, GitFlow and release

- **E6.1 Board:** T6.01 Board created from the roadmap · T6.02 Cards moved as tickets progress · T6.03 Board in the terminal
- **E6.2 GitFlow and release:** T6.04 Publish a branch with its automerge pull request · T6.05 Branch verdicts and prune · T6.06 Release with its changelog and notes · T6.07 Customer issue forms and the approval label
- **E6.3 Working as a team:** T6.08 People and their approval roles · T6.09 Claim a ticket · T6.10 Start rule across every person's tickets · T6.11 Approvals by the people named for them · T6.12 Everyone's work in progress

### P7 Project adoption

- **E7.1 Extraction:** T7.01 Scan of an existing project · T7.02 Rules of the AI coding tool instructions · T7.03 Rules of the linter and formatter configuration · T7.04 What CI, hooks and branch protection enforce · T7.05 Code conventions inferred by an agent
- **E7.2 Adoption:** T7.06 Review and confirmation of the proposed rules · T7.07 Installation on the adopted project, with backups
- **E7.3 Screens of an existing application:** T7.08 Screens of a running application found · T7.09 Screenshots of an existing application · T7.10 Screen specifications drawn from the code and the screenshots

### P8 QA persona fleet

- **E8.1 Fleet:** T8.01 Fleet contracts · T8.02 Personas from the specifications · T8.03 Scenarios of a release · T8.04 Isolated runner · T8.05 Deterministic verdicts · T8.06 Reports and bugs filed through the project-management adapter · T8.07 Replay of a reported bug

### P9 Distribution, documentation and 1.0

- **E9.1 Distribution:** T9.01 Binaries for every platform · T9.02 PyPI package · T9.03 Homebrew tap · T9.04 winget and Scoop · T9.05 Install scripts · T9.06 Checksums and signing · T9.07 One release pipeline for every channel
- **E9.2 Documentation:** T9.08 User manual · T9.09 Technical documentation and guides to write a pack or an adapter · T9.10 Documentation site published at each release · T9.11 README with the owner's logo
- **E9.3 Release:** T9.12 Release 1.0

### P10 SimpleERP on Harness-Scaffold

- **E10.1 Migration:** T10.01 SimpleERP's harness mapped to `harness.yaml` and overrides · T10.02 Adoption run on SimpleERP and its review · T10.03 `erp_harness` replaced by the engine, its redundant code removed · T10.04 QA fleet of SimpleERP moved onto F8 · T10.05 A real SimpleERP ticket run end to end on the engine

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 🗓️ |  | [Phases](phases/README.md) | 🔄 |

---

⬅️ [Glossary](../glossary.md) · ⬆️ [Up](../README.md)
