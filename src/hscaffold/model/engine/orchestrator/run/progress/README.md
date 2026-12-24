<p align="center">
  <h1 align="center">🧾 <code>model/progress/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the progress report</b>: one <b>Pydantic model</b> per part of the report written every two minutes
  while tickets run, which <b>refuses</b> a figure out of its bounds and says <b>what to do</b> about it, and which
  keeps a figure that could not be read as <b>not known</b>, never as a guess.
</p>

> [!NOTE]
> **Status:** T5.05 writes the four models of the progress report, with their enums and their exceptions. The
> orchestrator's [`ProgressReporter`](../../../../../engine/orchestrator/run/progress/progress.py) builds a report from
> these models, the machine meter and a `ProgressSource`. No source backed by the journal exists yet: the plan leaves it to
> the run of a ticket (T5.07). The screen that shows it is [S-F5-01](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md),
> specified by [REQ-T06-06](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md).
> The models do not read the journal nor the machine themselves: that work belongs to the orchestrator, not to this folder.
> T5.25 adds `AgentEvidence` and `RunEvidence`, what the journal says of an agent and of a run beyond their lines and
> snapshot, the states `CAPPED`, `DEADLOCKED`, `FAILED`, `SILENT` and `STOPPED` of `AgentLineState`, and the `stopped` flag
> of `RunSnapshot`. The orchestrator's [`AgentStateJudge`](../../../../../engine/orchestrator/run/progress/state/state.py)
> sets the states from the evidence. T7.05 adds `TaskPartners`, the tasks one task is deadlocked with, which the
> orchestrator's `DeadlockFinder` returns.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A ticket runs for minutes or hours, with agents working in parallel. Every two minutes the harness prints a report of the
run: what each agent does and what it costs, how far the waves have gone, and whether the machine is healthy. This folder
holds the models of that report. Each part has its own folder, and one entity per folder, as the
[one class per entity](../../../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) rule asks:

