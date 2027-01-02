<p align="center">
  <h1 align="center">🚦 <code>model/throttle/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the throttle</b>: the <b>slot</b> an agent holds on the machine, the <b>wait</b> of an agent that cannot
  start, and the <b>state</b> that the progress report shows, each a <b>Pydantic model</b> that <b>refuses</b> a bad field
  and says <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** The models `ThrottleSlot`, `ThrottleWait` with its enum `ThrottleWaitReason`, and
> `ThrottleState`, and their exceptions. The throttle that reads and writes the slots of every session is specified by
> [REQ-T06-28](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md).
> The keys of `orchestrator.throttle` stay **Proposed** in that requirement, and the caps are read from `harness.yaml`
> only once a run reads them: see [`core/config/`](../../../../core/config/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A machine can run only so many agents at once, and only so many may start in a minute, or the CPU, the memory and the
language model providers are saturated. Every session of the machine shares those caps, so the throttle must know, for
each agent, the slot it holds, the wait it is in and the figures to show. This folder holds those data, one entity per
folder, as the one-folder-per-entity rule of `AGENT.md` asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`slot/`](slot/) | `ThrottleSlot` | The slot an agent holds among the agents running on the machine, or the fact that it started without one |
| [`wait/`](wait/) | `ThrottleWait`, `ThrottleWaitReason` | An agent that waits for a slot or a start, with the reason, since when and, for a rate limit, until when |
| [`state/`](state/) | `ThrottleState` | The figures of the throttle, the hold after a rate limit, the waits and the warnings, as the progress report shows them |

