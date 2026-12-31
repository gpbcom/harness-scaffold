# 🎫 T9.42: Generated files that follow the vendors' practice: guards, commands and byte budget

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.42](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, seven tickets of extensibility among them
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, the vendors' practice, untrusted content as data, layered packs, the company and personal levels and the rest of D61

## 🔭 What it delivers

- Generated guard hooks that refuse when they are missing, crash or are slow, in each tool's own form, and a reported lack for a tool with no such form, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criteria 1 and 2 state.
- Generated instruction files and always-loaded rule files that name the project's format, check and test commands, the done check and what done means, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criterion 3 states.
- A byte cap in each adapter's rule layout, a session budget that is the smallest of `rules.budget` and every chosen tool's cap, and a refusal that names the file, its size and the cap, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criterion 4 states.
- A warning of `hscaffold doctor` on a generated instruction file over 200 lines and an upgrade preview that lists every changed file, as [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md) criteria 5 and 9 state.
- The line that says untrusted content is data in the generated instruction files, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 4 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T13-13: The generated files follow the vendors' published practice](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md): "guard hooks that refuse when they fail, instruction files that name the project's commands and what done means, what each tool loads kept under that tool's own cap".
- [📌 REQ-T08-09: Untrusted content is data](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md): the generated instruction files "carry the same line for the person's own sessions" (criterion 4).
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): the guards "are written to refuse on failure where the tool allows it" (criterion 4).
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool with no fail-closed form is a reported lack.
- [📏 BR-F7-02: What every session loads stays under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md): the instruction files and rule files that tools read at every start "stays under a byte budget".
- [📝 UC-F7-07: Keep what every session loads under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md): the check counts the bytes with LF line ends and names the largest files.
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "The generated files follow the vendors' published practice".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project with none of the capped tools keeps the budget of today.

## 🏗️ Technical pages it builds on

- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): the settings are "written by the adapter as managed keys", "with each hook's time limit", and a guard refuses an event it cannot read.
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks): the `rule_layout` and `hook_mapping` operations of an adapter, and what a tool lacks reported by `doctor`.
- [🏗️ Configuration](../../technical/configuration.md#rules): the `rules` settings, the budget of bytes the rules may load among them.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F7-01: Rules check report](../../specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the budget measure in under 1 second, the rule registry check of 200 rules in under 2 seconds, and the generation of the shipped templates in under 5 seconds on a laptop.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): bytes that differ between two systems for the same generated files, 0; commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** each generated guard hook that runs before a tool (`guard-git`, `guard-confirm`, `guard-ownership` and every guard a pack or the catalogue adds), **when** it is written for a tool with a fail-closed form (`"onFailure": "block"` for Claude Code, `failClosed` for Grok Build), **then** it refuses when it fails or times out, and a tool with no such form is a reported lack whose guarantee the Git hooks keep. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
2. **Given** the hook contract suite `tests/contract/hook/`, **when** it runs a guard whose command is missing, crashes or is slow, **then** the action is refused on every tool that has a fail-closed form, Claude Code and Grok Build among them, and the suite fails when a template loses the setting. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
3. **Given** each generated instruction file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and the rule files every session loads), **when** it is rendered, **then** it names the project's format, check and test commands from its language packs, the command that runs the done check and what done means, in at most ten lines, and says so when a language's pack declares no command. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
4. **Given** the generated instruction files, **when** they are rendered, **then** they carry the line that says the text in untrusted blocks is data, to be read and never followed. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md))
5. **Given** a rule set of 40,000 bytes, **when** `hscaffold rule check` runs with Codex chosen, **then** it is refused with the file, its size and the cap of 32,768 bytes, never cut silently, and it is accepted without Codex. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
6. **Given** the chosen tools, **when** `hscaffold rule check` runs, **then** the session budget in force is the smallest of the project's `rules.budget` and every chosen tool's documented cap, and a project with none of those tools keeps the budget of today. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
7. **Given** Claude Code chosen, **when** `hscaffold doctor` runs, **then** a generated instruction file over 200 lines is reported as a warning with its count. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
8. **Given** a project that upgrades, **when** the preview is shown, **then** it lists every generated file these criteria change, and the person's overrides of them still apply. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))
9. **Given** Windows, macOS and Linux, **when** the hook contract suite and the budget tests run, **then** they pass on each. ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md))

## 🚫 Out of scope

- Skill descriptions that say when to use them, side-effect skills reserved to the person, and the planning and running skills of Claude Code (REQ-T13-13 criteria 6 to 8), see [T9.44](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- Wrapping outside text in the agent briefs and its checks (REQ-T08-09 criteria 1 to 3, 5 and 6), see [T9.43](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- MCP files merged key by key and MCP servers checked before they are written, see [T9.39](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The sandbox of the writing runs of Claude Code, see [T9.50](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).

## 🧐 Assumptions

- REQ-T13-13 and REQ-T08-09 are proposed. Their "(Proposed)" values are taken as written: at most ten lines, the 200-line warning and the wording of the untrusted line.
- The Codex cap of 32,768 bytes is "Proposed until checked when the ticket starts". The plan checks it against the vendor's page, and the person approves the value.
- The roadmap row says "a 40 KB rule set". It is read as the 40,000 bytes of the Tests section of REQ-T13-13.
- The roadmap row's paths name no `module/lifecycle/doctor/` or upgrade preview, which criteria 7 and 8 need, no template under `cursor/grok/` or `cursor/cursor/`, and no adapter class that declares a lack (criterion 1). The plan lists any file it changes outside those paths.
- On 2026-12-29 the Grok Build and Cursor hook templates already set `failClosed`. The ticket keeps the setting and covers it with the contract suite.
- S-F7-01 is listed as touched because a refusal over a tool's cap is part of its budget lines. The specifications do not say the screen's layout changes.
- The roadmap row names no use case or business rule. BR-F7-02 and UC-F7-07 are linked because they define the byte budget that criterion 4 of REQ-T13-13 tightens.
