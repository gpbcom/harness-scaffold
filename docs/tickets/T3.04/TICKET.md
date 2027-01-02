# 🎫 T3.04: Byte budget of what every session loads

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The measure of the bytes a session loads (the rule index, the instruction files and the rules those files load), in `src/hscaffold/module/rule/budget/`, as [UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md) describes: bytes as written to the disk, in UTF-8, with LF line ends.
- The check of that measure against a budget kept in the configuration (`rules.budget.session-bytes`, `rules.budget.index-bytes`, `rules.budget.reason`, all Proposed), with a limit for the whole and a smaller one for the index, as [BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) states.
- The budget part of the rules check, in `src/hscaffold/module/rule/check/`: `hscaffold rule check` exits non-zero when the measure goes over the budget and names the largest files, and prints the measure as the last part of [S-F7-01](../../specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).
- The default values of the budget, recorded as an assumption below for the owner to confirm.
- The tests in `tests/module/rule/budget/`.

## 📚 Features, use cases and business rules

- [📝 UC-F7-07 Keep what every session loads under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)
- [📏 BR-F7-02 What every session loads stays under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [📏 BR-F7-04 Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places the measure and the check under `module/rule/`, the command under `command/`, and the layer order they respect.
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): lists `rule budget` among the `rule` subcommands.
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): holds the settings of the `rules` section, where the budget is kept.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the adapters say which files each tool loads at every session.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a measure and a check whose result is a part of the terminal report S-F7-01 (linked above), which is built with the rules check of T3.01; no front end changes.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#statement): the budget measure runs in under 1 second (NFR-PERF-02, Proposed).
- [💻 Platforms](../../specs/05-non-functional/platforms.md): the byte count is the same on Windows, macOS and Linux, line ends counted as LF (NFR-PLAT-04).

## ☑️ Acceptance criteria

1. **Given** a project under both limits, **when** `hscaffold rule check` runs, **then** the measure passes and prints the total and the index size. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
2. **Given** a rule page of 60,000 bytes listed in the index, **when** the check runs, **then** the budget is not exceeded, because pages are not loaded by every session. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
3. **Given** an instruction file that pushes the total over its limit, **when** the check runs, **then** it exits non-zero and names the three largest files with their sizes. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
4. **Given** an index larger than its own limit, **when** the check runs, **then** it fails and names the index. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
5. **Given** a file with CRLF line ends on Windows, **when** its bytes are counted, **then** the count equals the one on Linux for the same text. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
6. **Given** a non-ASCII character in a rule, **when** the bytes are counted, **then** it counts as its UTF-8 bytes. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
7. **Given** a raised budget with a reason in `rules.budget.reason`, **when** the check runs, **then** it passes and prints the reason. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
8. **Given** no budget set, **when** the check runs, **then** the default applies and the check prints that it is the default. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))
9. **Given** a listed file that is missing or cannot be read, **when** the check runs, **then** it fails and names the file and the reason. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md))

## 🚫 Out of scope

- The rule index, pages and enforcement registry, and the rest of the rules check, see [T3.01](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The rules rendered into each tool's instruction file, which the budget measures, see [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The hooks, see [T3.03](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The common layer `AGENTS.md`, which must stay within the same budget, see [T3.31](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The budget values are not settled by the specifications. The only figures stated are the source project's, 48,500 bytes for everything loaded and 12,000 for the index (UC-F7-07, BR-F7-02). They are taken as the default of the configuration, as the most conservative option, for the owner to confirm (phase P3, risk "The byte budget has no agreed value").
- The keys `rules.budget.session-bytes`, `rules.budget.index-bytes` and `rules.budget.reason`, and the command `hscaffold rule budget`, are Proposed in UC-F7-07, taken as written.
- A budget kept per tool (alternative flow 3b of UC-F7-07) is Proposed and not built here: one total and one index limit.
- Which files each tool loads at every session comes from the adapters of P1 (UC-F7-07); this ticket reads their answer and does not decide it.
- The exit code for an unreadable registry (2) is Proposed in S-F7-01 and belongs to T3.01, not to this ticket.
