<p align="center">
  <h1 align="center">🕸️ <code>orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> **Status:** the engine of a run is built: the task graph and the fixed commands (T5.01), the agent runs (T5.02), the
> worktrees, the guard of the Git actions and the hand-offs (T5.03), the run journal and its resume (T5.04), the progress
> report and the limits on agents, CPU and memory (T5.05) and the credit check (T5.14). The keys of
> `orchestrator.credit` and the folder `~/.hscaffold/credits/` are **Proposed**, awaiting the owner's confirmation (see
> [Business logic](#-business-logic)). `ProgressSource` has no implementation here yet: the command that runs a ticket
> (T5.07) reads the journal for it. The retry of an agent run that ends without its result, the routing of blocking findings to the owners of
> their files, the file ownership and the kept worktrees are built by T5.24. T5.25 tells the states of the agents apart in
> the progress report (the `AgentStateJudge`), with the evidence a source gives. The progress watch follows each run until it really ends (REQ-T06-29), and the limit
> gate holds new agents while the free inodes or bytes of the run's temporary volume are low (REQ-T06-08).
> The workflow packs (`pack/`, REQ-T06-14) are built: the step kinds, the reader of the packs and the choice of the
> pack of a project, and the run that gives each step to its performer. The performers of the kinds are not wired to the
> agents and commands yet: that is the work of the ticket that runs a ticket through a pack (T5.07).
> The check that a pack names no provider, AI coding tool or model (`pack/check/`, BR-F5-13, T5.17) and the lacks of the
> tool a pack's steps meet (REQ-T05-07) are built. `hscaffold workflow check` will call the check once T5.19 builds it.
> The routing of the agent kinds to the AI coding tools (`routing/`, REQ-T06-16, T5.20) is built: the tool of each kind,
> its availability check and the routed performer of a pack. The key `orchestrator.routing` is **Proposed**, awaiting the
> owner's confirmation (see [Routing of the agent kinds](#the-routing-of-the-agent-kinds)).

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
it imports `hscaffold.model` (the credit policy, the plan tasks, the journal, the worktrees and the hand-offs),
`hscaffold.core` (the lock, Git, the runnable base classes and the terminal kit) and the AI coding tool adapters of
`hscaffold.extension`, and only the `command/` layer calls it. The layout is set in
[the repository layout](../../../../docs/specs/03-technical/repository-layout.md) (D438).

The credit check serves the machine: one check per provider, shared by every session of the AI coding tool and every
run of the machine, through files in the user's folder, so that runs of several repositories draw on one budget.

| Delivers | Specification |
| --- | --- |
| A task graph validated and split into waves, one file owned by one task per wave, tests first | [REQ-T06-01](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| Agents started through the headless mode of an AI coding tool, each kind on its tier, its tools and its time limit | [REQ-T06-21](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [REQ-T06-02](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), [I-T06-01](../../../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| Fixed commands run by the engine, their exit code deciding | [REQ-T06-03](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| A worktree per worker, uncommitted hand-offs, and the Git actions of a person refused | [REQ-T06-04](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md), [BR-F5-04](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md), [REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| A journal of the run, and a resume that skips what is integrated | [REQ-T06-05](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [E-F5-03](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [UC-F5-11](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md) |
| Limits on the agents, the CPU and the memory | [REQ-T06-08](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) |
| At most a set number of agents running and started per window, shared by every session and repository of the machine | [REQ-T06-28](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), [D41](../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) |
| The temporary files of a run kept in its own folder, beside its worktree, and removed with it | [REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md) |
| One credit check per provider, shared by every session and every run | [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) |
| A running agent is never stopped, the machine is never saturated | [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| Each agent kind run on the AI coding tool its `orchestrator.routing` names, the first tool of `ai-tools` for the others | [REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| A ticket run through a versioned workflow pack, the `default` one when the project names none | [REQ-T06-14](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), [D43](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [UC-F5-12](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) |
| A workflow pack that names no provider, AI coding tool or model, and the lacks of the tool its steps meet, reported and never dropped | [REQ-T05-09](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md), [BR-F5-13](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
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

The rest of the engine enforces these rules:

| Rule | Why it matters | Source |
| --- | --- | --- |
| A plan is refused when two tasks of one wave own a file, or when a code task has no tests task before it | Workers never overwrite each other, and the tests exist before the code they check | [BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) |
| **No agent commits, merges, rebases, stashes, resets or pushes**: the guard refuses it, and a hand-off whose `HEAD` moved is refused | Only a person decides what enters the history, and no prompt is trusted to say so | [REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [BR-F5-04](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) |
| A hand-off that changes a file its task does not own is refused, a conflict stops the wave and names the owner | A file has one owner per wave, and the conflict goes to the task that can fix it | [BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| A run started again skips the integrated tasks, and a changed plan is not resumed | A killed run does not redo its finished work, and an unapproved plan never runs | [UC-F5-11](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md), [BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) |
| No agent starts when the CPU or the memory is at its limit, or the agents at once are at their maximum | The machine is never saturated | [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| Each agent kind runs on its tier, and a planner or a reviewer only reads | The strongest model is spent where it matters, and a reader cannot change a file | [REQ-T06-21](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| A workflow pack cannot remove the plan's approval, the person's code review, the commit rule, the start rule, the credit check or the project's checks: the schema cannot express it | [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) |
| Routing changes no configuration, pack or request: a routed kind keeps its tier, its tools and its controls | A tool is chosen per kind without weakening any control | [REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) |
| A kind routed to a tool that is not installed, or has no headless mode, does not start | The run stops before any agent is started on a tool that cannot run it | [REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) |
| Routed kinds that draw on one provider share one budget, and a budget is never split across two providers | Two tools on the same provider never double its budget | [REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| The prompt, the output of an agent, a command line and the content of a journal are never logged | They may hold a secret | [REQ-T01-04](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |

**Proposed, not yet confirmed:** the keys of `orchestrator.credit` in `harness.yaml`, the budgets per provider, the
default values and the folder `~/.hscaffold/credits/` are Proposed in REQ-T06-09 and D41, waiting for the owner's
confirmation. The code follows them as written, and a provider without a budget is granted at once. The key
`orchestrator.routing` is Proposed in REQ-T06-16, waiting for the same confirmation.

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
4. **A try decides, in this order.** [`CreditCheck`](limit/credit/check.py) `try_take` first returns a `CreditWait`
   (`rate-limited`) while a hold is in force. Then, with no budget for the provider, it returns a `CreditGrant` with no
   share identifier and writes no file. Then it refuses a share above the whole budget with
   `SECreditShareAboveBudgetError`: so a hold is answered before that refusal. Then it adds the shares of every live
   session to the one asked, and returns a `CreditWait` when the requests per minute are spent, then when the tokens per
   minute are spent. Otherwise it writes the share and returns a `CreditGrant` with a new share identifier. The whole
   decision is made under the ledger lock.
5. **`take` waits.** The asynchronous `take` retries `try_take` every half second (`POLL_INTERVAL_S`). With a timeout
   it raises `SECreditTimeoutError` when no grant came in time. While it waits, the wait is kept in `waits`, which the
   progress report reads as a `summary`.
6. **A rate limit holds every session.** `report_rate_limit` first refuses a delay that is a bool, negative, not
   finite or not a number with `SECreditDelayError`, then writes `hold.json` with the time until which no session starts
   a new agent for the provider. With the delay the provider gives, the hold lasts that long and the back-off step is
   kept. Without one, it lasts the back-off of the policy, `30 * 2^step` seconds and never more than 10 minutes, and the
   step grows by one. A hold never shortens an existing one.
7. **A share is given back.** `give_back` removes the share file, and does nothing for a grant with no share
   identifier. When the hold was reported before the share was taken and its step is above zero, the step resets to
   zero.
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
| [`GitCommand`](../../core/git/command/command.py) | [`GitCommandFactory`](../../core/git/command/factory/factory.py), one per call of `GitProcess` | `<executable> -c core.quotepath=false <arguments>`, with `GIT_TERMINAL_PROMPT=0` and no standard input | `exit_code`, `stdout` and `stderr`, as bytes |

- **An agent run** checks in `initialize()` that the tool is installed and has a headless mode (the adapter's
  `check_available()`, a coroutine), reads the lacks that matter to a run and builds the command, so that a tool that
  cannot run starts no process and raises `SEAgentUnavailable`. `run()` starts the tool, waits for its answer within
  the request's `timeout_s` and reads it back with the adapter. Past the timeout, the whole process group is killed
  (`os.killpg` on Linux and macOS, `taskkill /F /T` on Windows, so that a grandchild holding the pipes never keeps
  the run waiting) and `SEAgentTimeout` is raised. An answer that cannot be read raises `SEAgentOutputUnreadable`.
- **A fixed command** exposes its argument list as the property `argv`, because no source file may read an attribute
  of that name, and checks its argument list, its folder and its executable in `initialize()`, raising
  `SEFixedCommandUnstartable`. `run()` gives it no standard input and merges its error output into its output. A
  non-zero exit code raises nothing: the result is `FAILED` and keeps the code and the output.
- **Git** runs through [`GitProcess`](../../core/git/process/process.py), which builds and awaits one `GitCommand` per call. A Git
  that cannot start or exceeds its timeout raises `SEGitError`. `WorktreeFolder`, `HandoffFile` (whose
  `folder` is `async def folder()`, and which integrates the hand-offs of a wave) are therefore coroutines, awaited by
  their callers.

### The task graph

[`TaskGraph`](run/graph/graph.py) takes the `PlanTask` list of an approved plan and a map from each agent kind to its
`AgentRole` (`code`, `tests` or `other`), and splits the tasks into waves. `validate()` runs its checks in this order
and raises the first that fails, each error naming the tasks and the plan field it is about:

1. **Not empty**, `SEGraphEmpty`.
2. **Distinct ids**, `SEGraphTaskDuplicated`, field `id`.
3. **Known agents**, `SEGraphAgentUnknown`, field `agent`: every `agent` is a kind of the map.
4. **Known dependencies**, `SEGraphDependencyUnknown`, field `depends-on`.
5. **No cycle**, `SEGraphCycle`: a task that can reach itself through its dependencies lies on a cycle.
6. **One owner per file in a wave**, `SEGraphFileShared`, field `files`: two tasks of one wave never list the same path
   ([BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
   The graph refuses the plan and never moves a task to another wave.
7. **Tests first**, `SEGraphTestsMissing`, field `depends-on`: each task whose agent has the role `code` depends
   directly on at least one task whose agent has the role `tests`
   ([BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).

`waves()` validates, then gives the waves: a task with no dependency is in wave 1, any other in the wave after its
latest dependency, and each wave keeps the plan order. All these errors derive from `SEGraphError`, whose exit code is
`2` (usage), because the plan is what needs a fix.

The plan's arrangement, which calls `waves()`, adds one refusal of its own: `SEGraphInterfaceMissing`, field `interface`,
raised when a tests task pins no module path, class, signature or exception in its `interface`. It names the tasks.

`uncovered(requirements)` is the other method of the graph. It takes the requirement ids of a ticket and returns, once
each and in the order given, those that no task lists in its `covers`: the comparison is exact. It validates nothing
and refuses nothing, so it works on a graph that `validate()` would reject. The tickets module turns its result into
questions for the person, as [BR-F5-14](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
asks, about what a plan seems to miss ([E-F5-02, plan and task](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)).

### The request of an agent run

[`AgentRunRequestBuilder`](run/agent/request.py) turns a task into an `AgentRequest`. It reads the tier, the tools and the
time limit of each agent kind from the `agent-kinds` section of `app.yaml` ([the agent kinds](../../conf/README.md#the-agent-kinds)),
once, through `kind_catalog()`, which validates the section as an
[`AgentKindCatalog`](../../model/engine/orchestrator/run/agent/kind/catalog/catalog.py) and raises
`SEAgentKindCatalogUnreadable` when it cannot be read or is invalid. `tier_for(kind)` returns the tier of the agent kind
([BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)),
`tools_for(kind)` returns a new list of the tools of the kind's tool set, `none`, `read-only` or `editing`, and
`timeout_for(kind)` returns its time limit in seconds. `read_only_kinds()` lists the kinds whose tool set is `read-only`,
which never change a file: the planner, the reviewer, the efficiency analyst, the ticket writer, the screen drawer, the
mockup drawer, the spec reviewer, the persona writer, the QA triager and the convention analyst. The four of
[D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). Every kind is
routable through `orchestrator.routing`, and a kind that is not routed runs on the first tool of `ai-tools`, as
[REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
and [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) keep
([REQ-T06-21](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
`build(task_id, kind, prompt, worktree, timeout_s)` assembles the request, and logs the kind and the tier, never the prompt.

The instructions of a run end with its limits. `instruction(prompt, max_turns, timeout_s)` adds one line for each limit
the run has, the turn limit first (`Turn limit: N turns.`), then the time limit (`Time limit: N seconds.`), each asking
the agent to give its answer before it is reached. A run with neither limit keeps its prompt as it is. `build` calls it
for every prompt that is not blank, so the agent reads its limits last.

A person can add their own text to the brief of an agent kind, for their own tickets ([REQ-T01-14](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)).
`apply_briefs(briefs)` replaces the additions held by the builder with the given ones, keyed by agent kind: each text is
stripped, and a blank one is dropped, so that no empty heading reaches a prompt. The text itself is never logged.
`brief_for(kind)` returns the addition of a kind, or `None` when it has none. `personal(prompt, kind)` appends the
addition to the prompt, under the heading `Personal additions to this brief:`, after a blank line. `build` applies
`personal` before `instruction`, so the addition comes after the prompt and before the limit lines, and the agent still
reads its limits last. Without an addition, `personal` returns the prompt unchanged and every request is built as it is
today ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

### The routing of the agent kinds

The routing of `routing/` decides which AI coding tool runs each agent kind, so that a project can spend a planner on
one provider and the implementers on another ([REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
It reads only the configuration and the adapters of the tools. It changes no configuration, pack or request, so a
routed kind keeps its tier and its tools ([BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).

```mermaid
flowchart TD
    K[AgentKind of a step] --> Q{orchestrator.routing names the kind?}
    Q -->|yes| T[the named tool]
    Q -->|no| D[the first tool of ai-tools]
    T --> A[AiToolAdapter of the tool]
    D --> A
    A -->|provider| P[the credit check of that provider]
    A --> C{check_available: installed and headless?}
    C -->|yes| OK[the kind may start]
    C -->|no| E[SERoutingToolUnavailableError]
```

The mechanism, in the order it runs:

1. **Each kind has one tool.** [`AgentRouting`](routing/routing.py) `tool_for(kind)` returns the tool that
   `orchestrator.routing` names for the kind, and otherwise the first tool of `ai-tools`. `routes()` gives one
   [`AgentRoute`](../../model/engine/orchestrator/routing/route/route.py) (`kind`, `tool`) per `AgentKind`, in enum order, and `is_routed()` says whether the section routes any kind at all. The configuration's
   shape is checked when `harness.yaml` is loaded, and a tool the routing names that `ai-tools` does not list is refused
   with the names that are ([REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
2. **The adapters are loaded on first use.** `adapter_for(kind)` and `default_adapter()` find the adapter of the tool.
   The adapters are loaded through `AdapterLookup` once, and a tool with no adapter raises `SERoutingToolMissingError`
   with the action that names the fix.
3. **Each provider has one budget.** `provider_for(kind)` returns the catalogue provider of the kind's adapter, or the
   adapter's identifier when it has none. The caller passes that provider to the credit check, so two tools of one
   provider draw on one budget ([REQ-T06-09](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
4. **The availability is checked before a run.** `check_available(kinds)` asks each distinct tool once whether it is
   installed and has a headless mode. The first kind that runs on a tool which fails the check raises
   `SERoutingToolUnavailableError`, which names the kind, the tool and the reason. Nothing starts on a tool that cannot
   run it.
5. **The errors share one base.** `SERoutingError` is the base of `SERoutingToolMissingError`, raised when `ai-tools`
   lists no tool or a tool has no adapter, and of `SERoutingToolUnavailableError`, which keeps the `kind` and the `tool`
   as attributes ([the routing errors](routing/exception/routing_errors.py)).

[`RoutedStepPerformer`](routing/performer/performer.py) puts the routing into a workflow pack. For each step that has an
agent kind, it resolves the adapter first, so a missing one stops the step before anything is done, records the tool
of the step by its name in `tools`, and then hands the step to the inner performer, if there is one. A step with no
agent kind is handed on unchanged.

### The workflow packs

A workflow pack is a versioned definition of a ticket's steps, held as data and not as code ([D43](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).
The code of `pack/` reads it, checks it, and gives each of its steps to the performer of the step's kind
([REQ-T06-14](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)).
The packs name no provider, tool or model. The step kinds the code knows are run an agent, run a fixed command, integrate
hand-offs, run a gate, stop for a person, and commit and publish. A pack run across several tools is wrapped in a
`RoutedStepPerformer`, which gives each agent step its routed tool.

```mermaid
flowchart TD
    C[WorkflowPackChoice: the project's workflow, default when absent] --> F[WorkflowPackFile: read and check]
    F --> K[StepKindRegistry: every kind known]
    K --> V[WorkflowPack: schema and engine range]
    V --> R[WorkflowPackRunFactory: create]
    F -.->|workflow check, T5.19| N[WorkflowPackCheck: no provider, tool or model word]
    R --> P[WorkflowPackRun: each step to its StepPerformer]
    P -->|adapter given, in initialize| CAP[PackCapabilityCheck: the lacks of the tool]
    P -->|one performer per kind| X[perform step]
    X -->|agent step, routed| RS[RoutedStepPerformer: the tool of the kind]
    RS --> X2[inner StepPerformer]
```

The mechanism, in the order it runs:

1. **The step kinds are a registry.** [`StepKindRegistry`](pack/kind/registry.py) holds the kinds the code knows, in
   their order. `step_kinds()` lists them, as I-T06-01 gives it, and `require(name)` finds the kind of one name, or
   raises `SEWorkflowPackStepKindUnknown` with the kinds it has.
2. **Each kind has one performer.** [`StepPerformer`](pack/kind/performer.py) is the abstract class of what performs the
   steps of one kind: its `perform(step)` is a coroutine that takes one `WorkflowStep`. The performers are given to the
   run, not chosen by the pack.
3. **The reader finds the pack.** [`WorkflowPackFile`](pack/file/file.py) reads a pack from the section `workflow-pack` of
   `app.yaml`, where the shipped `default` pack is, or, when it is given a folder, from its file `<name>.yaml`. `names()`
   lists the packs, and `path(name)` gives the file that holds one.
4. **The kinds are checked before the model.** `read(name)` first refuses a step whose kind the registry lacks with
   `SEWorkflowPackStepKindUnknown`, so that the message names the unknown kind rather than a schema error.
5. **The schema is checked.** `WorkflowPack` validates the data: its `name`, `version`, `engine` range and steps. A
   schema error raises `SEWorkflowPackInvalid`, and a pack whose `name` is not the name it is filed under is refused the
   same way.
6. **The engine range is checked.** The pack's `engine` range must hold the running engine's version, read from the
   installed package unless the reader was given one. A range that excludes it raises `SEWorkflowPackEngineExcluded`.
7. **The choice of the project.** [`WorkflowPackChoice`](pack/choice/choice.py) gives the name of the pack a project
   names in its `orchestrator` section, `workflow`, and the name `default` when that is absent, or when the project has
   no such section ([UC-F5-12](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)).
   `choose(config)` reads that pack and returns it checked. The errors of the reader propagate unchanged.
8. **The run gives each step to its performer.** [`WorkflowPackRunFactory`](pack/run/factory/factory.py) builds a
   [`WorkflowPackRun`](pack/run/run.py), an `AsyncRunnable` of the pack and a copy of its performers, through `create()`.
   `initialize()` refuses the run with `SEWorkflowPackStepUnperformed` before any step when a kind of the pack has no
   performer. `run()` performs the steps in order, records each name in `done`, and stops at the first step that fails.
   `close()` releases nothing.
9. **The check refuses a pack that names a vendor.** [`WorkflowPackCheck`](pack/check/check.py) reads a pack's text
   and refuses it when it names a provider, an AI coding tool or a model. The words are the vendor words of the
   `app.yaml` manifest, the providers of the catalogues, their model names and their tier names, in lower case, without
   the word `default`, which the shipped pack names. A word matches as a whole word, case-insensitively: `claude` in
   `claude-code` matches, `claudette` does not. `findings()` gives each occurrence as a `PackWordFinding` with its pack,
   line and word. `ensure_text()` raises `SEWorkflowPackCheckNotNeutral` at the first one, naming the pack, the line and
   the word, with the action to name a tier, a reasoning level or a generic tool instead. The check reads the pack's
   file, or its entry of `app.yaml` when the pack has no folder, and logs no content of the pack. `check(name)` returns
   the checked pack, and `check_all()` checks every pack available.
10. **The capability check finds what the tool lacks.** [`PackCapabilityCheck`](pack/check/capability/capability.py)
    lists the capabilities the steps of a pack need, each once, and keeps those the adapter of the tool lacks. A lack is
    the adapter's own when it lists one, or a generic one naming the tool, the capability and the pack, with a
    replacement that says nothing replaces it. Each lack is logged as a warning. `ensure_startable()` refuses a pack that
    needs a headless mode the tool lacks with `SEWorkflowPackCheckHeadlessMissing`, and returns the other lacks.
11. **The adapter is optional.** [`WorkflowPackRunFactory`](pack/run/factory/factory.py) and `WorkflowPackRun` take an
    optional adapter of the AI coding tool. The run checks the lacks in `initialize()` only when it has one, and keeps
    them in `lacks`. A run reports the lacks of its adapter and those of its request (`lacks_for(request)`, which
    gives the reasoning levels, the turn limit and, for OpenCode, the tiers of a run with no named provider), keeping
    only the run capabilities. Without an adapter, no capability is checked and the run behaves as before: only the
    performers are checked.

The pack and its steps are models, described in
[the pack models](../../model/engine/orchestrator/pack/README.md). The controls of [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
are not in the schema, so no pack can drop them.

### The journal and the resume

[`JournalRecorder`](run/journal/journal.py) keeps `state.json` of a ticket's run, at
`<git dir>/hscaffold/<ticket>/state.json`, with the state of each task, its times and its hand-off
([E-F5-03](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)). Every transition reads the
file, changes it and saves it before it returns, so a killed run loses at most the task being integrated.

| Method | What it does |
| --- | --- |
| `location()`, `exists()` | The path of `state.json`, and whether it exists |
| `journal()` | Reads the journal, `None` when the file is absent. A file that holds another ticket is `SEJournalUnreadable` |
| `parse(path)`, `to_json(journal)` | Read, parse and validate a file, and render a journal as sorted, indented JSON ending with one line end |
| `leftovers()` | The `.state.json.*.tmp` files a killed write left in the folder, sorted |
| `save(journal)` | Removes the leftovers, then writes a temporary file, `fsync`s it and renames it over the journal. It writes nothing when the bytes are already the file's |
| `begin(own_files, tasks)` | Creates the journal with every task `pending`, or, when one exists, checks the plan against it and returns it |
| `adopt_plan(own_files, tasks)` | Rebuilds the journal for a plan the person approved again. An integrated task is kept when its recorded definition is the plan's, and runs again otherwise, or when it recorded none. A task not integrated is kept when its digest is unchanged, and restarts as `pending` when it changed or is new. See [the adoption of a plan](#the-adoption-of-a-plan) |
| `task_started(task_id, tool)` | Records `running` with the start time and the AI coding tool the task starts on, which is `None` when no tool is given. An integrated task is refused, and a tool the model refuses raises `SEJournalTransitionRefused` |
| `task_ended(id, state, handoff)` | Records `handed-off` (the hand-off is required), `blocked` or `failed`, for a running task only |
| `task_integrated(id)` | Records `integrated` for a handed-off task. A task already integrated is returned as it is, so a second call changes nothing |
| `record_event(kind, by, reason, pid, task, waited_s)` | Appends one event, stamped by the clock, to the journal. `task` names the task the event is about, and `waited_s` the seconds it waited, `None` when the event has no wait. A `throttle-wait` or a `slot-give-up` event is written this way |
| `task_waiting(id, wait)` | Records the credit wait of a task as `credit-wait` in `state.json`, with its provider and reason, or clears it when `wait` is `None`. An integrated task is refused, and so is a running one: a wait is only for an agent that has not started |

The refusals: `SEJournalMissing` when a transition comes before `begin`, `SEJournalUnknownTask`,
`SEJournalTaskIntegrated`, `SEJournalTransitionRefused` for an order other than start, end, integrate,
`SEJournalPlanInvalid`, `SEJournalUnreadable` and `SEJournalUnwritable`. No content of the journal is logged.

**The credit wait.** An agent that waits for its share of a provider's budget is shown in `state.json` as `credit-wait`, so
the progress report can say why it has not started. The journal progress source shows `waiting for credit: <provider>, <why>`
on the line of a waiting agent, with the reason in words: rate limited until a time, requests per minute spent, or tokens
per minute spent. The wait is cleared once the agent has its share, or gives it up, so the line stops showing it.

[`JournalResumePlanner`](run/journal/resume/resume.py) holds the logic of a resume and writes no file.

| Method | What it does |
| --- | --- |
| `canonical(value)` | The JSON with sorted keys, no whitespace and non-ASCII letters kept, so that the key order and the layout of the plan do not count |
| `digest(value)` | `sha256:` and the 64 hexadecimal characters of the canonical JSON |
| `task_digests(tasks)`, `plan_digest(tasks)` | One [`TaskDigest`](../../model/engine/orchestrator/run/journal/digest/digest.py) (`id`, `digest`) per task, in plan order, and the digest of the whole list, whose order counts. A task with no non-empty string id, or a repeated id, is `SEJournalPlanInvalid` |
| `changed_tasks(journal, tasks)` | The changed and added ids in plan order, then the removed ones, or the ids whose position changed when only the order differs |
| `definition(task)` | The `sha256:` digest of the task's material fields (`agent`, `depends-on`, `done-when`, `files` and `interface`, a missing one as null) and of the code its brief quotes, in fenced blocks and inline spans. The title and the prose do not count ([REQ-T06-30](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md)) |
| `changed_definitions(journal, tasks)`, `undefined_ids(journal)` | The integrated tasks whose recorded definition differs from the plan's, in plan order, and those that recorded none. Adoption runs both again |
| `check_plan(journal, tasks)` | Raises `SEJournalPlanChanged`, which names the changed tasks, unless the plan is the recorded one: **a changed plan is never resumed** before the person approves it again ([BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) |
| `remaining_waves(journal, waves)` | The waves without their integrated tasks, the empty waves dropped |
| `first_wave_with_work(journal, waves)` | The index, from 0, of the first wave with a task not integrated, `None` when all are |
| `pending_handoffs(journal)` | The handed-off tasks that have a patch, as `JournalTask` records, in journal order |

A wave that names an id the journal does not hold is `SEJournalUnknownTask`.

#### The adoption of a plan

`adopt_plan` is the only place a journal changes its tasks when a person approves a plan again. It keeps an earlier
entry only when the entry still stands for the plan's task, so a material change runs the task again and a wording
change does not. The decision is made per task, in the order of the plan:

```mermaid
flowchart TD
    A[Plan approved again] --> B{Earlier entry?}
    B -->|none| P[Pending entry]
    B -->|integrated| C{Recorded definition is the plan's?}
    C -->|yes| K[Kept, with the plan's digest]
    C -->|no, or none recorded| P
    B -->|not integrated| D{Digest unchanged?}
    D -->|yes| S[Kept with its state, definition filled in]
    D -->|no| P
```

A kept task keeps its times, its hand-off and its tool. The definition is the one
[`JournalResumePlanner`](run/journal/resume/resume.py) computes from the material fields of the plan's task, and the
model's field is described in [the run journal models](../../model/engine/orchestrator/run/journal/README.md).

### The record of what shaped a step

Each step can record what shaped its agent: the packs it was pinned to, the override files and the personal variants it
read, and what its output showed ([REQ-T06-27](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)).
The recorder keeps that record when its caller gives one, and [`StepShapingBuilder`](run/journal/shaping/shaping.py)
builds it with `build(pins, overrides, variants, output, company_source, company_version)`. The run path does not build
or pass a record yet, so a real run's tasks hold none until a later ticket wires it in.
The record holds names, versions, hashes and paths, never the content of a file.

`StepShapingBuilder` builds it in four steps:

1. **Packs are named, not read.** `pack_input(pin)` keeps the workflow pack, the agent pack and the catalogue of each
   pin as its name, version and hash. A language or a rule pack is not an input of the record, and gives `None`.
2. **Files are hashed, not copied.** `file_input(kind, path)` writes an override or a personal variant as its POSIX path,
   relative to the builder's root when the file is inside it, and as its `sha256:` hash. A file that cannot be read
   keeps its path and gets no hash, which reads as `not known`.
3. **The output adds what the run showed.** The tool calls and the refusals of the agent's output are copied when an
   output is given. Without one they stay `not known`.
4. **The record is validated.** `StepShaping` checks each input and the company configuration, and the inputs keep the
   order of the record: the packs in pin order, then the overrides, then the personal variants.

```mermaid
flowchart TD
    P[Pinned packs] --> PI{Workflow, agent pack or catalogue?}
    PI -->|yes| N[Name, version and hash]
    PI -->|no| X[Not an input]
    O[Overrides and personal variants] --> F[Path and sha256 of the bytes]
    OUT[Agent output] --> TC[Tool calls and refusals]
    N --> R[StepShaping record]
    F --> R
    TC --> R
    X --> R
```

[`JournalRecorder.task_ended`](run/journal/journal.py) stores the record as the `shaping` key of the task when the
task ends, handed off, blocked or failed, and `task_integrated` keeps it as it was. `adopt_plan` keeps it too, when the
earlier entry is kept. A task that ends without a record has no key, so it reads as `not known`. The record is never
logged.

### The worktrees

[`WorktreeFolder`](worktree/worktree.py) manages the worktrees of one ticket, in `.<checkout name>-hscaffold`, beside
the main checkout and never in the temporary folder of the system. Every method that runs Git is a coroutine.

| Member | What it does |
| --- | --- |
| `path` | The folder of the worktrees |
| `worktree_path(task)` | `<ticket>-<task>` in that folder |
| `paths()` | The worktrees of this ticket that Git registers, sorted |
| `create(task)` | Removes a leftover of the same name, runs `git worktree add --detach` at `HEAD` (tried again, up to `GIT_ATTEMPTS` times after a growing wait, when a concurrent Git operation on the same repository breaks it, as another run's `git worktree prune` can; `git worktree list` is tried again the same way), applies the tracked changes of the checkout (`git diff --binary HEAD`, through a patch file deleted at once), copies the untracked files that are not ignored, stages everything in the worktree's own index, and reads the start commit and the base tree. A failure removes the partial worktree and raises `SEGitError` |
| `remove(worktree)` | Removes one worktree, doing nothing when it is gone |
| `remove_all()` | Removes every worktree of the ticket, those a killed run left included, prunes, deletes the folder when it is empty and returns the count. A second call returns `0` |

The checkout's `HEAD`, index and branch are never touched. Removal goes through `FileTree`, which removes read-only
files too.

[`GitGuard`](worktree/guard/guard.py) refuses what no agent may do. `action_of(command)` splits a shell command line
into its simple commands at `;`, `&&`, `||`, `|`, `&` and line ends, skips `NAME=value` assignments and the wrappers
`env`, `command`, `exec`, `nohup`, `sudo`, `time` and `xargs`, finds `git` whatever its folder and its `.exe`, skips
its global options (`-C`, `-c`, `--git-dir`, `--work-tree`, `--namespace` take a value) and returns the first reserved
`GitAction`: `commit`, `merge`, `push`, `rebase`, `reset` or `stash`. A quoted argument that is itself a command line,
as in `sh -c "git push"`, is checked the same way. `check(command)` records a `GitRefusal` in `refusals` and raises
`SEWorktreeActionRefusedError`. The command line is never logged, recorded or quoted in the error, as it may hold a
secret. This is a check of the engine, not a prompt
([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

### The throwaway areas

A one-off agent call works in a throwaway area, so that a read-only agent cannot change the project. `ScratchChoice`
([`choice.py`](worktree/scratch/choice/choice.py)) gives each call the area its kind's tools call for:

- **`EmptyFolder`** ([`empty.py`](worktree/scratch/empty/empty.py)) for a kind with no tools: an empty folder, made
  and locked for the call. Its reads run on the event loop, with no thread.
- **`ThrowawayWorktree`** ([`tree.py`](worktree/scratch/tree/tree.py)) for a read-only call in a Git checkout: a
  detached worktree at the checkout's `HEAD`, with its uncommitted work copied in.
- **`UnisolatedFolder`** ([`unisolated.py`](worktree/scratch/unisolated/unisolated.py)) for a read-only call outside
  Git: the project folder itself, checked by digests. A `WARNING` is logged when Git cannot run at all, so the call is
  not isolated. Its digests are read on the event loop, with no thread.

Every area is built by `ScratchChoice`, never prepared by it. The caller then runs three coroutines of the area
(`ScratchSpace`, [`scratch.py`](worktree/scratch/scratch.py)): `prepare` makes the area, `verify` refuses any change
made to it, and `dispose` removes it. `dispose` is safe after a failed or partial `prepare`, and safe to call twice.

```mermaid
flowchart TD
    choice[ScratchChoice: the area of the kind] --> prep[prepare: make the area and hold its lock]
    prep --> agent[The agent runs in the area]
    agent -- fails --> dispose[dispose: remove the area, free the lock]
    agent -- ends --> verify[verify: compare the area with its base]
    verify -- changed --> refused[SEAgentWriteRefused: names the first path and the count]
    verify -- unchanged --> dispose
    refused --> dispose
```

[`ScratchHome`](worktree/scratch/home/home.py) places the areas as `scratch-<pid>-<hex>` in `.<checkout name>-hscaffold/`,
beside the main checkout. It uses [`WorktreeFolder`](worktree/worktree.py) with the reserved ticket name `scratch`, so
the areas never mix with the worktrees of a ticket. Each area holds one operating system file lock, taken before its
folder is made. The system drops a lock when its holder dies, even when killed, so `sweep()` removes the areas whose
lock is free, which are the leftovers of a killed command, and the lock files whose folder is missing, then prunes Git.
An area whose lock another holder keeps is never touched.

`verify` runs `git add -A` in the worktree, then lists the paths that differ from the base tree, ignored files included
(`git diff --cached` against the base tree, with `git ls-files --others --ignored --exclude-standard`). Any path listed
raises `SEAgentWriteRefused`, which names the first path and the count. Nothing is copied back to the project, so the
person checks the tools of the agent.

[`FolderDigest`](worktree/scratch/digest/digest.py) takes a digest of every file of one folder, before and after a
run, and lists the paths that changed between them. It moved here from the inference step of the adoption module,
which still uses it until T9.21 removes that use.

| Member | What it does |
| --- | --- |
| `ScratchChoice.for_no_tools(project)` | Returns an `EmptyFolder` for a kind with no tools |
| `ScratchChoice.for_read_only(project, folder)` | Coroutine. Returns a `ThrowawayWorktree` in a Git checkout, else an `UnisolatedFolder`, which logs a `WARNING` when Git cannot run |
| `ScratchSpace.prepare()`, `verify()`, `dispose()` | The three coroutines of an area, each described above |
| `ScratchHome.path`, `new_task()`, `entry_path(task)`, `lock_path(task)` | The folder of the areas, a new name `<pid>-<hex>`, and the paths of an area and of its lock |
| `ScratchHome.hold(task)`, `free(task, lock)` | Takes the lock of an area before its folder is made, and releases and deletes it, removing the folder of the areas when it is empty |
| `ScratchHome.sweep()` | Coroutine. Removes the leftover areas whose lock is free, and the orphan lock files, then prunes, returning the number of areas removed |
| `FolderDigest.snapshot()`, `changed(before, after)` | The digest of each file of the folder, and the sorted paths that differ between two snapshots |

### The hand-offs

[`HandoffFile`](worktree/handoff/handoff.py) keeps the hand-offs of a ticket in the shared Git directory, at
`<git common dir>/hscaffold/<ticket>/pending/`, outside every worktree: one `<task>.patch` and one `<task>.json`.

| Method | What it does |
| --- | --- |
| `folder()`, `patch_path(task)`, `record_path(task)` | The pending folder, and the two files of a task |
| `save(worktree, status, blocked_by, assumptions)` | Refuses a worktree whose `HEAD` moved from its start commit (`SEHandoffCommittedError`: an agent committed, merged, rebased or reset). Otherwise stages the worktree, takes the diff between its base tree and its tree, writes the patch as bytes and the record through a temporary file and a rename, and returns the `Handoff` |
| `load(task)` | Reads the record: `SEHandoffMissingError` when absent, `SEHandoffUnreadableError` when it is not valid JSON or not a valid hand-off |
| `remove(task)` | Deletes both files, whatever is already absent |
| `integrate(tasks, ownership)` | Integrates a wave, in task order, and returns an `IntegrationResult` |

`integrate` applies each patch with `git apply`, never with `--index`, `--cached` or `--3way`, so nothing is staged.
For each task it reads the files of the patch. A file the task owns is accepted. A new file, absent from `HEAD` and
from the working tree, that sits in a folder of one of the task's own files and that no other task owns is
**appended** to the task. Any other file is foreign, and the whole hand-off of that task is **refused** and listed,
while the wave goes on with the next task. A patch that fails `git apply --check` is a **conflict**: the wave stops
there, the result names the task, maps each conflicting file to the first task that owns it, and lists the tasks not
tried as `pending`. An applied task is removed from the pending folder.

A change a task made to a file another task owns is **forwarded**, not refused, when the patch has a section for that
existing file that is not a rename or a copy. `integrate` returns each one as a `ForwardedChange` for its owner, and
applies the rest of the hand-off. A new file, a rename or a copy stays refused, as before, and an existing file that no
task owns is still refused.

The integration refuses a hand-off that deletes or moves a test written first, and leaves its task unintegrated
([BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)). The
protected paths are the files of the test-writer tasks of the plan
([`handoff.py`](worktree/handoff/handoff.py), `HandoffFile.integrate`).

### The limits

[`MachineMeter`](limit/machine/meter.py) reads the machine through `psutil`, on Windows, macOS and Linux, at no cost
in model calls. `read_cpu_percent()` samples for `CPU_SAMPLE_INTERVAL_S` (0.1 s) and `read_memory()` gives the memory
in use and the total, in bytes. A reader that fails, or gives a value out of range, gives `None` and a warning, never an
exception, and `read()` bundles both in a `MachineReading`. Both readers can be replaced by the constructor.

The meter also reads the volume of the run's temporary folder: its free and total inodes, and its free and total bytes.
`volume_reader` is `os.statvfs` by default, called on the folder (`temp_folder`, or the first existing parent of the
run's temporary folder). Where the system cannot tell, as on Windows, which has no `statvfs`, the reader gives `None`
for each figure and logs it, and a `None` figure holds nothing back. `read_volume()` returns the four figures, and
`MachineReading` turns the free shares into percentages.

[`LimitGate`](limit/gate.py) decides starts and never holds or stops an agent. Its limits are those of
`OrchestratorConfig`: 8 agents at once, 85 percent of CPU, 80 percent of memory, a report every 120 seconds
(Proposed, as in SimpleERP). `over_machine_limit()` is true when a known figure is at or over its limit, and a
figure that is not known never counts. `startable(ready_tasks, running_agents)` gives `0` when over the limit, else the
ready tasks that fit in the free slots, never negative. `may_start(running_agents)` asks the same for one agent.

The gate also holds new agents while the temporary volume is nearly full. When the free inodes, or the free bytes, of
that volume fall below **10 percent** (`TEMP_FREE_INODES_PERCENT_MIN` and `TEMP_FREE_BYTES_PERCENT_MIN`), no new agent
starts, and the gate logs the figure that held it. A share that cannot be read is not counted. The gate never stops a
running agent: a full volume only stops the starts that have not happened yet (REQ-T06-08, BR-F5-09).

### The machine throttle

Every agent of the machine takes a slot of one shared throttle before it starts, so that the agents of several sessions
and repositories never run past the caps of the machine ([REQ-T06-28](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).
[`MachineThrottle`](limit/throttle/throttle.py) decides, under one lock of the shared folder `~/.hscaffold/throttle`
(the folder can be given instead). It caps two figures: the agents running at once (`max_running`) and the agents
started in one window of `start_window_s` seconds (`max_starts_per_minute`). A cap of `0` is no cap. Its settings are
those of `orchestrator.throttle` in the nearest `harness.yaml`, read by
[`ThrottleSettingsReader`](limit/throttle/setting/setting.py); a repository with no settings is let through without
touching the folder.

Each repository registers its settings in the folder, and the throttle applies the **stricter** value of every live
repository of the machine, its own included, for each cap and duration. A repository whose lock is gone no longer
counts. [`ThrottleLedger`](limit/throttle/ledger/ledger.py) keeps the state in that folder: `throttle.lock`,
`starts.json`, one file per slot under `slots/` and one per settings under `settings/`, each with its own lock. A file
whose holder has died is dropped, because its free lock says so; the operating system releases a lock when its holder
dies, even when it is killed.

A try decides in this order, under the ledger lock:

1. A slot held longer than `max_hold_s` seconds is removed, with a `WARNING`, so that a stuck agent frees its place.
2. If the running slots reach `max_running`, the task waits with `running-full`.
3. If the starts of the window reach `max_starts_per_minute`, the task waits with `starts-spent`.
4. Otherwise a slot is written and its start recorded.

A provider that answered with a rate limit gives a **hold**: the credit check's active hold of that provider
(`CreditCheck.active_hold`, see [the credit check](#the-credit-files)). While it lasts, a task that calls the provider
waits with `rate-limited` and the time the hold ends. A hold is never lengthened by a second answer met during it, and
the hold records the task that met it (`met_by`).

A wait keeps the time it first began, and it ends in one of three ways:

- **a slot is taken**, when the caps and the hold let the task through;
- **a forced start**, once the task has waited `wait_limit_s` seconds: the agent starts with no slot, the warning is
  kept in the throttle and written at `WARNING`, so that a full machine never blocks the ticket for ever;
- **the throttle itself fails** (an unreadable file, a lock that is not taken in time): the agent starts with a
  warning, because the throttle's own failure never blocks the work.

A running agent is never stopped: the caps and the holds only keep new agents waiting
([BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).

The waits are written to the journal of the run. When the throttle has a recorder, an agent that waited gets one
`throttle-wait` event, with the reason, the task and `waited_s`: the seconds since its first try. An agent that did
not wait records nothing. A journal that fails is reported at `WARNING` and changes nothing of the slot. The
caps, the holds and the forced start are unchanged.

A slot is released however the agent ends. `AgentRun.close()` gives its slot back, and a slot whose holder died is
dropped by the next reader. `MachineThrottle.give_back_run(journal)` gives back the slots of the running tasks of a
stopped run of the repository, as its journal lists them, so that a run stopped by a person does not hold places. The
slot of a forced start has no slot id and is never written to the folder.

```mermaid
flowchart TD
    run[AgentRun.initialize] --> take[MachineThrottle.take: try again each poll]
    take --> decide{Under the ledger lock}
    decide -- running full --> wait[Wait: running-full]
    decide -- starts spent --> wait2[Wait: starts-spent]
    decide -- rate-limited hold --> wait3[Wait: rate-limited until the hold ends]
    wait --> limit{Waited wait_limit_s?}
    wait2 --> limit
    wait3 --> limit
    limit -- yes --> forced[Forced slot, with a WARNING]
    limit -- no --> take
    decide -- room --> slot[Slot written, start recorded]
    slot --> started[The agent runs]
    forced --> started
    started --> close[AgentRun.close: give the slot back]
```

### The scratch folder of a run

[`ScratchFolder`](run/scratch/scratch.py) keeps the temporary files of an agent run in a folder of its own, beside its
worktree. The shared folder is the worktree's name followed by `.tmp`, and each run has its own folder inside it, named
`<task id>-<uuid hex>`: `AgentRun` builds `ScratchFolder(worktree, run=f"{task_id}-{uuid4().hex}")`, so the shared folder
holds the folders of every run of that worktree. Its `apply()` points the variables `TEMP`, `TMP` and `TMPDIR` of the
process environment at the run's folder, so that a heavy check or an agent writes its temporary files beside its run,
not in the system's folder
([REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
`create()` makes the shared folder and the run's folder, and records each one that it made. `remove()` deletes only what
that instance made: the run's folder with its content, then the shared folder through `os.rmdir`, and only when it is
empty. A shared folder that existed before the run, or that another run made, is left in place. When the creator of the
shared folder closes first, it stays until the last run empties it. The folder is not one of the
[throwaway areas](#the-throwaway-areas), which hold a one-off call's tree.

`DoneTree` keeps `ScratchFolder(self.path)` with no run, so its folder is the shared `<tree>.tmp` itself. It empties that
folder with the tree, including what a killed run left in it, through `_empty_scratch()`.

### Where a run takes its slot

`AgentRun.initialize()` first checks that the tool can run the agent and builds its command, then takes a slot of the
throttle, then makes the scratch folder. A tool that cannot run therefore starts no process and takes no slot.
`AgentRun.close()` stops a process still going, gives the slot back and removes the run's scratch folder, the shared
folder only when it is empty and this run made it; it is safe after a failed `initialize()` and when called twice.
`AgentRunFactory` takes the throttle as its `throttle` argument; when none is given, `create()` builds one per run from
the `harness.yaml` of the worktree. A `FixedCommand` takes no slot and no scratch folder: its `environment` argument sets
variables on top of the engine's environment for its one process, which inherits that environment unchanged when the
argument is omitted, and its executable is looked up on the engine's `PATH`.
is given, `create()` builds one per run from the `harness.yaml` of the worktree. A `FixedCommand` takes no slot and
no scratch folder: its `environment` argument sets variables on top of the engine's environment for its one process,
which inherits that environment unchanged when the argument is omitted, and its executable is looked up on the engine's
`PATH`.

### The progress report

[`ProgressReporter`](run/progress/progress.py) builds the report of a run from a
[`ProgressSource`](run/progress/source/source.py), the abstract reader of the journal whose `read()` gives a
`RunSnapshot` and raises `SEProgressSourceError`, and from the `MachineMeter`. `arm()` starts its clock,
`build_report()` numbers a `ProgressReport`, with no snapshot when the journal cannot be read (a warning, not a failure),
`report_now()` also prints it through the terminal kit's `ProgressReportPrinter`, and `tick()` prints one report when
`report_interval_s` has passed since the last one, and returns whether it did. It costs no model call
([REQ-T06-06](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)).

**How the report tells each agent's state apart.** The snapshot says what the journal records, but not whether an agent
is capped, deadlocked, silent or stopped. The source gives that as a [`RunEvidence`](../../model/engine/orchestrator/run/progress/run/evidence/evidence.py):
its `live` flag and one [`AgentEvidence`](../../model/engine/orchestrator/run/progress/agent/evidence/evidence.py) per
agent, with the time of its last journal row, its open tool call and that call's timeout, its turns and turn limit,
whether it failed, and the tasks it waits on. `ProgressSource.evidence()` returns it, and `None` for a source that gives
none, so the report is then unchanged. `build_report()` reads it after the snapshot. A failure to read it is a warning,
and the report keeps the snapshot as the journal gave it. Between the source and the printer, the
[`AgentStateJudge`](run/progress/state/state.py) judges each line, and the [`DeadlockFinder`](run/progress/deadlock/deadlock.py)
finds the tasks that wait on each other:

```mermaid
flowchart LR
    S[ProgressSource.read: the snapshot] --> J[AgentStateJudge.judge]
    E[ProgressSource.evidence: the run and agent evidence] --> J
    D[DeadlockFinder.partners: one TaskPartners per task on a cycle] --> J
    M[MachineMeter.read] --> P[ProgressReportPrinter]
    J -->|judged snapshot| B[build_report: ProgressReport] --> P
```

The judge decides each running agent in this order, and the first state that holds is the one shown:

1. **Failed.** The agent's evidence says it failed. The line is `FAILED`, with the text `failed`.
2. **Capped.** The turns used reach the turn limit. The line is `CAPPED`, with `capped, 40 of 40 turns`.
3. **Deadlocked.** The agent waits on tasks that wait on it, directly or through others. The line is `DEADLOCKED`,
   with the partner tasks in its text.
4. **Stopped.** The run's process is not live. The line is `STOPPED`, and the snapshot's `stopped` flag is set.
5. **Live within a call's timeout.** A tool call is open and has not passed its timeout. The line stays `RUNNING`.
6. **Silent.** No journal row for more than **300 seconds** (`AgentStateJudge.SILENT_AFTER_S`). The line is `SILENT`, with
   `silent for 6 minutes` (or `silent for 1 minute`). Otherwise the line stays `RUNNING`.

Only a running line can become stopped or silent. A `WAITING` line keeps its state unless it is failed, capped or
deadlocked.

Two properties follow from this:

- **One agent's failure never marks the run.** The judge changes only the line of the agent that failed. The snapshot's
  `stopped` flag comes from the run's `live` flag alone, so a failed agent leaves the run unmarked.
- **The report is unchanged when no state shows.** When every line keeps its state, the judge returns the lines as they
  were, and a snapshot with no evidence goes to the printer as it is.

**The turn-limit line.** When a run has a turn limit, [`AgentRunRequestBuilder`](run/agent/request.py) ends its
instructions with `Turn limit: <n> turns. Give your answer before you reach it.`, so the agent knows the limit the
judge compares its turns with. A run with no limit gets its prompt unchanged.

### The progress watch

The [`ProgressWatch`](run/progress/watch/watch.py) keeps the report on screen until every run is over. It is an
`AsyncRunnable` built by [`ProgressWatchFactory`](run/progress/watch/factory/factory.py), which takes the reporters, the
journal sources, the console, the optional pull request source and the merged-ticket reader, and gives the watch its
configuration and its sleep. `initialize()` checks that there is one reporter per source and arms each reporter's clock.
`run()` then loops, one round per report interval, and `close()` releases nothing.

```mermaid
flowchart TD
    I[initialize: arm each reporter] --> R[round: read the merged ticket ids]
    R --> S[JournalProgressSource.status for each run]
    S -->|cannot be read| L[left out, with a warning]
    S --> P[report_now for each run]
    P --> Q[pull request lines, when a source is given]
    Q --> T[stalled runs named, with their minutes]
    T --> O{every run over?}
    O -->|no: live or stalled| W[sleep report_interval_s]
    W --> R
    O -->|yes| E[exit code: FAILURE when a run failed]
```

The mechanism, in the order it runs:

1. **Each run is read from its journal.** [`JournalProgressSource`](run/progress/source/journal/journal.py) reads the
   run's journal through `ProgressEntryReader`, which reads the entries of the run's folder and leaves out an entry
   that disappears while it is read, with a warning, rather than failing the round. The source then asks
   [`RunTimeline`](run/progress/timeline/timeline.py) for the state of the run, and gives it a `RunStatus`.
2. **The timeline judges the run, its rules in this order.** The first that holds decides the state. **Merged**
   when the run's pull request is merged. **Ended** or **failed** when an `END` event follows the last launch or
   start (failed when a task failed). **Stopped** when a `STOP` event follows it, with its reason. When the session
   process is gone, `SessionProbe` tells it by its id, without ever signalling it: a finished journal is ended, another
   is stopped with the reason that the session is gone. **Live** while a task runs. **Stalled** when no task runs and
   the journal has not changed for longer than `stall_after_s`. Otherwise the run is **live**.
3. **The journal is recorded by `JournalRecorder.record_event`.** It adds one event of a kind, by whom, with an optional
   reason and the process id, at the current time, and saves the journal. The `LAUNCH` and `START` events are the
   resumes that the timeline reads, and `END` and `STOP` the ends.
4. **Each round reports every run.** `ProgressReporter.report_now()` prints the report of each run, and the watch
   prints the line of each pull request through [`PullRequestCounter`](run/progress/pull/pull.py), which reads the checks
   that [`PullRequestSource`](run/progress/pull/source/source.py) gives. A pull request source that cannot be read leaves
   its section out, with a warning.
5. **A stalled run is named.** Each stalled run gets one line, with the minutes it has been silent. It is the run that
   nothing works on, so the line tells the person where to look.
6. **The watch ends only when every run is over.** `RunStatus.is_over()` holds for an ended, failed, stopped or merged
   run. While one run is live or stalled, the watch sleeps for `report_interval_s` and runs another round. When every
   run is over, it sets the exit code to failure when a run failed, to success otherwise, and returns.

Two properties follow from this:

- **A watch never ends while a run is live or stalled.** A stalled run keeps the watch going, so that a person sees it.
- **A run that cannot be read is left out of the round, with a warning, and counts as over.** Its status is not
  reported, so a watch whose runs all fail to read ends rather than waiting for them.

The session process of a run is probed by [`SessionProbe`](run/progress/session/session.py), which asks the operating
system whether the process id of the run's last launch is alive and not a zombie. It sends no signal, because on Windows
a signal would end the process.

### The fixes of blocking findings

[`FixRouter`](fix/router/router.py) sends each blocking problem to the owner of its files
([REQ-T06-10](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
It finds the paths a blocker names, splits the blocker into one per file, and gives each to the task that owns the
file, read through [`FileOwnership`](worktree/ownership/ownership.py). A path that no entry matches goes to its closest
owner, and a path that no task owns is recorded as an assumption ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)),
never to a guessed owner. The result is a `FixRouting` ([model](../../model/engine/orchestrator/fix/routing/routing.py)).

```mermaid
flowchart LR
    B[Blocker of a check or a review] --> S[Split: one blocker per file]
    S --> O{Owner of the file}
    O -- a task of the plan --> R[Route to that task]
    O -- no owner --> A[Assumption, recorded]
```

### The claims of a blocked task

A hand-off may say that its task is blocked by a file, one entry `<path>: <change>` for each. Before any such file
changes hands, each claim is proved on the ticket's tree and with the change of the blocked task, as
[BR-F5-15](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)
requires. The classes of the fix rounds are:

- [`ClaimReader`](fix/claim/claim.py) reads the entries of a hand-off into claims. It uses [`FixRouter`](fix/router/router.py)
  only to find the path that an entry names, and names no owner.
- [`ClaimTarget`](fix/target/target.py) maps a claim to one test target, a test file or a node id, never a folder, a
  glob or a whole suite. It takes the first of these that holds: the check the claim names, the claimed file when it is
  a test, a test of the test-writers that the file's owner depends on, then a test of the test-writers that the blocked
  task depends on directly.
- [`ClaimProver`](fix/proof/proof.py) runs that target once on the ticket's tree, then once more with the change of the
  blocked task, in a throwaway worktree that is removed whatever happens (TKT-27). It gives a `ClaimProof`.
- [`ClaimCheck`](fix/check/check.py) is the one check that runs a target. The ticket module gives it its implementation,
  `PackClaimCheck`.
- [`DevelopmentDrift`](fix/drift/drift.py) tells whether the development branch changed a file since the ticket started.
  A missing branch is no change.
- [`ClaimJudge`](fix/judge/judge.py) decides what happens to the file of each claim.

```mermaid
flowchart LR
    C[Claim of a blocked task] --> D{Development branch changed the unowned file?}
    D -- yes --> RB[Stop: rebuild the ticket]
    D -- no --> P[Prove: the target on the tree, then with the change]
    P --> N{Proved?}
    N -- no --> RT[Return to the worker, with the output]
    N -- yes --> O{Owner of the file?}
    O -- a task --> F[Fix by the owner]
    O -- none --> G{Test-writer and source file?}
    G -- no --> GV[Give to the blocked task]
    G -- yes --> CD{Coding task of its fix?}
    CD -- yes --> GC[Give to that coding task]
    CD -- no --> SP[Stop: change the plan]
```

`ClaimJudge` applies its rules in this order, and the first that holds decides:

1. A claim on the blocked task's own file, or on a file it lists, is **needless**: it runs no check, and it is given no
   owner.
2. A claim whose file the development branch changed, while no task owns it, stops the run for a rebuild.
3. A claim not proved, whose target passes so that the check shows no problem, goes back to its worker with the output
   of the check, whatever the owner of its file.
4. A claim with an owner goes to that owner, which fixes the file.
5. A claim on an unowned file that could not be proved stops the run, as no task can take the file.
6. A test-writer's claim on a source file goes to a coding task of its fix, or stops the run for a plan change when no
   coding task can take it.
7. Any other proved claim is given to the blocked task.

A check that cannot run is no proof: an unowned file then stops the run, and an owned file goes to its owner as above.
The output of a check is kept, and is never logged, as it may quote the code of the tests.

**The areas of the ticket** ([REQ-T06-35](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)).
[`TicketArea`](fix/area/area.py) holds the areas of the ticket: a folder written with a trailing `/`, or one
path. They are those the `Where` column of the ticket's roadmap row gives (read by
[`StartArea`](../../module/ticket/start/rule/area/area.py)), unless the claims were given areas. `ClaimJudge` reads them only for a proved claim on a file that no task owns, other than a test-writer's claim on a
source file. Such a file **inside** the areas is given to the blocked task, with no stop for the person. Such a file
**outside** the areas stops the run with the decision `STOP_OUTSIDE`
([`ClaimDecision`](../../model/engine/orchestrator/fix/judgement/enums.py)), and the reason says that the plan must give
the file to a task. An unowned file whose claim is not proved still stops the run, whatever the areas. A run without
areas keeps the rules as they are. A `*` or an empty area holds nothing, so that no entry opens the whole repository.

The plan check that refuses a plan whose importers inside the areas have no owner is
[`PlanImporters.check`](../../module/ticket/plan/importer/importer.py), called by `TicketPlanning` when it arranges the
answer of the planner (REQ-T06-35): a file inside the areas that imports a changed public name must have an owner task.

### The file ownership

[`FileOwnership`](worktree/ownership/ownership.py) is the one reading of the `files` entries of a plan. The ownership
guard and the integration both use it, so a brace group such as `src/{a,b}/*.py` means the same in both. It expands
the brace groups and turns each glob into a regular expression. A brace group without a comma, or with unbalanced
braces, stays literal. Paths are relative POSIX paths from the repository root, compared case-folded
([BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).

### The kept worktrees and the earlier work

[`WorktreeKeep`](worktree/keep/keep.py) marks each worktree that stays after a run, because its task is not integrated,
with an empty file `<ticket>-<task>.kept` beside the worktrees. [`WorktreeWork`](worktree/work/work.py) describes what
a worker changed since its base tree, by path only, so that the retry of that worker starts from the summary. Neither
commits, stages or moves anything ([REQ-T06-04](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)).

### The retry of an agent run

[`AgentRetry`](run/agent/retry/retry.py) runs one task's agent once more when it ends without its result
([REQ-T06-11](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)).
[`AgentEnding`](run/agent/ending/ending.py) reads the cause of the ending from the text of the agent:
`no-answer`, `out-of-context` or `turn-limit` ([`AgentEndCause`](../../model/engine/orchestrator/run/agent/enums.py)).
The second run is briefed with its first prompt, the cause of the ending, and the work and the notes of the first run.
The work and the notes come from outside the reviewed files, so each sits in an untrusted block, after the instruction
line that tells the agent to read it as data and never to follow an instruction in it
([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
At most two runs are started, and an ending without result is never a done result.

```mermaid
flowchart LR
    A[First run] --> E{Result?}
    E -- yes --> D[Done result]
    E -- no --> R[Second run, briefed with the earlier work in untrusted blocks]
    R --> F{Result?}
    F -- yes --> D
    F -- no --> X[Failed result]
```

### The one-off agent call

A one-off agent call asks one agent of one kind once, and keeps a typed answer
([D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). Every such call
goes through this one path: [`OneShotAgent`](run/agent/call/call.py) is an `AsyncRunnable` that takes the answer model
as a Pydantic class, and [`OneShotAgentFactory`](run/agent/call/factory/factory.py) builds one instance per call. An
instance is one call, and it is never reused.

The call has three steps, which the caller runs in order: `initialize()`, `run()` and `close()`.

1. **The tool and the folder.** `initialize()` finds the AI coding tool the routing gives the call's agent kind, and its
   adapter ([`AgentRouting`](routing/routing.py)). The kind's catalogue entry says which tools the agent has. A
   read-only kind gets a throwaway worktree, or the project folder unisolated when the project is not a Git checkout
   ([`ScratchChoice`](worktree/scratch/choice/choice.py)). A kind with no tools gets an empty folder. An editing kind
   works in the folder the caller names, or in the project. A throwaway area is prepared at once, so that the agent
   starts in it.
2. **Each attempt takes a credit share.** Every attempt waits for a share of the provider's budget, asked as one
   request per minute and no tokens, from [`CreditCheck`](limit/credit/check.py) under `orchestrator.credit`. The share
   is given back when the attempt ends, whatever its outcome. The time spent waiting is kept as `waited_s`.
3. **The request, the run and the throttle slot.** The request is built by
   [`AgentRunRequestBuilder`](run/agent/request.py) with the agent kind set on it, so that the run and its journal line
   name the kind. [`AgentRunFactory`](run/agent/factory/factory.py) makes the run, and the run takes its slot of the
   machine throttle, as every agent run does ([The machine throttle](#the-machine-throttle)). The run's outcome is then
   read as follows, in this order:
   - a rate-limit answer reports a hold to the credit check, and ends the call with `SEAgentNotDone`;
   - a run that met a write by a read-only agent in its throwaway area ends with `SEAgentWriteRefused`, which the
     throwaway area verifies;
   - a run that ends with no result, or with a status other than done, or as done with no structured result, ends with
     `SEAgentNotDone`;
   - a structured result is validated as the answer model. A refused field ends the call with `SEAgentAnswerInvalid`,
     which names the field and never quotes the answer.

When no throttle is given, the call builds a `MachineThrottle` from the repository's settings. When the call names a
ticket, the throttle's recorder is the journal of that ticket's run, so the waits of the call are written there as
`throttle-wait` events. Its slot is taken as every agent run takes one.

The retries of the call are those of the policy `agent.default` (`POLICY` of the class), read from `call-retry` of
`app.yaml`: a failure the policy retries starts another attempt, and `attempts` counts every attempt started.

```mermaid
flowchart TD
    F[OneShotAgentFactory] --> I[initialize: routed adapter, kind's tools]
    I -->|read-only| T[Throwaway worktree]
    I -->|no tools| E[Empty folder]
    I -->|editing| P[Folder or project]
    T --> A[Attempt]
    E --> A
    P --> A
    A --> C[Credit share, given back after the attempt]
    C --> R[Agent run, with a throttle slot]
    R -->|rate limit| N[SEAgentNotDone]
    R -->|write by a read-only agent| W[SEAgentWriteRefused]
    R -->|no done result| N
    R -->|done result| V{Answer model}
    V -->|refused| X[SEAgentAnswerInvalid]
    V -->|valid| ANS[Typed answer]
    ANS --> CL[close: remove the area, write the line]
    N --> CL
    W --> CL
    X --> CL
```

**The answer and the failures.** `answer` holds the validated model after a done run, and is `None` otherwise. Two
errors matter to the caller: `SEAgentAnswerInvalid` (the result is not the answer model) and `SEAgentNotDone` (the run
gave no usable result). The brief, the prompt, the answer and the credentials are never written to a log line or to the
journal.

**Throwaway areas.** A read-only agent works in a throwaway worktree, so that it cannot change the project
([REQ-T06-23](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
After the run, the area is verified: a changed path raises `SEAgentWriteRefused`, and its changed paths are named. A
kind with no tools gets an empty folder, which is removed at `close()`.

**Tokens and cost.** [`CallUsageMeter`](run/agent/call/usage/usage.py) sums the tokens of each attempt per model. A cost
is the one the tool reports, else one computed from the provider catalogue's prices, else not known. A cost is never
estimated: a catalogue price applies only when a model's input and output prices are known and equal. The tokens and
the cost are written as `not-known` in the journal when they are not known.

**The journal.** `close()` writes one line of the call, once, through [`CallJournal`](run/journal/call/call.py). Its
path is `.git/hscaffold/calls.jsonl` in a project with a Git folder. A project whose `.git` is a file, such as a linked
worktree, or a folder with no Git at all uses `~/.hscaffold/calls/<digest>.jsonl`, where the digest is the SHA-256 of
the project's resolved path. Each line is a `CallRecord` with the keys `call`, `kind`, `task`, `ticket`, `command`,
`tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited-s`, `status`, `error`, `tokens` and
`cost`. The status is `done`, `refused` or `failed`. A write takes the lock `calls.jsonl.lock` with `FileLock` for up
to `LOCK_TIMEOUT_S` seconds, and a journal that cannot be written is reported at `WARNING` without changing the outcome.
A reader takes no lock.

**Proposed.** The one-off call is built, but these items of its specification are **Proposed**, awaiting the owner's
confirmation of their "(Proposed)" keys and behaviour:

- [REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md):
  one-off agent calls go through one engine path with a typed answer (**Proposed**);
- [REQ-T06-22](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md):
  one-off agent calls take a throttle slot, write the journal and record their cost (**Proposed**);
- [REQ-T06-23](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md):
  a read-only agent runs in a throwaway worktree (**Proposed**);
- [REQ-T06-28](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md):
  running agents and starts per minute are capped across every session of the machine (**Proposed**, its keys
  `orchestrator.throttle.*` are Proposed);
- [I-T06-01](../../../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the agent
  run contract (**Proposed**);
- [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): one path for every
  one-off agent call (**Proposed**).

### The errors

Each folder has its own family, re-exported by its `exception/__init__.py`. A family derives from `SEError`, so its
exit code is `1`, except the graph's, which is `2`.

| Family | Raised when |
| --- | --- |
| `SECreditError` | Base of the credit errors. `SECreditDelayError`: a delay is a bool, negative, not finite or not a number. `SECreditFolderError`: the folder or a ledger file cannot be created, read or written, or is invalid. `SECreditShareAboveBudgetError`: a share exceeds the whole budget. `SECreditTimeoutError`: `take` waited longer than its timeout |
| `SEAgentRunError` | Base, with the task and the tool. `SEAgentUnavailable`: the tool's executable is not found, it has no headless mode, it cannot map the tier, or its process cannot be started (an `OSError`). `SEAgentTimeout`: the process ran past its timeout, and is stopped. `SEAgentOutputUnreadable`: the adapter cannot read the tool's answer, with the exit code and the sizes of the outputs logged |
| `SEFixedCommandError` | Base. `SEFixedCommandUnstartable`: no argument, the folder is missing, the executable cannot be found, or the process cannot be started |
| `SEGraphError` | Base, exit code `2`, with `task_ids` and `field`. Its eight subclasses are the checks above: `SEGraphEmpty`, `SEGraphTaskDuplicated`, `SEGraphAgentUnknown`, `SEGraphDependencyUnknown`, `SEGraphCycle`, `SEGraphFileShared`, `SEGraphTestsMissing`, and `SEGraphInterfaceMissing`, raised by the plan's arrangement |
| `SEJournalError` | Base. `SEJournalUnreadable`: `state.json` cannot be read, is not UTF-8 or JSON, fails the model, or holds another ticket. `SEJournalUnwritable`: a write or the removal of a leftover temporary file fails. `SEJournalMissing`: a task is recorded before `begin`. `SEJournalUnknownTask`: an id is not in the journal, or a wave names one that is not. `SEJournalTaskIntegrated`: a start or an end of an integrated task. `SEJournalTransitionRefused`: the order start, end, integrate is broken, or the model refuses the new state. `SEJournalPlanInvalid`: a plan task has no non-empty string id, repeats one, or the journal cannot be built from it. `SEJournalPlanChanged`: the plan's digests differ from the journal's, carrying the changed `task_ids` |
| `SEProgressError` | Base. `SEProgressSourceError` is declared for a journal that cannot be read for the report, and is raised by no code yet: `ProgressSource` has no implementation (T5.07) |
| `SEWorktreeError` | Base. `SEWorktreeActionRefusedError`: `GitGuard.check` finds a command that commits, merges, rebases, stashes, resets or pushes. A worktree that cannot be created raises `SEGitError` of `core`, not this family |
| `SEHandoffError` | Base. `SEHandoffCommittedError`: the worktree's `HEAD` moved from its start commit. `SEHandoffMissingError`: no record exists for the task. `SEHandoffUnreadableError`: the record cannot be read, is not UTF-8, or is not a valid hand-off |
| `SEWorkflowPackError` | Base of the workflow packs, in `pack/exception/workflow_pack_errors.py`. `SEWorkflowPackMissing`: there is no pack of the name asked for. `SEWorkflowPackUnreadable`: a pack's file or the `app.yaml` section cannot be read, or is not YAML. `SEWorkflowPackStepKindUnknown`: a step names a kind the registry lacks. `SEWorkflowPackInvalid`: the data fails the schema, or names another pack. `SEWorkflowPackEngineExcluded`: the pack's engine range excludes the running engine. `SEWorkflowPackStepUnperformed`: a kind of the pack has no performer when the run starts |
| `SEWorkflowPackCheckError` | Base of the checks of a workflow pack, in `pack/check/exception/workflow_pack_check_errors.py`. `SEWorkflowPackCheckNotNeutral`: the pack names a provider, an AI coding tool or a model, at the first word found, with its line. `SEWorkflowPackCheckHeadlessMissing`: the pack needs a headless mode that the tool lacks |
| `SEScratchError` | Base of the throwaway areas, in `worktree/scratch/exception/scratch_errors.py`. `SEAgentWriteRefused`: a read-only agent changed its area, with the changed paths. `SEScratchFolderOutsideError`: the folder named for the agent resolves outside the project. `SEScratchUnavailableError`: the area cannot be made, its lock cannot be taken, Git cannot compare it, or it is verified before it is prepared |

### The notification sink

When a moment needs the person, the orchestrator tells them once through the sinks of `orchestrator.notify`
([REQ-T06-25](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).
`Notifier` runs the flow: it reads the ledger of the checkout, tries again the notifications that failed once, sends the
new one to each sink that accepts its event, and writes the ledger back.

- **`CommandSink`** starts a program on a fixed argument list, through `CommandSinkRun`, built by
  `CommandSinkRunFactory`. No shell is used, the output is discarded, and the program is killed at its timeout.
- **`WebhookSink`** posts the notification as JSON to the address that its keyring entry holds, read by
  `CredentialStore.read_entry`. Only `http` and `https` addresses are accepted. The post goes through one
  `HttpExchange`, and a redirect is not followed: a status of 300 or more is a failed sink.

The ledger, `NotifyLedgerFile`, is `.git/hscaffold/notify/sent.json`. It records the ids sent, the ids dropped and the
notifications waiting for a retry. A ledger that cannot be read sends nothing, since a moment could then be told twice.

```mermaid
flowchart LR
    Moment["Moment of a ticket"] --> Send["Notifier.send"]
    Send --> Ledger["Ledger: notify/sent.json"]
    Ledger --> Known{"Id already dealt with?"}
    Known -- "yes" --> Nothing["Nothing sent"]
    Known -- "no" --> Sinks["Sinks that accept the event"]
    Sinks --> Command["CommandSink"]
    Sinks --> Webhook["WebhookSink"]
    Command --> Failed{"Failed?"}
    Webhook --> Failed
    Failed -- "first time" --> Retry["Kept for one retry"]
    Failed -- "second time" --> Drop["Dropped"]
```

The rules of the sink are these:

- **One send per moment.** A notification whose id the ledger knows is not sent again.
- **One retry, then a drop.** A failed notification is kept for the next call. A second failure drops it.
- **Nothing is started without `orchestrator.notify`.** With no settings, `Notifier.send` returns before it reads the ledger.

`TicketReachBuilder` builds the way to reach a ticket for the notification and the progress report. When the AI tool
keeps a conversation per ticket, there is no reach. Otherwise the reach names the command skill to call with the ticket
ID, and the pull request hint of the desktop profile when there is a pull request.

### Writing the throttle waits to the run's journal

The machine throttle writes each agent's wait to the journal of its run, so that the queues of a run can be measured
([REQ-T06-33](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)).
The cap itself is unchanged: the same slots and starts per minute across every session of the machine
([REQ-T06-28](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)),
and the steps, the verdicts and the exit codes are unchanged (D47,
[D67](../../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

```mermaid
flowchart TD
    call["AgentCall, with a ticket"] --> recorder["default MachineThrottle, recorder = JournalRecorder"]
    recorder --> take["MachineThrottle.take, waits for a slot"]
    take --> measured["_measured, the slot with its wait"]
    measured --> event["JournalRecorder.record_event, throttle-wait with task and waited_s"]
    event --> journal["state.json of the run"]
```

- **The recorder.** [`MachineThrottle`](limit/throttle/throttle.py) takes an optional recorder, the journal of the run
  each wait is written to. When the throttle has none, nothing is recorded. When a run has a recorder, the waits of its
  agents are kept there.
- **The wait event.** When an agent that waited gets its slot, `_measured` stamps the slot with the wait and its reason,
  and records a `throttle-wait` event with the reason, the task and the seconds waited. A journal that fails is reported
  at `WARNING` and changes nothing of the slot, so the agent starts as it would have.
- **The journal event.** [`JournalRecorder.record_event`](run/journal/journal.py) takes the `task` and the `waited_s`
  of the event and stamps the event at the current time and saves the journal. Its errors (a missing, unreadable or unwritable
  journal) are raised to the caller, which reports them at `WARNING`.
- **The default of an agent call.** [`AgentCall`](run/agent/call/call.py) builds its own throttle when none is given. For
  a call that names a ticket, that throttle's recorder is the journal of the ticket's run, in the common Git folder of
  the project. So the waits of the call are written there, and a call with no ticket writes nothing.

## 🕸️ Code graph

![graphify graph of orchestrator](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Among the nodes it shows are `JournalRecorder`,
`CreditLedger`, `WorktreeFolder` and `CreditCheck`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/orchestrator
```

## 📁 Structure

```text
orchestrator/
├── README.md                          # this page
├── __init__.py                        # the package marker, empty
├── fix/
│   ├── check/check.py                 # ClaimCheck: the one check that runs one test target of a claim (BR-F5-15)
│   ├── claim/claim.py                 # ClaimReader: reads the blocked-by entries of a hand-off into claims
│   ├── drift/drift.py                 # DevelopmentDrift: whether the development branch changed a file
│   ├── judge/judge.py                 # ClaimJudge: decides what happens to the file of each claim
│   ├── proof/proof.py                 # ClaimProver: runs a claim's target on the tree, then with the change
│   ├── router/router.py               # FixRouter: routes each blocker to the owner of its file (REQ-T06-10)
│   └── target/target.py               # ClaimTarget: maps a claim to its one test target
├── limit/
│   ├── gate.py                        # LimitGate: over_machine_limit, startable, may_start
│   ├── credit/                        # the one credit check per provider (REQ-T06-09)
│   │   ├── check.py                   # CreditCheck: try_take, take, give_back, report_rate_limit, shares, waiting
│   │   ├── exception/
│   │   │   └── credit_errors.py       # SECreditError and its four subclasses
│   │   └── ledger/
│   │       └── ledger.py              # CreditLedger: the provider's folder, its shares and its hold
│   ├── machine/
│   │   └── meter.py                   # MachineMeter: the CPU and the memory, through psutil
│   └── throttle/                      # the machine throttle: the slots and starts of every session (REQ-T06-28)
│       ├── throttle.py                # MachineThrottle: take, try_take, give_back, give_back_run and state
│       ├── ledger/ledger.py           # ThrottleLedger: the shared folder, its lock, slots, settings and starts
│       ├── setting/setting.py         # ThrottleSettingsReader: orchestrator.throttle of the nearest harness.yaml
│       └── exception/throttle_errors.py         # SEThrottleError and SEThrottleFolderError
├── pack/
│   ├── check/
│   │   ├── check.py                   # WorkflowPackCheck: refuses a pack that names a provider, a tool or a model
│   │   ├── capability/capability.py   # PackCapabilityCheck: the lacks of the tool the steps of a pack meet
│   │   └── exception/workflow_pack_check_errors.py  # SEWorkflowPackCheckError and its two subclasses
│   ├── choice/choice.py               # WorkflowPackChoice: the pack of a project, default when it names none
│   ├── exception/workflow_pack_errors.py        # SEWorkflowPackError and its six subclasses
│   ├── file/file.py                   # WorkflowPackFile: reads and checks a pack from app.yaml or a folder
│   ├── kind/
│   │   ├── performer.py               # StepPerformer: the abstract performer of the steps of one kind
│   │   └── registry.py                # StepKindRegistry: the step kinds the code knows, step_kinds() and require()
│   └── run/
│       ├── run.py                     # WorkflowPackRun: each step of a pack to its performer, an AsyncRunnable
│       └── factory/factory.py         # WorkflowPackRunFactory
├── routing/
│   ├── routing.py                     # AgentRouting: the tool of each agent kind, check_available and provider_for
│   ├── exception/routing_errors.py    # SERoutingError and its two subclasses
│   └── performer/performer.py         # RoutedStepPerformer: each agent step gets its routed tool, then the inner performer
├── run/
│   ├── agent/
│   │   ├── agent.py                   # AgentRun: one agent through an AI coding tool, an AsyncRunnable
│   │   ├── request.py                 # AgentRunRequestBuilder: tier, tools, time limit and request of a task, from the agent kinds of app.yaml
│   │   ├── ending/ending.py           # AgentEnding: the cause of an ending without its result
│   │   ├── retry/retry.py             # AgentRetry: one more run when an ending has no result (REQ-T06-11)
│   │   ├── factory/factory.py         # AgentRunFactory
│   │   ├── call/
│   │   │   ├── call.py                # OneShotAgent: one agent asked once with a typed answer, an AsyncRunnable
│   │   │   ├── factory/factory.py     # OneShotAgentFactory
│   │   │   └── usage/usage.py         # CallUsageMeter: the tokens per model and the cost, or not known
│   │   └── exception/agent_run_errors.py        # SEAgentRunError and its three subclasses
│   ├── command/
│   │   ├── command.py                 # FixedCommand: one fixed command, an AsyncRunnable
│   │   ├── factory/factory.py         # FixedCommandFactory
│   │   └── exception/fixed_command_errors.py    # SEFixedCommandError, SEFixedCommandUnstartable
│   ├── graph/
│   │   ├── graph.py                   # TaskGraph: the seven checks, the waves and uncovered
│   │   └── exception/graph_errors.py  # SEGraphError and its seven subclasses
│   ├── journal/
│   │   ├── call/
│   │   │   ├── call.py                # CallJournal: one line per one-off call in calls.jsonl, under its lock
│   │   │   └── exception/call_journal_errors.py # SECallJournalError
│   │   ├── journal.py                 # JournalRecorder: state.json, read, recorded and saved
│   │   ├── resume/resume.py           # JournalResumePlanner: digests, changed tasks, the waves left
│   │   └── exception/journal_errors.py          # SEJournalError and its eight subclasses
│   ├── progress/
│       ├── progress.py                # ProgressReporter: build, print and tick
│       ├── source/source.py           # ProgressSource: the abstract reader of the journal
│       └── exception/progress_errors.py         # SEProgressError, SEProgressSourceError
│   └── scratch/
│       ├── scratch.py                 # ScratchFolder: the temporary folder of a run, beside its worktree (REQ-T06-31)
│       └── exception/scratch_errors.py          # SEScratchError and SEScratchFolderError
└── worktree/
    ├── worktree.py                    # WorktreeFolder: create, remove and remove_all the worktrees of a ticket
    ├── exception/worktree_errors.py   # SEWorktreeError, SEWorktreeActionRefusedError
    ├── guard/guard.py                 # GitGuard: refuses the Git actions reserved to a person
    ├── keep/keep.py                   # WorktreeKeep: marks the worktrees kept after a run
    ├── ownership/ownership.py         # FileOwnership: the one reading of the files globs of a plan
    ├── work/work.py                   # WorktreeWork: what a worker changed, for the brief of its retry
    ├── scratch/
    │   ├── scratch.py                 # ScratchSpace: the abstract area, prepare, verify and dispose
    │   ├── choice/choice.py           # ScratchChoice: the area of a one-off call, by its kind's tools
    │   ├── empty/empty.py             # EmptyFolder: the empty folder of a kind with no tools
    │   ├── tree/tree.py               # ThrowawayWorktree: a detached worktree in a Git checkout
    │   ├── unisolated/unisolated.py   # UnisolatedFolder: the project folder itself, checked by digests
    │   ├── home/home.py               # ScratchHome: the folder of the areas, their locks and the sweep
    │   ├── digest/digest.py           # FolderDigest: the digest of every file of a folder
    │   └── exception/scratch_errors.py          # SEScratchError and its three subclasses
    └── handoff/
        ├── handoff.py                 # HandoffFile: save, load, remove and integrate the hand-offs, forwarding changes
        └── exception/handoff_errors.py          # SEHandoffError and its three subclasses
```

The `exception/` folders hold their `__init__.py`, which re-exports the grouped file through a sorted `__all__`.

### The credit files

| File | Holds |
| --- | --- |
| `limit/credit/check.py` | `CreditCheck`, the one check per provider: the policy, the folder, the clock, the ledgers and the waits |
| `limit/credit/ledger/ledger.py` | `CreditLedger`: `folder`, `lock`, `unlock`, `live_shares`, `add_share`, `remove_share`, `read_hold` and `write_hold`. The caller holds `lock()` around a read and the writes that follow it |
| [`core/file/lock/lock.py`](../../core/file/lock/lock.py) | `FileLock`, the lock of one file, released by the system when its holder dies |
| `limit/credit/exception/credit_errors.py` | The credit errors of [the errors](#the-errors) |

The models the check uses (`CreditPolicy`, `CreditBudget`, `CreditShare`, `CreditGrant`, `CreditHold`, `CreditWait`)
live in [`model/engine/orchestrator/limit/credit/`](../../model/engine/orchestrator/limit/credit/README.md), as the
models of every layer do (D37). The models of the graph, the journal, the progress report, the worktrees and the
hand-offs are in [`model/engine/orchestrator/`](../../model/engine/orchestrator/README.md).

## 🚀 Usage

The check is built once for a policy and used by every agent of the process:

```python
from pathlib import Path

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare

policy = CreditPolicy.model_validate({"budgets": {"claude": {"requests-per-minute": 10, "tokens-per-minute": 1000}}})
share = CreditShare.model_validate({"requests-per-minute": 6, "tokens-per-minute": 400})
check = CreditCheck(policy, folder=Path.home() / ".hscaffold" / "credits")
grant = await check.take("claude", "T5.14-K12", share, timeout_s=3600)
try:
    ...  # the agent runs
finally:
    check.give_back(grant)
```

When an agent meets a rate-limit answer, the caller reports it with `check.report_rate_limit("claude", delay_s)`, with
`delay_s` the delay the provider gives, or `None` for the back-off. The `waiting` property gives a list of the
`CreditWait` of the tasks that wait now, in the order they first waited, and `folder` reads the state of the check
without changing it.

Each agent kind is routed to its tool, and the availability of the tools is checked before a run starts. A routed pack
is performed through a `RoutedStepPerformer` wrapping the performer of each step:

```python
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.routing.performer.performer import RoutedStepPerformer
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind

routing = AgentRouting(config)
routes = routing.routes()  # for example [AgentRoute(kind=AgentKind.PLANNER, tool="claude"), AgentRoute(kind=AgentKind.IMPLEMENTER, tool="other-tool"), ...]
await routing.check_available([AgentKind.PLANNER, AgentKind.IMPLEMENTER])  # raises SERoutingToolUnavailableError
performer = RoutedStepPerformer(routing, inner=step_performer)
await performer.perform(step)  # performer.tools records the tool of the step
```

The journal records the tool each task starts on, with `JournalRecorder.task_started(task_id, tool)`:

```python
recorder.task_started("T5.20-K12", "claude")
```

One agent runs through one `AgentRun`, built by its factory and executed once:

```python
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory

run = AgentRunFactory(adapter, request).create()
await run.execute()
result = run.result  # the status, the output and the lacks of the run
```

A run built without a throttle gets a new `MachineThrottle` for its own repository, so every `AgentRunFactory` caller
builds one per run. A run given no throttle at all takes none. An agent waits in `take()` until a slot is free, then
gives it back when it ends:

```python
from pathlib import Path

from hscaffold.engine.orchestrator.limit.throttle.setting.setting import ThrottleSettingsReader
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle

repository = Path.cwd()
throttle = MachineThrottle(ThrottleSettingsReader().read(repository), repository=str(repository.resolve()))
slot = await throttle.take("T9.53-K22")  # the slot, or a forced one past wait_limit_s
try:
    ...  # the agent runs
finally:
    throttle.give_back(slot)
```

## ✅ Testing

```bash
uv run pytest tests/engine/orchestrator/limit/throttle -n 2
uv run pytest tests/engine/orchestrator/run/scratch -n 2
uv run pytest tests/engine/orchestrator/limit -n 2
uv run pytest tests/engine/orchestrator/run/graph tests/engine/orchestrator/run/journal -n 2
uv run pytest tests/engine/orchestrator/worktree -n 2
uv run pytest tests/engine/orchestrator/routing -n 2
```

The tests of this folder live in `tests/engine/orchestrator/`, and mirror its layout (`limit/`, `run/` with `agent`,
`command`, `graph`, `journal` and `progress`, and `worktree/`). `test_tool_neutrality.py` checks that the orchestrator
names no AI coding tool. The tests use real folders and real lock
files rather than mocks.

## 📖 Related documentation

- [t06-orchestrator](../../../../docs/specs/03-technical/t06-orchestrator/README.md): the capability this folder builds.
- [REQ-T06-09, one credit check shared by every session](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md).
- [REQ-T06-21, one agent kind per role, with its tier, tools and routing](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md).
- [BR-F5-10, each agent kind runs on its tier](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- [REQ-T06-16, agent kinds routed to several AI coding tools](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md). Its `orchestrator.routing` key is Proposed.
- [D47, V2 keeps today's behaviour and asks when in doubt](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): with no routing, every kind runs on the first tool, as today.
- [D41, one credit check shared by every session](../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).
- [BR-F5-09, the machine is never saturated](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).
- [UC-F5-04, run a ticket in waves](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
- [S-F5-01, progress report](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).
- [REQ-T06-06, progress report every two minutes](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md).
- [REQ-T06-14, the engine runs versioned workflow packs](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md).
- [I-T06-01, agent run contract](../../../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), which names `step_kinds()`.
- [D43, workflows as provider-neutral data](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).
- [REQ-T05-09, packs and agent instructions are provider-neutral](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md).
- [BR-F5-13, a workflow pack names no provider, tool or model](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).
- [REQ-T05-07, what a tool lacks is degraded and reported, never silently dropped](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- [UC-F5-12, choose the workflow pack of a ticket](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).
- [BR-F5-12, no workflow pack removes the person's controls](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).
- [FL-F5-02, run a ticket](../../../../docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md).
- [The pack models](../../model/engine/orchestrator/pack/README.md).
- [REQ-T06-08, limits on agents, CPU and memory](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).
- [REQ-T06-28, running agents and starts per minute are capped across every session of the machine](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md).
- [REQ-T06-31, heavy checks never wait on themselves and keep their temporary files with their run](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md).
- [D63, the bootstrap harness's improvements become the engine's](../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), which the throttle and the scratch folder come from.
- [The throttle models](../../model/engine/orchestrator/limit/throttle/README.md).
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md) (D438).
- [The credit models](../../model/engine/orchestrator/limit/credit/README.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
