<p align="center">
  <h1 align="center">🕸️ <code>orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The orchestrator</b> runs a ticket's work: it decides which agent may start, and when. Its <b>credit check</b> is
  the one place where every session and every run of the machine takes its share of a provider's <b>budget of requests
  and tokens per minute</b>, and holds new agents after a <b>rate-limit answer</b>, without ever stopping a running
  agent.
</p>

> [!NOTE]
> **Status:** the credit check of `credit/` exists. Its configuration keys and its folder are **Proposed**, awaiting
> the owner's confirmation (see [Business logic](#-business-logic)). The other parts of the orchestrator, the task
> graphs, the agent runs, the worktrees, the journal, the hand-offs, the fixed commands, the limits and the progress
> report, are built by their own tickets of the roadmap and are described here only for the processes they start
> (see [The processes of the orchestrator](#the-processes-of-the-orchestrator)). The retry of a failed agent run comes
> in T5.24.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The orchestrator is the layer of `src/hscaffold/` that runs a ticket. It sits above the models and the exceptions:
it imports `hscaffold.model` (the credit policy, shares, holds, waits and grants) and `hscaffold.core.exception`, and only
the `command/` layer calls it. The layout is set in
[the repository layout](../../../../docs/specs/03-technical/repository-layout.md) (D438).

The credit check serves the machine: one check per provider, shared by every session of the AI coding tool and every
run of the machine, through files in the user's folder, so that runs of several repositories draw on one budget.

| Delivers | Specification |
| --- | --- |
| One credit check per provider, shared by every session and every run | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) |
| A running agent is never stopped, the machine is never saturated | [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| Running a ticket in waves, with agents that wait for their share | [UC-F5-04](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| The progress report, in which a waiting agent is shown | [S-F5-01](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), [REQ-T06-06](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) |

The orchestrator of the T6 capability is specified in
[t06-orchestrator](../../../../docs/specs/03-technical/t06-orchestrator/README.md).

## 💼 Business logic

A provider's budget is spent by all the sessions together. Without one shared check, two tickets run at once would each
see a free budget and overrun it, and a rate limit met by one session would be ignored by the others.

| Rule | Why it matters | Source |
| --- | --- | --- |
| An agent starts only when its share of the provider's budget is free, and waits otherwise | The machine never sends more requests or tokens per minute than the budget allows | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| Every session draws on the same budget | Two tickets run on the same machine never double the budget | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| After a rate-limit answer, no session starts a new agent for that provider until the delay has passed | A provider that has said no is not asked again at once | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| With no delay given, the back-off doubles from 30 seconds up to 10 minutes | The wait grows while the provider keeps refusing, and never exceeds 10 minutes | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| **A running agent is never stopped**: a rate limit holds only new agents | A finished or half-finished piece of work is never thrown away by a limit | [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| A share above the whole budget is refused at once | Such an agent could never start, so it fails early instead of waiting for ever | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| A lock the system releases when its holder dies | A killed run never leaves the budget blocked | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |

**Proposed, not yet confirmed:** the keys of `orchestrator.credit` in `harness.yaml`, the budgets per provider, the
default values and the folder `~/.hscaffold/credits/` are Proposed in REQ-T06-09 and D41, waiting for the owner's
confirmation. The code follows them as written, and a provider without a budget is granted at once.

## ⚙️ How it works

Before an agent starts, the caller asks the credit check for a share of one provider. The check reads the provider's
hold, then the live shares of every session, and grants the share or says why the task waits. A grant is written as a
share file, and given back when the agent ends. A rate-limit answer writes a hold that every session reads.

```mermaid
flowchart TD
    A[Agent ready] --> B{try_take}
    B -->|hold in force| W[CreditWait: rate limited]
    B -->|budget spent| W2[CreditWait: requests or tokens spent]
    B -->|budget free| G[CreditGrant, share file written]
    W --> C[take waits and tries again]
    W2 --> C
    C --> B
    G --> R[Agent runs]
    R -->|rate-limit answer| H[report_rate_limit writes the hold]
    R -->|ends| GB[give_back removes the share]
    H --> B
```

The mechanism, in the order it runs:

1. **Each provider has one ledger.** `CreditCheck` keeps one [`CreditLedger`](limit/credit/ledger/ledger.py) per provider,
   in `~/.hscaffold/credits/<provider>/`. Its folder holds `ledger.lock`, `hold.json` and `shares/`, one JSON file per
   live share. A provider with no budget and no hold is granted at once, without touching the disk.
2. **Every read and write is under the ledger lock.** [`FileLock`](../../core/file/lock/lock.py) takes an exclusive lock on
   one file with `flock` on POSIX and `msvcrt` on Windows, and waits up to 10 seconds. The lock is held through an open
   handle, so the system drops it when the process dies, even when killed.
3. **Live shares are read, dead ones dropped.** `live_shares()` keeps the shares whose holder still holds its lock, and
   removes the files of those whose holder is gone, so a crashed agent never keeps a share.
4. **A try decides.** [`CreditCheck`](limit/credit/check.py) `try_take` refuses a share above the whole budget with
   `SECreditShareAboveBudgetError`. Otherwise it returns a `CreditWait` while a hold is in force, when the requests per
   minute are spent, or when the tokens per minute are spent. When the budget is free, it writes the share and returns
   a `CreditGrant` with a new share identifier.
5. **`take` waits.** The asynchronous `take` retries `try_take` every half second (`POLL_INTERVAL_S`). With a timeout
   it raises `SECreditTimeoutError` when no grant came in time. While it waits, the wait is kept in `waits`, which the
   progress report reads as a `summary`.
6. **A rate limit holds every session.** `report_rate_limit` writes `hold.json` with the time until which no session
   starts a new agent for the provider. With the delay the provider gives, the hold lasts that long. Without one, it
   lasts the back-off of the policy: 30 seconds, doubled at each further refusal, and never more than 10 minutes. A
   hold never shortens an existing one.
7. **A share is given back.** `give_back` removes the share file. When the agent met no rate limit after its share was
   taken, the back-off of the provider resets to zero.
8. **Nothing running is touched.** A hold, a refusal and a timeout only stop new grants. No grant is changed or taken
   back by a limit.

The policy of the budgets and the back-off, the grants and the waits are models, described in
[the credit models](../../model/engine/orchestrator/limit/credit/README.md).

### The processes of the orchestrator

Every process the orchestrator starts is started by an `AsyncRunnable` of
[`runnable/`](../../core/runnable/asynchronous.py), one instance per run, built by its `RunnableFactory` in the `factory/`
folder beside it. The inputs go to the factory, `create()` builds the runnable, `await runnable.execute()` initialises,
runs and always closes it, and the result is read from its attributes. A process is started with
`asyncio.create_subprocess_exec` on an argument list, never through a shell, and `close()` kills one still running.

| Runnable | Built by | Starts | Result |
| --- | --- | --- | --- |
| [`AgentRun`](run/agent/agent.py) | [`AgentRunFactory`](run/agent/factory/factory.py), from an adapter and an `AgentRequest` | The AI coding tool's headless command, in a process group of its own, with the prompt on its standard input | `result`, an `AgentResult` |
| [`FixedCommand`](run/command/command.py) | [`FixedCommandFactory`](run/command/factory/factory.py), from an argument list and a folder | One fixed command, its error output merged into its output | `result`, a `FixedCommandResult` |
| [`GitCommand`](../../core/git/command/command.py) | [`GitCommandFactory`](../../core/git/command/factory/factory.py), one per call of `GitProcess` | `git -c core.quotepath=false <arguments>`, with `GIT_TERMINAL_PROMPT=0` | Its exit code and output |

- **An agent run** checks in `initialize()` that the tool is installed and has a headless mode (the adapter's
  `check_available()`, a coroutine), reads the lacks that matter to a run and builds the command, so that a tool that
  cannot run starts no process and raises `SEAgentUnavailable`. `run()` starts the tool, waits for its answer within
  the request's `timeout_s` and reads it back with the adapter. Past the timeout, the whole process group is killed
  (`os.killpg` on Linux and macOS, `taskkill /F /T` on Windows, so that a grandchild holding the pipes never keeps
  the run waiting) and `SEAgentTimeout` is raised. An answer that cannot be read raises `SEAgentOutputUnreadable`.
- **A fixed command** checks its folder and its executable in `initialize()`, raising `SEFixedCommandUnstartable`. A
  non-zero exit code raises nothing: the result is `FAILED` and keeps the code and the output.
- **Git** runs through [`GitProcess`](../../core/git/process/process.py), which builds and awaits one `GitCommand` per call. A Git
  that cannot start or exceeds its timeout raises `SEGitError`. `WorktreeFolder`, `HandoffFile` (whose
  `folder` is `async def folder()`, and which integrates the hand-offs of a wave) are therefore coroutines, awaited by
  their callers.

## 🕸️ Code graph

![graphify graph of orchestrator](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `JournalRecorder` (21 edges),
`CreditLedger` (20 edges), `WorktreeFolder` (17 edges) and `CreditCheck` (16 edges). The
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/orchestrator
```

## 📁 Structure

```text
orchestrator/
├── README.md                     # this page
├── __init__.py                   # the package marker, empty
├── limit/                        # the limit on agents, CPU and memory, written by its own ticket
│   ├── credit/                   # the one credit check per provider (REQ-T06-09)
│   │   ├── check.py              # CreditCheck: try_take, take, give_back, report_rate_limit, shares, waiting
│   │   ├── exception/            # the SECreditError family, re-exported by its __init__.py
│   │   │   └── credit_errors.py  # SECreditError and its four subclasses
│   │   └── ledger/
│   │       └── ledger.py         # CreditLedger: the provider's folder, its shares and its hold
│   └── machine/                  # the machine meter, written by its own ticket
├── run/
│   ├── agent/                    # agent runs: AgentRun, one AsyncRunnable per agent, and its factory in factory/
│   ├── command/                  # FixedCommand, one AsyncRunnable per fixed command, and its factory in factory/
│   │   └── exception/            # the graph and fixed command errors, written by their own tickets
│   ├── graph/                    # the task graph of a plan, written by its own ticket
│   ├── journal/                  # JournalRecorder: state.json, read, recorded and saved; resume/ plans the waves left
│   └── progress/                 # the progress report, written by its own ticket
└── worktree/                     # WorktreeFolder: the worktrees of a run, and the guard of the Git actions
    └── handoff/                  # HandoffFile: saves, reads and removes the hand-offs, and integrates a wave
```

### The credit files

| File | Holds |
| --- | --- |
| `check.py` | `CreditCheck`, the one check per provider: the policy, the folder, the clock, the ledgers and the waits |
| `ledger/ledger.py` | `CreditLedger`, the state of one provider shared by every session |
| [`core/file/lock/lock.py`](../../core/file/lock/lock.py) | `FileLock`, the lock of one file, released by the system when its holder dies |
| `exception/credit_errors.py` | `SECreditError` and `SECreditDelayError`, `SECreditFolderError`, `SECreditShareAboveBudgetError`, `SECreditTimeoutError` |

The models the check uses (`CreditPolicy`, `CreditBudget`, `CreditShare`, `CreditGrant`, `CreditHold`, `CreditWait`)
live in [`model/credit/`](../../model/engine/orchestrator/limit/credit/README.md), as the models of every layer do (D37).

## 🚀 Usage

The check is built once for a policy and used by every agent of the process:

```python
from pathlib import Path

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck

check = CreditCheck(policy, folder=Path.home() / ".hscaffold" / "credits")
grant = await check.take("claude", "T5.14-K12", share, timeout_s=3600)
try:
    ...  # the agent runs
finally:
    check.give_back(grant)
```

When an agent meets a rate-limit answer, the caller reports it with `check.report_rate_limit("claude", delay_s)`, with
`delay_s` the delay the provider gives, or `None` for the back-off. The `waiting` property and `folder` read the state of
the check without changing it.

One agent runs through one `AgentRun`, built by its factory and executed once:

```python
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory

run = AgentRunFactory(adapter, request).create()
await run.execute()
result = run.result  # the status, the output and the lacks of the run
```

## ✅ Testing

```bash
uv run pytest tests/engine/orchestrator/credit -n 2
uv run pytest tests/engine/orchestrator/run/agent tests/engine/orchestrator/run/command -n 2
```

The tests of this folder live in `tests/engine/orchestrator/`, and mirror its layout. The tests use real folders and real lock
files rather than mocks.

## 📖 Related documentation

- [t06-orchestrator](../../../../docs/specs/03-technical/t06-orchestrator/README.md): the capability this folder builds.
- [REQ-T06-09, one credit check shared by every session](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md).
- [D41, one credit check shared by every session](../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).
- [BR-F5-09, the machine is never saturated](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).
- [UC-F5-04, run a ticket in waves](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
- [S-F5-01, progress report](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).
- [REQ-T06-06, progress report every two minutes](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md).
- [REQ-T06-08, limits on agents, CPU and memory](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md) (D438).
- [The credit models](../../model/engine/orchestrator/limit/credit/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