| Folder | Entity | Part of the report |
| --- | --- | --- |
| [`agent/line/`](agent/line/) | `ProgressAgentLine`, with its `AgentLineState` | one agent's line |
| [`agent/evidence/`](agent/evidence/) | `AgentEvidence` | what the journal says of one agent beyond its line |
| [`machine/reading/`](machine/reading/) | `MachineReading` | the CPU and the memory of the machine |
| [`run/snapshot/`](run/snapshot/) | `RunSnapshot` | what the journal says of the run |
| [`run/evidence/`](run/evidence/) | `RunEvidence` | whether the run's process is live, and the evidence of its agents |
| [`report/`](report/) | `ProgressReport` | one whole report, numbered |
| [`partner/`](partner/partner.py) | `TaskPartners` | the other tasks a task is deadlocked with, sorted and unique |

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The progress report, every two minutes, with each agent's line | [REQ-T06-06](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) |
| The screen of the report, its machine line and its agent lines | [S-F5-01](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) |
| A person follows the progress of the runs | [UC-F5-10](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md) |
| The machine is never saturated, so the report shows the CPU and memory against their limits | [BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| The layer rule of the models | [D37](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| The place of the models in the layout | [Repository layout](../../../../../../../docs/specs/03-technical/repository-layout.md) |

The limits the report shows come from the `orchestrator` section of `harness.yaml`, read by
[`OrchestratorConfig`](../../../../core/config/orchestrator/config.py) in the [configuration models](../../../../core/config/README.md).

## 💼 Business logic

- **The report shows what is happening now, every two minutes.** A person sees each agent's task, state and cost, and
  the health of the machine, without opening a file ([UC-F5-10](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
- **The machine is never saturated.** The report carries the CPU and memory in use, so a person sees how close the
  machine is to the limits of `orchestrator` (`max-cpu-percent`, `max-memory-percent`). No new agent starts above them
  ([BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
- **Not known is not invented.** A figure that could not be read is `None`, which the screen shows as `-` or as a
  missing block. A machine that does not report its memory, or a journal that cannot be read, never shows a
  made-up value ([TKT-8](../../../../../../../docs/harness/rules/tkt-8.md)).
- **A stuck agent is named, not hidden.** A line says whether its agent is capped, deadlocked, failed, silent or stopped,
  with the reason in its `doing` text, so a person sees the state a run is in without reading its journal
  ([REQ-T06-13](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)).
- **A deadlock names its partners.** A `TaskPartners` holds a task and the other tasks of its cycles, sorted and
  unique, and never the task itself, so a line can say with whom an agent is deadlocked
  ([REQ-T06-13](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)).
- **The limits are the person's.** A report carries the `orchestrator` limits the run used, the defaults when the file
  does not write the section, so that a report always states the limits it was checked against.

## ⚙️ How it works

The four models nest in one tree. A `ProgressReport` holds at most one `RunSnapshot`, which holds one
`ProgressAgentLine` per agent, each with its `AgentLineState`. A `ProgressReport` also holds one `MachineReading` and the
`OrchestratorConfig` limits.

```mermaid
classDiagram
    direction TB
    class ProgressReport {
        +int number
        +RunSnapshot snapshot
        +MachineReading machine
        +OrchestratorConfig limits
        +running_agents() Optional~int~
    }
    class RunSnapshot {
        +str ticket_id
        +str title
        +int wave
        +int waves
        +float elapsed_s
        +List~ProgressAgentLine~ agents
        +int integrated
        +int tasks
        +bool stopped
    }
    class ProgressAgentLine {
        +str task_id
        +str agent
        +str tier
        +AgentLineState state
        +str doing
        +str result
        +int tokens
    }
    class AgentLineState {
        <<enumeration>>
        RUNNING
        WAITING
        CAPPED
        DEADLOCKED
        FAILED
        SILENT
        STOPPED
    }
    class TaskPartners {
        +str task_id
        +List~str~ partners
    }
    class DeadlockFinder {
        <<orchestrator>>
        +partners(blocked_by) List~TaskPartners~
    }
    class RunEvidence {
        +bool live
        +List~AgentEvidence~ agents
    }
    class AgentEvidence {
        +str task_id
        +datetime last_row_at
        +datetime call_started_at
        +int call_timeout_s
        +int turns
        +int turn_limit
        +bool failed
        +List~str~ blocked_by
    }
    class MachineReading {
        +float cpu_percent
        +int memory_used_bytes
        +int memory_total_bytes
        +memory_percent() Optional~float~
    }
    class OrchestratorConfig {
        <<from config>>
    }
    ProgressReport --> RunSnapshot : snapshot, None when the journal is not read
    ProgressReport --> MachineReading : machine
    ProgressReport --> OrchestratorConfig : limits
    RunSnapshot --> ProgressAgentLine : agents
    ProgressAgentLine --> AgentLineState : state
    RunEvidence --> AgentEvidence : agents, read by the judge beside the snapshot
    DeadlockFinder ..> TaskPartners : one per deadlocked task, sorted by task id
```

How a report is built, step by step:

1. **The journal is read.** The orchestrator will read the run journal of the ticket and fill a
   [`RunSnapshot`](run/snapshot/snapshot.py): the ticket, its title, the wave and the number of waves, the time since
   the run started, the tasks integrated and the tasks of the plan, and one line per agent. A journal that cannot be read
   leaves the snapshot `None`. No code reads the journal into a snapshot yet: that is left to T5.07. The snapshot's
   `stopped` flag (`False` by default) says that the run of an open ticket is not live, so the printer can end its
   header with `stopped`.
2. **Each agent gets a line.** A [`ProgressAgentLine`](agent/line/line.py) holds the task, the agent kind, the tier,
   its state, what it is doing, its result so far and the tokens it has spent. Its state is one of the members of
   [`AgentLineState`](agent/line/enums.py): `RUNNING` or `WAITING` for an agent that works or waits for a slot, and
   `CAPPED`, `DEADLOCKED`, `FAILED`, `SILENT` or `STOPPED` when the orchestrator's
   [`AgentStateJudge`](../../../../../engine/orchestrator/run/progress/state/state.py) finds it so.
2a. **The evidence of the agents.** A [`RunEvidence`](run/evidence/evidence.py) holds whether the run's process is
   live and one [`AgentEvidence`](agent/evidence/evidence.py) per agent: the time of its last journal row, its open
   tool call and that call's timeout in seconds, its turns and turn limit, whether it failed, and the task ids it waits
   on. The models only hold these facts. The judge reads them, and no model decides a state.
3. **The machine is read.** A [`MachineReading`](machine/reading/reading.py) holds the CPU in use, in percent, and
   the memory in use and the memory total, in bytes. Each figure is `None` when the machine did not give it. The memory
   percentage is `None` as soon as one of the two memory figures is missing.
4. **The report is numbered.** A [`ProgressReport`](report/report.py) takes its number, from 1, the snapshot, the
   machine reading and the limits. It checks that the snapshot is a `RunSnapshot`, and that its limits are a valid
   `orchestrator` configuration. `running_agents()` counts the agents in state `RUNNING`, and is `None` when there is no
   snapshot.
5. **Each model refuses what is out of bounds.** A field that is out of its bounds raises the exception of its model
   ([the exceptions](#the-exceptions)), with the value and the bounds in the message. A `None` is accepted only where the
   field allows it.

**Fields at a glance.**

| Model | Field | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `ProgressAgentLine` | `task_id`, `agent`, `doing` | `str` | required | Stripped, non-empty |
| `ProgressAgentLine` | `tier`, `result` | `str` | `-` | `None` becomes `-`. Otherwise stripped and non-empty |
| `ProgressAgentLine` | `state` | `AgentLineState` | required | A state or its value: `running`, `waiting`, `capped`, `deadlocked`, `failed`, `silent` or `stopped` |
| `AgentEvidence` | `task_id` | `str` | required | Stripped, non-empty |
| `AgentEvidence` | `last_row_at`, `call_started_at` | `Optional[datetime]` | `None` | `None`, or a timezone-aware datetime |
| `AgentEvidence` | `call_timeout_s` | `Optional[int]` | `None` | `None`, or a whole number of 1 or more, never a bool |
| `AgentEvidence` | `turns`, `turn_limit` | `Optional[int]` | `None` | `None`, or a whole number of 0 or more, never a bool |
| `AgentEvidence` | `failed` | `bool` | `False` | A bool |
| `AgentEvidence` | `blocked_by` | `List[str]` | `[]` | The task ids the agent waits on |
| `RunEvidence` | `live` | `bool` | `True` | `None` becomes `True`. Otherwise a bool |
| `RunEvidence` | `agents` | `List[AgentEvidence]` | `[]` | `None` becomes `[]`. Each item evidence, or a mapping it accepts, with no task id twice |
| `ProgressAgentLine` | `tokens` | `Optional[int]` | `None` | A whole number of 0 or more, never a bool |
| `TaskPartners` | `task_id` | `str` | required | Stripped, non-empty |
| `TaskPartners` | `partners` | `List[str]` | required | Non-empty, sorted, unique, non-empty strings, never the task itself |
| `MachineReading` | `cpu_percent` | `Optional[float]` | `None` | A number from `CPU_PERCENT_MIN` (0.0) to `CPU_PERCENT_MAX` (100.0), kept as a float |
| `MachineReading` | `memory_used_bytes` | `Optional[int]` | `None` | A whole number of 0 or more |
| `MachineReading` | `memory_total_bytes` | `Optional[int]` | `None` | A whole number above 0. The used memory may not exceed it |
| `RunSnapshot` | `ticket_id`, `title` | `str` | required | Stripped, non-empty |
| `RunSnapshot` | `wave`, `waves` | `int` | required | 1 or more, and `wave` not above `waves` |
| `RunSnapshot` | `elapsed_s` | `Optional[float]` | `None` | 0 or more |
| `RunSnapshot` | `agents` | `List[ProgressAgentLine]` | `[]` | `None` becomes `[]`. Each item a line or a mapping a line accepts |
| `RunSnapshot` | `integrated`, `tasks` | `int` | `0` | 0 or more, `None` becomes `0`, and `integrated` not above `tasks` |
| `RunSnapshot` | `stopped` | `bool` | `False` | `None` becomes `False`. Otherwise a bool |
| `ProgressReport` | `number` | `int` | required | `NUMBER_MIN` (1) or more |
| `ProgressReport` | `snapshot` | `Optional[RunSnapshot]` | `None` | A snapshot or a mapping it accepts |
| `ProgressReport` | `machine` | `MachineReading` | required | A reading or a mapping it accepts |
| `ProgressReport` | `limits` | `OrchestratorConfig` | the defaults | `None` becomes the default limits |

**What `None` means in each model** (it always means `not known`, never zero):

| Model | Field | `None` means |
| --- | --- | --- |
| `MachineReading` | `cpu_percent`, `memory_used_bytes`, `memory_total_bytes` | the figure could not be read |
| `ProgressAgentLine` | `tokens` | the tokens spent are not known. `tier` and `result` use `-` instead |
| `AgentEvidence` | `last_row_at`, `call_started_at`, `call_timeout_s`, `turns`, `turn_limit` | the journal does not say: no row, no open call, no limit or no count |
| `RunSnapshot` | `elapsed_s` | the time since the start is not known |
| `ProgressReport` | `snapshot` | the journal could not be read, so the report shows the machine only |

The models do not log. They raise, and the orchestrator logs the failure before it raises, as the
[layer rule](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) asks.

### The exceptions

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule. The rules are in the tables above.

[`partner/exception/task_partners_exceptions.py`](partner/exception/task_partners_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidTaskPartnersException` | An invalid TaskPartners is provided. |
| `SETaskPartnersInvalidPartners` | An invalid ``partners`` is provided. |
| `SETaskPartnersInvalidTaskId` | An invalid ``task_id`` is provided. |
| `SETaskPartnersSelfPartner` | A task is one of its own partners. |

[`agent/evidence/exception/agent_evidence_exceptions.py`](agent/evidence/exception/agent_evidence_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidAgentEvidenceException` | An invalid AgentEvidence is provided. |
| `SEAgentEvidenceInvalidBlockedBy` | An invalid ``blocked_by`` is provided. |
| `SEAgentEvidenceInvalidCallStartedAt` | An invalid ``call_started_at`` is provided. |
| `SEAgentEvidenceInvalidCallTimeoutS` | An invalid ``call_timeout_s`` is provided. |
| `SEAgentEvidenceInvalidFailed` | An invalid ``failed`` is provided. |
| `SEAgentEvidenceInvalidLastRowAt` | An invalid ``last_row_at`` is provided. |
| `SEAgentEvidenceInvalidTaskId` | An invalid ``task_id`` is provided. |
| `SEAgentEvidenceInvalidTurnLimit` | An invalid ``turn_limit`` is provided. |
| `SEAgentEvidenceInvalidTurns` | An invalid ``turns`` is provided. |

[`run/evidence/exception/run_evidence_exceptions.py`](run/evidence/exception/run_evidence_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidRunEvidenceException` | An invalid RunEvidence is provided. |
| `SERunEvidenceDuplicateTask` | Two agents have the same task id. |
| `SERunEvidenceInvalidAgents` | An invalid ``agents`` is provided. |
| `SERunEvidenceInvalidLive` | An invalid ``live`` is provided. |

[`agent/line/exception/progress_agent_line_exceptions.py`](agent/line/exception/progress_agent_line_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidProgressAgentLineException` | An invalid ProgressAgentLine is provided. |
| `SEProgressAgentLineInvalidAgent` | An invalid ``agent`` is provided. |
| `SEProgressAgentLineInvalidDoing` | An invalid ``doing`` is provided. |
| `SEProgressAgentLineInvalidResult` | An invalid ``result`` is provided. |
| `SEProgressAgentLineInvalidState` | An invalid ``state`` is provided. |
| `SEProgressAgentLineInvalidTaskId` | An invalid ``task_id`` is provided. |
| `SEProgressAgentLineInvalidTier` | An invalid ``tier`` is provided. |
| `SEProgressAgentLineInvalidTokens` | An invalid ``tokens`` is provided. |

[`machine/reading/exception/machine_reading_exceptions.py`](machine/reading/exception/machine_reading_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidMachineReadingException` | An invalid MachineReading is provided. |
| `SEMachineReadingInvalidCpuPercent` | An invalid ``cpu_percent`` is provided. |
| `SEMachineReadingInvalidMemoryTotalBytes` | An invalid ``memory_total_bytes`` is provided. |
| `SEMachineReadingInvalidMemoryUsedBytes` | An invalid ``memory_used_bytes`` is provided. |
| `SEMachineReadingMemoryUsedAboveTotal` | The memory used is above the memory total. |

[`report/exception/progress_report_exceptions.py`](report/exception/progress_report_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidProgressReportException` | An invalid ProgressReport is provided. |
| `SEProgressReportInvalidLimits` | An invalid ``limits`` is provided. |
| `SEProgressReportInvalidMachine` | An invalid ``machine`` is provided. |
| `SEProgressReportInvalidNumber` | An invalid ``number`` is provided. |
| `SEProgressReportInvalidSnapshot` | An invalid ``snapshot`` is provided. |

[`run/snapshot/exception/run_snapshot_exceptions.py`](run/snapshot/exception/run_snapshot_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidRunSnapshotException` | An invalid RunSnapshot is provided. |
| `SERunSnapshotIntegratedAboveTasks` | More tasks are integrated than there are. |
| `SERunSnapshotInvalidAgents` | An invalid ``agents`` is provided. |
| `SERunSnapshotInvalidElapsed` | An invalid ``elapsed_s`` is provided. |
| `SERunSnapshotInvalidIntegrated` | An invalid ``integrated`` is provided. |
| `SERunSnapshotInvalidTasks` | An invalid ``tasks`` is provided. |
| `SERunSnapshotInvalidTicketId` | An invalid ``ticket_id`` is provided. |
| `SERunSnapshotInvalidTitle` | An invalid ``title`` is provided. |
| `SERunSnapshotInvalidWave` | An invalid ``wave`` is provided. |
| `SERunSnapshotInvalidWaves` | An invalid ``waves`` is provided. |
| `SERunSnapshotWaveAboveWaves` | The wave is above the number of waves. |

## 🕸️ Code graph

![Code graph of model/progress/](.graphify/graph.svg)

Each dot is a class or a function, drawn from the code of this folder without its tests. Edges show which class uses
which. Among the nodes it shows are `RunSnapshot`,
`ProgressAgentLine`, `ProgressReport` and `MachineReading`. The graph is redrawn
with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/orchestrator/run/progress`.

## 📁 Structure

```text
progress/
├── __init__.py          # the package, no code
├── agent/
│   ├── evidence/        # AgentEvidence, what the journal says of one agent
│   │   ├── evidence.py  # the evidence: last row, open call, turns, failure, blockers
│   │   └── exception/   # SEAgentEvidenceInvalid... and their base
│   └── line/            # ProgressAgentLine, one agent's line
│       ├── enums.py     # AgentLineState: running, waiting, capped, deadlocked, failed, silent, stopped
│       ├── line.py      # the line of one agent
│       └── exception/   # SEProgressAgentLineInvalid... and their base
├── partner/             # TaskPartners, the tasks one task is deadlocked with
│   ├── partner.py       # the task and its sorted partners
│   └── exception/       # SETaskPartnersInvalid... and their base
├── machine/
│   └── reading/         # MachineReading, the CPU and the memory
│       ├── reading.py   # the reading, with the memory percentage
│       └── exception/   # SEMachineReadingInvalid... and their base
├── report/              # ProgressReport, one whole report
│   ├── report.py        # the numbered report and running_agents()
│   └── exception/       # SEProgressReportInvalid... and their base
└── run/
    ├── evidence/        # RunEvidence, whether the run is live and its agents' evidence
    │   ├── evidence.py  # the run evidence, with no task id twice
    │   └── exception/   # SERunEvidenceInvalid... and their base
    └── snapshot/        # RunSnapshot, what the journal says of the run
        ├── snapshot.py  # the run, its waves, its agents and whether it is stopped
        └── exception/   # SERunSnapshotInvalid... and their base
```

## 📖 Related documentation

- [S-F5-01, the progress report screen](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [REQ-T06-06, the progress report every two minutes](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [UC-F5-10, follow the progress of the runs](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [BR-F5-09, the machine is never saturated](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [The configuration models](../../../../core/config/README.md), with the `orchestrator` section
- [The models of the engine](../../../../README.md)
