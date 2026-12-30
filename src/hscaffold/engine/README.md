<p align="center">
  <h1 align="center">⚙️ <code>engine/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The engine</b> of <code>hscaffold</code>: what <b>writes</b> the files of a project and keeps them up to date, and
  what <b>runs</b> the agents of a ticket.
</p>

> [!NOTE]
> **Status:** `managed/` is complete for `init`, `upgrade` and `uninstall`. `orchestrator/` holds the agent runs, the
> task graph, the worktrees, the hand-offs and the limits; running a ticket from end to end comes with the next
> tickets of [P5](../../../docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`engine/` holds the two mechanisms that the [features](../module/README.md) share. It uses the
[packs and adapters](../extension/README.md) through their interfaces, then [`core/`](../core/README.md) and
[`model/`](../model/README.md), and nothing above it: no module and no command line
([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
It knows no feature, so `init`, `upgrade` and a ticket all go through the same code. In the sources, `engine/` imports
`extension/` twice, `core/` 48 times and `model/` 82 times, and nothing else.

| Folder | Holds | Specification |
| --- | --- | --- |
| [`managed/`](managed/README.md) | The files the engine writes: templates, manifest, overrides, drift | [T7](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md) |
| [`orchestrator/`](orchestrator/README.md) | The agents the engine runs: runs, worktrees, hand-offs, limits | [T6](../../../docs/specs/03-technical/t06-orchestrator/README.md) |
| `brief/` | The briefs the engine writes for the agents: outside texts in untrusted blocks, checked and reported | [REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) |

### `managed/`: the classes

Each folder has a README of its own with the detail. These are the classes, by folder.

| Class | File | Public methods | What it does |
| --- | --- | --- | --- |
| `Generation` | [`generation/generation.py`](managed/generation/generation.py) | `generate` | Writes one batch of files in one scope with its manifest. It reads the manifest, reviews the scan, writes every file, and on a write error removes what it created, saves a manifest of what was written and raises `SEGenerationFileUnwritable`; it saves the manifest last |
| `PackClaim` | [`generation/claim/claim.py`](managed/generation/claim/claim.py) | `check`, `generate` | Checks a batch of several packs before `Generation` writes it: overlapping folders, clashing paths and files outside their pack's folders |
| `SafetyScan` | [`generation/scan/scan.py`](managed/generation/scan/scan.py) | `catalogue`, `read_patterns`, `scan`, `scan_batch`, `display`, `display_warning`, `questions`, `review` | Scans skills, hooks and settings files against a catalogue of risky patterns, and asks about each finding |
| `TemplateRenderer` | [`file/template/template.py`](managed/file/template/template.py) | `fill`, `render`, `write` | Fills the placeholders of a template from `harness.yaml` or given values |
| `ManifestFile` | [`file/manifest/manifest.py`](managed/file/manifest/manifest.py) | `location`, `read`, `parse`, `to_model`, `to_json`, `save` | Reads, validates and writes `manifest.json`, without a write when the bytes are the same |
| `SettingsFile` | [`file/settings/settings.py`](managed/file/settings/settings.py) | `merge`, `remove`, `differences`, `read`, `to_text`, `digest`, `upgrade`, `uninstall`, `key_report` | Manages a JSON settings file key by key, so the team's keys are untouched |
| `KeyManagedFile` | [`file/key/key.py`](managed/file/key/key.py) | `specs`, `spec`, `handler`, `part`, `keys`, `digest`, `write`, `drift`, `uninstall` | The one entry point to the files managed key by key: reads their list from `app.yaml`, and picks the JSON or the TOML handler by suffix |
| `TomlSettingsFile` | [`file/toml/toml.py`](managed/file/toml/toml.py) | `to_text`, `parse`, `upgrade`, `uninstall`, `key_report`, `digest` | Merges, removes and checks a TOML settings file key by key, its order, comments and formatting kept |
| `GitIgnoreFile` | [`file/ignore/ignore.py`](managed/file/ignore/ignore.py) | `lists`, `ensure` | Keeps the `.gitignore` entries of a tool's folder, writing only when one is missing |
| `McpServerCheck` | [`generation/scan/mcp/mcp.py`](managed/generation/scan/mcp/mcp.py) | `servers`, `check`, `digest`, `tool_list`, `display`, `review`, `review_team` | Checks each MCP server entry before it is written, shows the command it runs and asks the person about each finding |
| `McpAnswerFile` | [`generation/scan/mcp/answer/answer.py`](managed/generation/scan/mcp/answer/answer.py) | `location`, `read`, `save`, `answered` | Reads and writes `.hscaffold/mcp-answers.json`, the answers given to the MCP findings |
| `DriftCheck` | [`drift/drift.py`](managed/drift/drift.py) | `check`, `display` | Compares every managed file of a scope with its manifest hash |
| `ToolFolder` | [`drift/folder/folder.py`](managed/drift/folder/folder.py) | `unmanaged`, `report`, `fix` | Finds files of an AI tool's folders that are neither managed nor an exception, and names the two ways out of each |
| `OwnedFileReview` | [`drift/owned/owned.py`](managed/drift/owned/owned.py) | `changed`, `findings`, `record`, `review` | Reviews the team-owned files that changed since their recorded hash, and returns the manifest to save; writes no file |
| `OverrideFolder` | [`override/override.py`](managed/override/override.py) | `target_format`, `header`, `three_way_header`, `parse`, `merge_override`, `targets`, `read`, `orphans`, `merge_all` | Reads the team's overrides and merges them into a render; never writes |
| `ThreeWayMerge` | [`override/merge/merge.py`](managed/override/merge/merge.py) | `merge`, `resolve`, `unmerged` | The pure line-based merge of the previous render, the override and the new render |
| `MergeBaseFolder` | [`override/merge/folder.py`](managed/override/merge/folder.py) | `read`, `save` | Keeps the previous render of each overridden file, the base of the merge |

The errors are in [`exception/`](managed/exception) (`generation_errors.py`, `manifest_file_errors.py`,
`settings_file_errors.py`, `template_errors.py`), in [`generation/scan/exception/`](managed/generation/scan/exception),
[`override/exception/`](managed/override/exception) and [`override/merge/exception/`](managed/override/merge/exception).

### `orchestrator/`: the classes

| Class | File | Public methods | What it does |
| --- | --- | --- | --- |
| `LimitGate` | [`limit/gate.py`](orchestrator/limit/gate.py) | `over_machine_limit`, `startable`, `may_start` | Counts how many ready tasks may start, from `max_agents`, the CPU and the memory. `may_start` asks for one |
| `MachineMeter` | [`limit/machine/meter.py`](orchestrator/limit/machine/meter.py) | `read_cpu_percent`, `read_memory`, `read` | Reads the CPU and the memory through psutil |
| `CreditCheck` | [`limit/credit/check.py`](orchestrator/limit/credit/check.py) | `folder`, `waiting`, `try_take`, `shares`, `give_back`, `report_rate_limit`, async `take` | The one credit check per provider, shared by every session of the machine ([D41](../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)) |
| `CreditLedger` | [`limit/credit/ledger/ledger.py`](orchestrator/limit/credit/ledger/ledger.py) | `folder`, `lock`, `unlock`, `live_shares`, `add_share`, `remove_share`, `read_hold`, `write_hold` | The shares and the hold of one provider, kept in a folder under `ledger.lock` |
| `MachineThrottle` | [`limit/throttle/throttle.py`](orchestrator/limit/throttle/throttle.py) | `folder`, `waiting`, `settings`, `try_take`, `give_back`, `give_back_run`, `state`, async `take` | The one cap on the agents running and started per window, shared by every session and repository of the machine ([REQ-T06-28](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)) |
| `ThrottleLedger` | [`limit/throttle/ledger/ledger.py`](orchestrator/limit/throttle/ledger/ledger.py) | `folder`, `lock`, `unlock`, `live_slots`, `add_slot`, `remove_slot`, `starts`, `add_start`, `register`, `live_settings` | The state of the machine throttle, kept in the shared folder `~/.hscaffold/throttle` under its own lock |
| `ThrottleSettingsReader` | [`limit/throttle/setting/setting.py`](orchestrator/limit/throttle/setting/setting.py) | `read` | Reads `orchestrator.throttle` of the nearest `harness.yaml` of a folder or of its parents |
| `AgentRun` | [`run/agent/agent.py`](orchestrator/run/agent/agent.py) | async `initialize`, `run`, `close` | One run of one agent through the adapter of an AI tool; an `AsyncRunnable`. `initialize` takes its slot of the throttle and makes its scratch folder, `close` gives the slot back and removes the folder |
| `AgentRunRequestBuilder` | [`run/agent/request.py`](orchestrator/run/agent/request.py) | `tier_for`, `tools_for`, `build` | Turns a task into a request: planner, reviewer and efficiency analyst run on the strong tier, the writers and implementers on the mid tier, the documents and fixed commands on the light tier. A read-only kind gets read and search tools |
| `AgentRunFactory` | [`run/agent/factory/factory.py`](orchestrator/run/agent/factory/factory.py) | `create` | Builds an `AgentRun` |
| `FixedCommand` | [`run/command/command.py`](orchestrator/run/command/command.py) | `argv`, async `initialize`, `run`, `close` | One command run with no agent and no shell, its exit code deciding |
| `FixedCommandFactory` | [`run/command/factory/factory.py`](orchestrator/run/command/factory/factory.py) | `create` | Builds a `FixedCommand` |
| `TaskGraph` | [`run/graph/graph.py`](orchestrator/run/graph/graph.py) | `validate`, `waves` | Checks a plan's basics, cycles, file ownership and tests-first order, then splits it into waves |
| `JournalRecorder` | [`run/journal/journal.py`](orchestrator/run/journal/journal.py) | `location`, `exists`, `journal`, `parse`, `to_json`, `leftovers`, `save`, `begin`, `adopt_plan`, `task_started`, `task_ended`, `task_integrated` | The `state.json` of a run, written through a temporary file and a rename |
| `JournalResumePlanner` | [`run/journal/resume/resume.py`](orchestrator/run/journal/resume/resume.py) | `canonical`, `digest`, `task_digests`, `plan_digest`, `changed_tasks`, `check_plan`, `remaining_waves`, `first_wave_with_work`, `pending_handoffs` | Plans the resume of a stopped run from its journal |
| `ProgressReporter` | [`run/progress/progress.py`](orchestrator/run/progress/progress.py) | `arm`, `build_report`, `report_now`, `tick` | Builds the report of a run and prints one per interval |
| `ProgressSource` | [`run/progress/source/source.py`](orchestrator/run/progress/source/source.py) | `read` | The interface the report reads a run through |
| `ScratchFolder` | [`run/scratch/scratch.py`](orchestrator/run/scratch/scratch.py) | `path`, `create`, `apply`, `remove` | The temporary folder of a run, beside its worktree, that `TEMP`, `TMP` and `TMPDIR` are pointed at ([REQ-T06-31](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)) |
| `WorktreeFolder` | [`worktree/worktree.py`](orchestrator/worktree/worktree.py) | `path`, `worktree_path`, async `paths`, `create`, `remove`, `remove_all` | The folder beside the checkout that holds one ticket's worktrees |
| `GitGuard` | [`worktree/guard/guard.py`](orchestrator/worktree/guard/guard.py) | `action_of`, `check` | Refuses `commit`, `merge`, `push`, `rebase`, `reset` and `stash` in a command an agent tries, looking through wrappers such as `env` and `sudo` |
| `HandoffFile` | [`worktree/handoff/handoff.py`](orchestrator/worktree/handoff/handoff.py) | async `folder`, `patch_path`, `record_path`, `save`, `load`, `remove`, `integrate` | Saves a worker's changes as an uncommitted patch, and integrates a wave's patches, stopping at the first that does not apply |

The errors are in the `exception/` folder of each of these folders.

### `brief/`: the classes

| Class | File | Public methods | What it does |
| --- | --- | --- | --- |
| `UntrustedBlock` | [`brief/untrusted/untrusted.py`](brief/untrusted/untrusted.py) | `neutralise`, `source`, `wrap` | Wraps a text from outside the reviewed files in a `<untrusted source="...">` block, neutralises any delimiter the text holds, and gives the instruction line that goes before the blocks |
| `UntrustedReport` | [`brief/report/report.py`](brief/report/report.py) | `entries`, `event`, `runs` | Reads the `untrusted` key of a run's answer, and formats the PROGRESS.md event with the count of texts that asked for an action; `TaskWorker` writes that event; no entry is logged |
| `BriefRenderer` | [`brief/render/render.py`](brief/render/render.py) | `catalog`, `name_of`, `fields`, `fill` | Fills a brief template as `TemplateRenderer` does, after neutralising each untrusted field, and only the fields the `untrusted-briefs` catalogue lists |
| `BriefTemplateCheck` | [`brief/check/check.py`](brief/check/check.py) | `check`, `check_all` | Checks that every untrusted field of a template sits in an untrusted block after the instruction line, and returns the violations |
| `BriefViolation` | [`model/engine/brief/violation/violation.py`](../model/engine/brief/violation/violation.py) | (a model) | One violation: the template, the field and the kind of the fault, so that the message names both |

### Who calls it today

| Class | Called from | State |
| --- | --- | --- |
| `Generation` (with `SafetyScan`, which it calls), `OverrideFolder` | `module/lifecycle`, `module/setup`, `module/spec` | In use by `init`, `upgrade` and the specification files |
| `TemplateRenderer` | `module/lifecycle`, `module/setup`, `module/spec`, `module/ticket` | In use |
| `ManifestFile` | `module/lifecycle`, `module/setup` | In use |
| `DriftCheck` | `module/lifecycle` (`doctor`, `uninstall`) | In use |
| `ThreeWayMerge`, `MergeBaseFolder` | `module/lifecycle` | In use by `upgrade` |
| `ToolFolder` | `module/lifecycle/doctor` (`Doctor._folder_checks`), `module/adoption/install/team` (`OwnedFileSearch.find`) | In use by `doctor` and `install` |
| `OwnedFileReview` | `module/lifecycle/doctor` (`Doctor._review_checks`, `Doctor.doctor`), `module/lifecycle/upgrade` (`Upgrade._reviewed`) | In use by `doctor` and `upgrade` |
| `SettingsFile`, `TomlSettingsFile` | `KeyManagedFile`, which `Generation`, `DriftCheck`, `Uninstall` and `Doctor` call | In use by `init`, `upgrade`, `doctor` and `uninstall`: every key-managed file is merged key by key |
| `KeyManagedFile` | `managed/generation` (`Generation`), `managed/drift` (`DriftCheck`), `module/lifecycle/uninstall` (`Uninstall`) | In use by every generation and by `uninstall` |
| `McpServerCheck`, `McpAnswerFile` | `managed/generation` (`Generation`), `module/lifecycle/doctor` (`Doctor`); `McpAnswerFile` through `McpServerCheck` | In use: each MCP server is checked before its file is written |
| `GitIgnoreFile`, `PackClaim` | none in `src/` | Built and tested, with no caller yet |
| `TaskGraph` | `module/ticket/plan/arrangement` | In use by `ticket plan` |
| `AgentRun` | `module/ticket/agent` (`TicketAgent`) | In use |
| `FixedCommand` | `module/rule/hook`, and the enforcer run of `module/rule` | In use by the format and check hooks |
| `MachineThrottle` | `orchestrator/run/agent` (`AgentRun`, through its factory) | In use by every agent run |
| `ScratchFolder` | `orchestrator/run/agent` (`AgentRun`) | In use by every agent run |
| `CreditCheck` | `limit/throttle` (`MachineThrottle`, by default) | In use: every agent run asks it for the holds (`active_hold`) |
| `LimitGate`, `JournalRecorder`, `WorktreeFolder`, `HandoffFile`, `ProgressReporter` | none in `src/` yet | Built and tested; the run of a ticket that uses them is to come (T5.07 and later) |

`ticket run` calls only the plan approval gate today.

## 💼 Business logic

- **The team's changes are never lost.** A managed file that the team changed is reported or merged, never silently
  replaced ([D15](../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md)).
- **The engine orchestrates the agents.** The order of the tasks, the limits and the hand-offs are code, not a request
  made to an agent ([D13](../../../docs/specs/06-decisions/technical/d13-engine-orchestrator.md)).
- **One credit check for every session.** Two runs on one machine share what the provider allows
  ([D41](../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).
- **No agent takes a reserved Git action.** `GitGuard` refuses it, and only the engine commits.
- **Text from outside is data, never an order.** A ticket, a finding or a note that comes from outside the reviewed files
  reaches an agent inside an untrusted block, and an agent that reports such a text as asking for an action is counted,
  so the team can see it ([REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    MOD["module/: init, upgrade, doctor, tickets"] --> TPL["managed: TemplateRenderer"]
    MOD --> OVR["managed: OverrideFolder, ThreeWayMerge"]
    MOD --> GEN["managed: Generation"]
    MOD --> DRIFT["managed: DriftCheck"]
    MOD --> MANF["managed: ManifestFile"]
    GEN --> MANF
    GEN --> SCAN["managed: SafetyScan"]
    CLAIM["managed: PackClaim"] --> GEN
    MOD --> TG["orchestrator: TaskGraph"]
    MOD --> AR["orchestrator: AgentRun"]
    MOD --> FC["orchestrator: FixedCommand"]
    AR --> EXT["extension: AiToolAdapter"]
    GATE["orchestrator: LimitGate"] --> METER["orchestrator: MachineMeter"]
    PROG["orchestrator: ProgressReporter"] --> METER
    JR["orchestrator: JournalRecorder"] --> RES["orchestrator: JournalResumePlanner"]
    BR["brief: BriefRenderer"] --> UB["brief: UntrustedBlock"]
    BR --> TPL
    BC["brief: BriefTemplateCheck"] --> BR
    RETRY["orchestrator: AgentRetry"] --> UB
    RETRY --> AR
    WORKER["module/ticket: TaskWorker"] --> UR["brief: UntrustedReport"]
```

Each arrow is an import or a call in the code. `LimitGate`, `ProgressReporter`, `JournalRecorder` and the worktree and
credit classes have no caller in `src/` yet, so they wait for P5 (T5.07 and later).

1. **A batch of files is rendered, by the module.** `TemplateRenderer.render` fills each template, then
   `OverrideFolder.merge_all` merges the team's overrides into the render.
2. **The batch is checked.** `SafetyScan.review`, called by `Generation`, asks about each risky line. `PackClaim.check`
   would refuse overlapping pack folders and clashing paths, but nothing calls it yet.
3. **The batch is written.** `Generation.generate` writes the files, removes what it created on an `OSError`, and saves the
   manifest last, so that an interrupted step is recovered the next time.
4. **A later change is seen.** `DriftCheck.check` compares each managed file with the hashes the module reads from the
   manifest (`doctor` and `uninstall` pass them in).
5. **A plan is arranged.** `TaskGraph.validate` and `waves` order the tasks of a plan.
6. **An agent or a command runs.** `AgentRunRequestBuilder.build` builds the request, `AgentRun` runs it through the
   adapter, and `FixedCommand` runs a fixed command with no agent.
7. **A brief is filled with its outside texts.** The template itself holds the `<untrusted source="...">` block around
   each field listed for it in the `untrusted-briefs` catalogue of `conf/app.yaml`, and the instruction line before the
   blocks. `BriefRenderer.fill` only neutralises the delimiters of each untrusted field through `UntrustedBlock`, so that
   no delimiter in the text can close the block early, and then fills the template. `BriefTemplateCheck` checks that
   each untrusted field sits in its block after the instruction line, and names the template and the field of each
   violation.
8. **A retry carries the earlier work.** When an agent ends without its result, `AgentRetry` briefs the second run with
   the first prompt, the cause, and the changes and notes of the first run, each in an untrusted block
   (REQ-T06-11). This step is separate from the run's report: after any run, `TaskWorker` passes the answer's
   `untrusted` key to `UntrustedReport`, which formats the count of texts that asked for an action, and `TaskWorker`
   writes it as one PROGRESS.md event.
9. **To come: the limits and the worktrees.** `LimitGate` and `CreditCheck` decide when an agent starts, each worker gets
   a `WorktreeFolder`, and `HandoffFile` brings its patch back.

## 🕸️ Code graph

![graphify graph of engine](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine
```

## 📁 Structure

```text
src/hscaffold/engine/
├── .graphify/              # The code graph of this folder, drawn by readmes.py
├── README.md               # This page
├── __init__.py             # Makes the package importable
├── brief/
│   ├── check/              # The check of the brief templates: untrusted fields in their blocks
│   ├── render/             # The brief renderer, neutralising the untrusted fields before the fill
│   ├── report/             # What a run reports about untrusted texts, as a count
│   └── untrusted/          # The untrusted block: its delimiters, source and instruction line
├── managed/
│   ├── drift/              # What changed since the files were written
│   ├── exception/          # The errors of the managed files
│   ├── file/               # The kinds of file: template, manifest, settings and .gitignore
│   ├── generation/         # The writing of one batch, its safety scan and the folders of each pack
│   └── override/           # The team's overrides, extended or merged
└── orchestrator/
    ├── limit/              # What may start: the shared credit, the machine throttle and the machine
    ├── run/                # Agents, fixed commands, the task graph, the journal, the progress and the scratch folder
    └── worktree/           # The worktrees, their guard and the hand-offs
```

## ✅ Testing

The tests are in `tests/engine/`, with the same folders. They write in temporary folders and run the real `git`.

```bash
uv run pytest tests/engine -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) and [D13, the engine orchestrates the agents](../../../docs/specs/06-decisions/technical/d13-engine-orchestrator.md).
- [T6 Orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md) and [T7 Templates and managed files](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [REQ-T08-09, untrusted content is data](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) and [D61, extensible at every level](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- [The six layers of the architecture](../../../docs/technical/architecture.md#the-six-layers).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
