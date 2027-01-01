# 🎫 T9.50: Writing Claude Code runs in the tool's sandbox

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.50](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S29](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29), no fixed dates (sprints are ordering groups): the pull request watch, the company level, the sandbox, and the flow from a reached step to a published release
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, the vendors' practice, untrusted content as data, layered packs, the company and personal levels, the sandbox and the rest of D61

## 🔭 What it delivers

- Claude Code agent runs that may edit, write or run a shell command started with the tool's own Bash sandbox turned on for that run only, writes limited to the agent's worktree and the tool's temporary folder, while the planner and the reviewer stay read-only by their tool list, as [REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) criteria 1 and 3 state.
- The network of such a run limited to the project's Git host and the package indexes that the chosen language packs declare, as [REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) criterion 2 states.
- A sandbox that cannot run reported at the start of the run and in `hscaffold doctor`, the run going on under today's guards, or refused with `orchestrator.sandbox: required`, as [REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) criterion 4 states.
- A command blocked by the sandbox recorded in the journal as a hook refusal is recorded, as [REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) criterion 5 states.
- The person's own interactive sessions left untouched, `hscaffold doctor` saying whether the sandbox is on for them and the user manual saying how to turn it on, as [REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) criterion 6 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T13-15: Writing Claude Code runs go through the tool's sandbox](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): "it must turn on the tool's own Bash sandbox for that run, writes limited to the agent's worktree and the network to the hosts the run needs".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "writing Claude Code runs go through its sandbox".
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): the adapter "must report the lack, to the person, in the doctor report, the preview and the start of a run".
- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): a command blocked by the sandbox is recorded in the journal "as a hook refusal is recorded" (REQ-T13-15 criterion 5).
- [📌 REQ-T13-04: Personal settings are never written into the project](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md): the engine "must never write a person's local settings file at project scope".

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `headless_command(request)` returns the argument list, the environment, the working folder and the standard input of one run.
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks): how an adapter declares a lack and how `hscaffold doctor` prints it with its replacement.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): the `orchestrator` section of `harness.yaml`, where `orchestrator.sandbox` is read.

## 🖥️ Screens touched

- [🖥️ S-F3-02: Doctor report](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a Claude Code agent run that may edit, write or run a shell command, **when** the adapter starts it, **then** it passes the sandbox settings to that run only, through the tool's documented way of giving settings to one headless run, with writes allowed in the agent's worktree and the tool's temporary folder only. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md))
2. **Given** the run's network, **when** the sandbox settings are written, **then** the hosts allowed are the project's Git host and the package indexes the chosen language packs declare, and nothing else. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md))
3. **Given** a run of the planner or the reviewer, **when** it starts, **then** it stays read-only by its tool list, as today. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md))
4. **Given** Windows without WSL2, a Linux without the sandbox's packages, or a sandbox that fails to start, **when** a writing run starts, **then** the lack is reported at the start of the run and in `hscaffold doctor` and the run goes on under the guards of today, and with `orchestrator.sandbox: required` the run is refused instead. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
5. **Given** a command blocked by the sandbox, **when** the agent's run ends, **then** the journal records it as a hook refusal is recorded. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md))
6. **Given** the person's own interactive sessions, **when** the harness is installed, **then** the project's settings file does not turn the sandbox on, `hscaffold doctor` says whether it is on and the user manual says how to turn it on. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), [REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md))
7. **Given** a project with none of the new keys, **when** tickets run on Linux or macOS with the sandbox available, **then** the same tests pass as before, with the sandbox on. ([REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md))

## 🚫 Out of scope

- Guard hooks that refuse when they fail and the other guards of the generated files, see [T9.42](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Wrapping outside text in the agent briefs, see [T9.43](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The checks of MCP servers before they are written, see [T9.39](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T13-15 is proposed. Its "(Proposed)" values are taken as written: `--settings`, the list of package indexes in each pack's data, and the key `orchestrator.sandbox: required`.
- REQ-T13-15 says `--settings` is checked when the ticket starts. The plan checks it, and the settings keys it writes, against the vendor's documentation, and the person approves the result.
- The specifications name no other value of `orchestrator.sandbox` than `required`. An absent key is read as the default behaviour of criterion 4, and no further value is added.
- The roadmap row's paths name no language pack data (criterion 2), no journal code (criterion 5) and no user manual (criterion 6). The plan lists any file it changes outside those paths.
- S-F3-02 is listed as touched because `hscaffold doctor` prints the lack and the state of the sandbox. The specifications do not say the screen's layout changes.
- The sandbox is one more layer and replaces no guard: hooks and local MCP servers run outside it, as REQ-T13-15 says.