The enum is in [`wait/enums.py`](wait/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| Running agents and starts per minute capped across every session of the machine | [REQ-T06-28](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) |
| Heavy checks never wait on themselves, and keep their temporary files with their run | [REQ-T06-31](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md) |
| The lines of a waiting agent in the progress report | [S-F5-01](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) |
| Ticket runs that never saturate the machine | [BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |

## 💼 Business logic

- **A slot for each running agent.** `ThrottleSlot` records which repository, run and task holds a slot on the machine,
  and when it was taken in UTC. A slot has a hexadecimal id, or none when no slot was taken.
- **An agent may start without a slot, but never silently.** When the throttle itself fails, the agent may start anyway.
  Its slot is then `forced`, and it must carry a `warning` that says why, so the report never hides the decision. A
  forced slot without a warning is refused.
- **A wait says why.** `ThrottleWait` names the reason an agent waits: `rate-limited`, `running-full` or `starts-spent`.
  A rate-limited wait must say when the hold ends, and the progress report shows that time in UTC.
- **The state is what the machine shows.** `ThrottleState` holds the agents running against their cap, the starts of the
  window against theirs, the hold after a rate limit with the task that met it, the waits and the warnings. Its `lines()`
  method gives the sentences of the progress report, one per line.
- **Zero means no cap.** A `max_running` or `max_starts` of 0 is no cap, and the state says so in words (`no cap`).

Rules: [BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
(the machine is never saturated), and [D37](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
(Pydantic models, no `@classmethod`, and the layers of `model/`). A running agent is never stopped by the throttle: the
models only describe what holds a slot and what waits.

**Waits of a slot.** A `ThrottleSlot` records `waited_s`, how long the agent waited for the throttle in seconds (`0.0` by
default), and `wait_reason`, why it last waited: `rate-limited`, `running-full` or `starts-spent`, or none. The caps that
make it wait are set by [REQ-T06-28](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md),
and the queues are measured by [REQ-T06-33](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md).
A slot written without these fields still loads, each taking its default ([D47](../../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class ThrottleState {
        +int running
        +int max_running
        +int starts
        +int max_starts
        +int window_s
        +datetime hold_until
        +str hold_met_by
        +List warnings
        +lines() List
    }
    class ThrottleWait {
        +str task
        +ThrottleWaitReason reason
        +datetime since
        +datetime until
        +summary str
    }
    class ThrottleWaitReason {
        <<enumeration>>
        rate-limited
        running-full
        starts-spent
    }
    class ThrottleSlot {
        +str slot_id
        +str repository
        +str run
        +str task
        +datetime taken_at
        +bool forced
        +str warning
    }
    ThrottleState "1" o-- "*" ThrottleWait : waits
    ThrottleWait --> ThrottleWaitReason : reason
    ThrottleSlot ..> ThrottleState : counted in running
```

The models are plain data with validation. Each one is a Pydantic model that forbids unknown fields, and each field has a
`mode="before"` validator that accepts the raw input, checks it and raises its own `SE` exception, naming the field, the
value it was given and what it must be. The exceptions of each entity share one file in its `exception/` folder, under a
base class of their own.

1. **Slots.** [`ThrottleSlot`](slot/slot.py) checks the repository, the task and the run, its `slot_id` against
   `SLOT_ID_PATTERN` (lower-case hexadecimal), and its `taken_at`, which is converted to UTC. A model validator refuses a
   `forced` slot without a `warning`.
2. **Waits.** [`ThrottleWait`](wait/wait.py) checks its task, its reason against `ThrottleWaitReason`, and its `since`
   and `until` in UTC. A model validator refuses a `rate-limited` wait without an `until`. Its `summary` property returns
   the sentence of the progress report: `<task> waits since HH:MM:SS: <why>.`
3. **State.** [`ThrottleState`](state/state.py) checks each figure against its minimum: `RUNNING_MIN` and `STARTS_MIN` at 0,
   `MAX_RUNNING_MIN` and `MAX_STARTS_MIN` at 0 for no cap, and `WINDOW_S_MIN` at 1. Its `hold_until` is kept in UTC, its
   `waits` are checked one by one and sorted by `since` by `lines()`, and its `warnings` are a list of texts.
4. **Lines.** `ThrottleState.lines()` returns the figures, `Agents running: <n> of <cap>.` and
   `Starts in the last <window> s: <n> of <cap>.`, then the hold if any, then one line per wait, then the warnings.

**Fields at a glance.**

| Model | Field (key) | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `ThrottleSlot` | `slot_id` (`slot-id`) | `Optional[str]` | `None` | Lower-case hexadecimal (`SLOT_ID_PATTERN`), or `None` when no slot was taken |
| `ThrottleSlot` | `repository` | `str` | required | A non-empty key of the repository |
| `ThrottleSlot` | `run` | `Optional[str]` | `None` | The ticket id of the run, or `None` |
| `ThrottleSlot` | `task` | `str` | required | A non-empty task id |
| `ThrottleSlot` | `taken_at` (`taken-at`) | `datetime` | required | Timezone-aware, kept in UTC |
| `ThrottleSlot` | `forced` | `bool` | `False` | A boolean, never a number |
| `ThrottleSlot` | `warning` | `Optional[str]` | `None` | Required when `forced` is `True` |
| `ThrottleWait` | `task` | `str` | required | A non-empty task id |
| `ThrottleWait` | `reason` | `ThrottleWaitReason` | required | `rate-limited`, `running-full` or `starts-spent` |
| `ThrottleWait` | `since` | `datetime` | required | Timezone-aware, kept in UTC |
| `ThrottleWait` | `until` | `Optional[datetime]` | `None` | Timezone-aware, kept in UTC, required when the reason is `rate-limited` |
| `ThrottleState` | `running` | `int` | required | An integer of at least `RUNNING_MIN` (0) |
| `ThrottleState` | `max_running` (`max-running`) | `int` | required | An integer of at least `MAX_RUNNING_MIN` (0), 0 for no cap |
| `ThrottleState` | `starts` | `int` | required | An integer of at least `STARTS_MIN` (0) |
| `ThrottleState` | `max_starts` (`max-starts`) | `int` | required | An integer of at least `MAX_STARTS_MIN` (0), 0 for no cap |
| `ThrottleState` | `window_s` (`window-s`) | `int` | required | An integer of at least `WINDOW_S_MIN` (1), in seconds |
| `ThrottleState` | `hold_until` (`hold-until`) | `Optional[datetime]` | `None` | Timezone-aware, kept in UTC |
| `ThrottleState` | `hold_met_by` (`hold-met-by`) | `Optional[str]` | `None` | The task that met the rate limit |
| `ThrottleState` | `waits` | `List[ThrottleWait]` | `[]` | Each wait checked as `ThrottleWait` |
| `ThrottleState` | `warnings` | `List[str]` | `[]` | What the throttle could not do |

### The exceptions

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule.

[`slot/exception/throttle_slot_exceptions.py`](slot/exception/throttle_slot_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidThrottleSlotException` | Base class of every exception raised while validating a throttle slot. |
| `SEThrottleSlotInvalidForced` | An invalid ``forced`` is provided, or a forced slot has no warning. |
| `SEThrottleSlotInvalidRepository` | An invalid ``repository`` is provided. |
| `SEThrottleSlotInvalidRun` | An invalid ``run`` is provided. |
| `SEThrottleSlotInvalidSlotId` | An invalid ``slot_id`` is provided. |
| `SEThrottleSlotInvalidTakenAt` | An invalid ``taken_at`` is provided. |
| `SEThrottleSlotInvalidTask` | An invalid ``task`` is provided. |
| `SEThrottleSlotInvalidWarning` | An invalid ``warning`` is provided. |

[`wait/exception/throttle_wait_exceptions.py`](wait/exception/throttle_wait_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidThrottleWaitException` | Base class of every exception raised while validating a throttle wait. |
| `SEThrottleWaitInvalidReason` | An invalid ``reason`` is provided. |
| `SEThrottleWaitInvalidSince` | An invalid ``since`` is provided. |
| `SEThrottleWaitInvalidTask` | An invalid ``task`` is provided. |
| `SEThrottleWaitInvalidUntil` | An invalid ``until`` is provided. |

[`state/exception/throttle_state_exceptions.py`](state/exception/throttle_state_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidThrottleStateException` | Base class of every exception raised while validating a throttle state. |
| `SEThrottleStateInvalidHoldMetBy` | An invalid ``hold_met_by`` is provided. |
| `SEThrottleStateInvalidHoldUntil` | An invalid ``hold_until`` is provided. |
| `SEThrottleStateInvalidMaxRunning` | An invalid ``max_running`` is provided. |
| `SEThrottleStateInvalidMaxStarts` | An invalid ``max_starts`` is provided. |
| `SEThrottleStateInvalidRunning` | An invalid ``running`` is provided. |
| `SEThrottleStateInvalidStarts` | An invalid ``starts`` is provided. |
| `SEThrottleStateInvalidWaits` | An invalid ``waits`` is provided. |
| `SEThrottleStateInvalidWarnings` | An invalid ``warnings`` is provided. |
| `SEThrottleStateInvalidWindow` | An invalid ``window_s`` is provided. |

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
throttle/
├── __init__.py     # The throttle models package
├── slot/           # ThrottleSlot, the slot an agent holds on the machine
│   ├── slot.py     # Repository, run, task, taken_at, forced and warning, with their validators
│   └── exception/  # SEInvalidThrottleSlotException and its field errors
├── state/          # ThrottleState, the figures and the hold the progress report shows
│   ├── state.py    # Running, starts, caps, window, hold, waits and warnings, and lines()
│   └── exception/  # SEInvalidThrottleStateException and its field errors
└── wait/           # ThrottleWait, an agent waiting for a slot or a start
    ├── enums.py    # ThrottleWaitReason: rate-limited, running-full, starts-spent
    ├── wait.py     # Task, reason, since, until and the progress report summary
    └── exception/  # SEInvalidThrottleWaitException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/model/engine/orchestrator/limit/throttle -n 2
```

## 📖 Related documentation

- [Credit models](../credit/README.md), the other half of the limits of the machine, one budget per provider.
- [Orchestrator models](../../README.md), the folder that holds the limits, the runs and the progress report.
- [Harness configuration](../../../../core/config/README.md), where the `orchestrator.throttle` keys are checked.
- [REQ-T06-28, running agents and starts per minute capped across every session](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) and [REQ-T06-31, heavy checks never wait on themselves](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md).
- [S-F5-01, the progress report](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) and [BR-F5-09, the machine is never saturated](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).
- [D37, Pydantic models, layers and no class methods](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
