<p align="center">
  <h1 align="center">🕸️ <code>orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The orchestrator</b> turns a ticket's plan into a <b>task graph</b> split into <b>waves</b>, gives each worker its
  own <b>Git worktree</b>, keeps the worker's changes as an <b>uncommitted hand-off</b>, and integrates those hand-offs
  into the main checkout in task order. It runs the <b>fixed commands</b> the engine itself must run, with no agent and
  no shell, its exit code deciding the outcome. It is the part of Harness-Scaffold that decides what runs, in which
  order, and what counts as done.
</p>

> [!NOTE]
> **Status:** the task graph of a ticket (`graphs/`), the run journal and its resume (`journals/`), the fixed commands
> (`fixed_commands/`), the agent runs (`agent_runs/`), their error families (`exceptions/`), the worktrees of a run
> (`worktrees/`), the Git guard that refuses the actions reserved to a person, the hand-offs (`handoffs/`) and the
> integration of a wave, the machine meter (`machines/`), the limits on the agents (`limits/`) and the progress report
> (`progress/`) exist. The retry of a failed agent run comes in T5.24.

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

The orchestrator is the layer of `src/hscaffold/` that runs a ticket. It sits above the models and the runnables, and
the `commands/` layer calls it. It imports `hscaffold.models` (the plan's tasks and agent roles, the fixed command
results, the worktrees, the hand-offs and the Git refusals), `hscaffold.exceptions` and `hscaffold.runnables`, and
nothing above it imports it except the commands. The layout is set in
[the repository layout](../../../docs/specs/03-technical/repository-layout.md) (D438).

| Delivers | Specification |
| --- | --- |
| A plan's tasks, with their agent, their dependencies and their files | [E-F5-02](../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) |
| A task graph checked and split into waves | [REQ-T06-01](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) |
| Fixed commands run by the engine, their exit code deciding | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| One worktree per worker, and hand-offs saved as uncommitted patches | [REQ-T06-04](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) |
| Agents never take the actions reserved to a person | [REQ-T08-04](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| Planning a ticket as a task graph | [UC-F5-02](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) |
| Running a ticket in waves | [UC-F5-04](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| Agents started through the adapter of an AI coding tool | [REQ-T06-02](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), [I-T06-01](../../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) |
| The adapter contract that every AI coding tool implements | [I-T05-01](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| A run journal written as the run goes, and a stopped run resumed | [E-F5-03](../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-05](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) |
| Resuming a stopped run from its journal | [UC-F5-11](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md) |
| A progress report of each run every two minutes, from its journal and the machine | [REQ-T06-06](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [S-F5-01](../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) |
| A limit on the agents, the CPU and the memory, with no running agent stopped | [REQ-T06-08](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) |

The folder name of the worktrees and the place of the pending hand-offs are **Proposed** in the specifications, waiting
for the owner's confirmation: the worktrees sit in `<parent>/.<repository>-hscaffold/`, and the hand-offs in
`.git/hscaffold/<ID>/pending/`. The orchestrator of the T6 capability is specified in
[t06-orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md).

## 💼 Business logic

Each rule protects the ticket from a plan that would give wrong or unsafe work, or from an agent that would change the
history of the repository. A refused graph names its tasks and its plan field, and exits with the usage code, so the
person sees what to fix before any agent starts.

| Rule | Why it matters | Source |
| --- | --- | --- |
| Tests come first: each code task depends directly on a tests task | The code is written against tests that already fail, so the work is checked, not guessed | [BR-F5-02](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) |
| A file belongs to one task per wave | Two agents never write one file at the same time, so no change is lost | [BR-F5-03](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| Workers hand off uncommitted patches from their own worktrees | The person reviews the code before anything is committed, and a hand-off holds only the worker's own changes | [BR-F5-04](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) |
| An agent never commits, merges, rebases, stashes, resets or pushes | Only a person takes those actions, so the history of the repository stays under the person's control | [REQ-T08-04](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| A fixed command decides by its exit code only | A check passes or fails on evidence the engine keeps, never on an agent's word | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| The waves depend on the dependencies only | The same plan always runs in the same waves, on every machine and every run | [REQ-T06-01](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) |
| The machine is never saturated: no new agent starts over the agent, CPU or memory limit | [BR-F5-09](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| A running agent is never stopped by a limit, only no new one starts | [BR-F5-09](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-08](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) |
| The progress report is built from the journal and the machine only, at no model cost | [REQ-T06-06](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) |
| A wave stops at the first patch that does not apply | No later hand-off is applied on top of a conflict, and the conflict names the task that owns each file | [UC-F5-04](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| Nothing is built before a person approves the plan, and a changed plan is never resumed | A resumed run follows the plan the person approved, so a plan edited after approval waits for a new approval | [BR-F5-01](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) |
| A stopped run resumes where it stopped | A kill costs at most the task being integrated, and the integrated work is never done twice | [UC-F5-11](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md) |
| Each agent kind runs on its tier, planner and reviewer only read | A cheap agent never spends a strong model's budget, and a reviewer or planner never changes the code it judges | [BR-F5-10](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| What a tool lacks is degraded and reported, never silently dropped | A run that lacks a capability says so in its result, so the person knows what the agent could not do | [REQ-T05-07](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| An agent that cannot start, hangs or gives no readable answer stops its run with a named cause | The person sees which tool failed, why, and how to fix it, and no half-finished answer is taken for a result | [REQ-T06-02](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) |

## ⚙️ How it works

```mermaid
flowchart LR
    plan[PlanTask list] --> graph[TaskGraph]
    roles[AgentRole by agent kind] --> graph
    graph --> checks{Seven checks}
    checks -->|refused| graph_errors[SEGraphError]
    checks -->|valid| waves[Waves]
    waves --> folder[WorktreeFolder]
    folder -->|create| worktree[Worktree]
    worktree -->|worker ends| handoff[HandoffFile]
    guard[GitGuard] -.->|refuses a commit, merge...| worktree
    handoff --> integration[WaveIntegration]
    integration -->|in task order| checkout[Main checkout]
    integration -->|does not apply| conflict[Conflict, no commit]
    command[FixedCommand] --> result[FixedCommandResult]
    factory[FixedCommandFactory] -->|create| command
    command -->|unstartable| fixed_errors[SEFixedCommandError]
    request[AgentRunRequestBuilder] -->|tier and tools| runner[AgentRunner]
    runner -->|check, then headless command| process[Agent process group]
    process -->|timeout| agent_errors[SEAgentTimeout]
    process -->|answer| agent_result[AgentResult]
```

**Run journal.** The journal is the record of a run on disk, so that a stopped run resumes (E-F5-03, REQ-T06-05). It
lives in `.git/hscaffold/<ID>/state.json`, in the common Git directory, outside every worktree. Three parts write and
read it:

1. [`JournalStateFile`](journals/state_file.py) reads and writes the file. A save writes the JSON to a temporary
   file beside it, flushes it to disk with `fsync`, then renames it over `state.json` with `os.replace`. A kill
   therefore never leaves a half-written journal: the reader sees the old file or the new one. A save that fails raises
   `SEJournalUnwritable`, and the temporary files a killed write left are removed at the next save.
2. [`JournalPlanDigest`](journals/plan_digest.py) computes `sha256:` digests. The plan's digest covers its
   json block, and each task has its own digest. The canonical json sorts the keys and drops the whitespace, so only
   the content and the task order count. A plan whose tasks lack a distinct non-empty string id is refused with
   `SEJournalPlanInvalid`.
3. [`JournalRecorder`](journals/recorder.py) writes the run as it goes. Each transition reads the journal,
   changes one task, saves the journal and returns:
   - `begin()` creates the journal of a run, or checks the plan against the one that exists;
   - `task_started()` and `task_ended()` set a task's state, its UTC timestamps and its hand-off path, so that a
     task that ends `handed-off` records where its patch is;
   - `task_integrated()` marks a handed-off task as integrated;
   - `adopt_plan()` replaces the plan after the person approves it again, keeping the tasks whose digest is unchanged.

   A transition on an integrated task is refused with `SEJournalTaskIntegrated`, so a finished task is never done
   twice, and a transition on an unknown task raises `SEJournalUnknownTask`. Every refusal is logged at `ERROR` first.

**Resume.** [`JournalResumePlanner`](journals/resume_planner.py) decides where a stopped run carries on. It is
pure logic on the journal and the plan's tasks, and writes no file:

1. **Check the plan.** `check_plan()` compares each task's digest with the journal's. A changed or added task raises
   `SEJournalPlanChanged`, which names the changed tasks and asks for a new approval (BR-F5-01). Nothing is resumed.
2. **Skip the integrated tasks.** `remaining_waves()` removes the integrated tasks from the waves of the task graph.
3. **Find the first wave with work left.** `first_wave_with_work()` returns the index of the first wave that holds a
   task not yet integrated. The waves before it are finished.
4. **Keep the hand-offs.** `pending_handoffs()` lists each handed-off task with its saved patch. The planner only
   lists them: integrating them before the wave runs again is left to the run command (T5.07). A task that was handed
   off but not integrated restarts when its wave runs again, and its hand-off path is dropped by
   `JournalRecorder.task_started()`.

```mermaid
flowchart TD
    read[Read state.json] --> journal{Journal exists?}
    journal -->|no| begin[Begin a new run]
    journal -->|yes| check[Check the plan digests]
    check -->|a task changed| refuse[SEJournalPlanChanged: approve the plan again]
    check -->|unchanged| skip[Skip the integrated tasks]
    skip --> wave[First wave with work left]
    wave --> pending[Keep the hand-offs saved but not integrated]
    pending --> resume[Carry on from that wave]
```

The task graph and its waves are the work of T5.01, and the worktrees and hand-offs of the workers the work of T5.03.
`journals/` does not import `graphs/` or `handoffs/`: it takes plain task objects and lists of wave ids, and the journal
records what those tickets did.

**Task graph.** [`TaskGraph`](graphs/graph.py) takes the plan's tasks in plan order and the agent kinds with their
roles. Its `validate()` runs the checks in this order, and raises the first one that fails:

1. **Empty.** A plan with no task is refused.
2. **Duplicated id.** Two tasks with one id are refused, naming the field `id`.
3. **Unknown agent.** A task that names an agent kind the project does not define is refused, naming the field `agent`.
4. **Unknown dependency.** A task that depends on an id no task has is refused, naming the field `depends-on`.
5. **Cycle.** Tasks that lie on a dependency cycle are refused, naming the field `depends-on`.
6. **Shared file.** Two tasks of one wave that list the same file are refused, naming the field `files`.
7. **Tests first.** A code task with no tests task among its direct dependencies is refused, naming the field
   `depends-on`.

Each refusal is an [`SEGraphError`](exceptions/graph_errors.py) subclass. It keeps the ids of the tasks it is about
and the plan field it names, and its `EXIT_CODE` is the usage code.

**Waves.** `waves()` validates the graph, then gives each task a wave: 1 for a task with no dependency, and
1 + the highest wave of its dependencies otherwise. The tasks of one wave keep their plan order. The computation only
reads the dependencies, so the same plan gives the same waves on every run.

**Git process.** [`GitProcess`](worktrees/processes/process.py) runs every Git call as a list of arguments,
never through a shell, with the prompts switched off and a time limit. Every call runs `git -c core.quotepath=false` in
the folder it is given. It only runs the sub-commands its callers choose: nothing in it commits.

**Worktrees.** [`WorktreeFolder`](worktrees/worktree.py) gives each task of a ticket its own worktree, in a folder
beside the main checkout named `.<repository>-hscaffold`, and never in the temporary folder of the system. A worktree
is named `<ticket>-<task>` and starts detached at `HEAD`. Its creation:

1. removes a leftover worktree of the same task, with a warning;
2. adds the worktree, then applies the checkout's tracked changes to it, through a patch that is deleted at once;
3. copies the untracked files that are not ignored;
4. stages everything, and records the starting commit and the base tree, which the [`Worktree`](../models/orchestrator/worktrees/worktree.py)
   model holds.

If any step fails, the partial worktree is removed and `SEWorktreeGitFailedError` is raised. The checkout's HEAD and
index are never moved. `remove_all()` removes every worktree of the ticket, those that Git registers and those a
killed run left behind, then prunes Git's records and deletes the folder when it is empty. A second call removes
nothing. A run calls it after a failure, and at the start of the next run after a kill.

**Git guard.** [`GitGuard`](worktrees/guards/guard.py) is the engine's check on the command lines an agent
attempts. It splits a line at `;`, `&&`, `||`, `|`, `&` and new lines, looks through the wrappers (`env`, `sudo`,
`xargs`...) and the global options of `git`, and refuses the sub-commands `commit`, `merge`, `push`, `rebase`,
`reset` and `stash`. A command line quoted for a shell, as in `sh -c "git push"`, is checked the same way. Each refusal
is kept as a [`GitRefusal`](../models/orchestrator/git_refusals/git_refusal.py) with the task and the action, and raises
`SEWorktreeActionRefusedError`. The command line itself is never kept or logged, as it may hold a secret.

**Hand-offs.** [`HandoffFile`](handoffs/handoff.py) saves a worker's work when it ends:

1. it refuses a worktree whose HEAD moved from its start commit, with `SEHandoffCommittedError`, because an agent
   committed, merged, rebased or reset;
2. it stages the worktree and writes the patch of its changes since the base tree, as bytes;
3. it writes the record, a [`Handoff`](../models/orchestrator/handoffs/handoff.py) in JSON, through a temporary file
   and a rename.

Both files go to `.git/hscaffold/<ticket>/pending/` in the common Git directory, so they sit outside every worktree.
`load()` raises `SEHandoffMissingError` when a record is absent and `SEHandoffUnreadableError` when it is not a valid
hand-off, and `remove()` deletes both files whatever is already absent.

**Integration of a wave.** [`WaveIntegration`](handoffs/integrations/integration.py) applies the hand-offs of
one wave to the main checkout, in task order, with `git apply` and never with `--index`, `--cached` or `--3way`:

1. for each task it reads the patch's files and compares them with the files the task owns;
2. a file that another task owns is **refused**, and the whole hand-off of that task is refused with it, its files
   named. A new file beside an owned file, and owned by no other task, is **appended** to the task instead;
3. it checks the patch with `git apply --check`. When it does not apply, the integration **stops** there: the later
   tasks are left **pending**, the conflict names the task that owns each file, and nothing is committed or staged;
4. otherwise it applies the patch and removes the hand-off.

The result is an `IntegrationResult` that lists the tasks integrated, refused and pending, and the conflict if any.

**Fixed commands.** [`FixedCommand`](fixed_commands/fixed_command.py) is a `Runnable`. Its lifecycle is:

1. **Check.** `initialize()` refuses an empty argument list, a folder that does not exist, or an executable that
   cannot be found, with `SEFixedCommandUnstartable`.
2. **Run.** `run()` starts the process with no shell, its input closed, and its output and error captured into one
   stream. The outcome is kept as a [`FixedCommandResult`](../models/fixed_commands/results/result.py), with the exit
   code and the output as evidence.
3. **Decide.** The status is `done` for exit code 0 and `failed` otherwise. A non-zero exit raises nothing: the
   evidence is kept for the report.
4. **Release.** `close()` kills the process if it still runs, and waits for it.

[`FixedCommandFactory`](fixed_commands/factories/factory.py) builds the commands, as every runnable is
built by a factory of its layer (`RunnableFactory[FixedCommand]`).

**Agent requests.** [`AgentRunRequestBuilder`](agent_runs/request.py) turns a task into the request of one
agent run. It maps each agent kind to its tier (BR-F5-10): the planner, the reviewer and the efficiency analyst run on
the strong tier, the implementers, the test writers and the integrator on the mid tier, and the documentation writers,
the scribe, the verifier and the runner on the light tier. Its tools follow the kind: the planner and the reviewer
only read and search, and every other kind may also edit, write and run a shell command. The tools are a list the
run receives, so the tool that runs the agent decides what it may do, and the engine never names one.

**Agent runs.** [`AgentRunner`](agent_runs/agent_run.py) runs one agent through the adapter of an AI coding tool
(REQ-T06-02, I-T06-01). The adapter is the only place that knows a tool, and the runner calls its contract
(I-T05-01) in this order:

1. **Availability.** `check_available()` tells whether the tool is installed and has a headless mode. A missing tool
   or one without a headless mode raises `SEAgentUnavailable`, naming the tool, with the fix to install it or to use
   another tool.
2. **Lacks.** The adapter's lacks that matter to a run (tiers, tool limits and structured output) are logged at
   `WARNING` and kept in the result, so a capability the tool does not have is reported, never silently dropped
   (REQ-T05-07).
3. **Command.** `headless_command()` returns the arguments, the environment, the working folder and the standard input
   of the run. An adapter that cannot map the tier raises `SEAdapterTierUnknown`, which is reported as
   `SEAgentUnavailable`.
4. **Process group.** The command starts with no shell, in its own process group (a new session on Linux and
   macOS, a new process group on Windows), so that a timeout kills the agent and everything it started: the group on
   Linux and macOS, and on Windows the whole process tree with `taskkill /F /T`, since a process group alone cannot
   kill the grandchildren of an npm `.cmd` shim. A process that cannot be
   started raises `SEAgentUnavailable`.
5. **Timeout.** The standard input is sent and the answer waited for within the request's `timeout_s`. Past it the
   group (or tree) is killed, and `SEAgentTimeout` names the tool and the timeout, with the fix to raise it or to split the task.
6. **Answer.** `read_output()` reads the standard output, the error output and the exit code back into an
   `AgentOutput`. An answer that cannot be read raises `SEAgentOutputUnreadable`, which names the tool and the fix.
7. **Status.** A structured answer's `status` key gives the run's status when it is a known one. An answer without a
   status is done.

The result is an `AgentResult` with the task, the status, the output, the start and end times and the lacks. The
errors share the base `SEAgentRunError`, which keeps the task identifier and the tool's display name, so each names
the tool that failed. No orchestrator code names a tool: the names come from the adapter's display name and its
executable, and the adapters are the only modules that know the tools.

**Machine meter.** [`MachineMeter`](machines/meter.py) reads the CPU in use and the memory in use and total of the machine,
through psutil, on Windows, macOS and Linux. It costs no model call. Each figure is read on its own:

1. **CPU.** The CPU is sampled for a fraction of a second. A figure that is not a number from 0 to 100 is refused.
2. **Memory.** The memory in use is the total less the available memory. The pair is refused unless both are whole
   numbers with `0 <= used <= total`.
3. **Not known.** A figure that cannot be read, or is refused, is `None`. The report prints it as `not known`, and it
   is logged at `WARNING`, so a missing figure is never taken for a zero.

The readers are injected in the constructor, so a test gives the meter fixed figures and the default reads psutil.

**Limit gate.** [`LimitGate`](limits/gate.py) decides whether a new agent may start, from the limits of
[`OrchestratorConfig`](../models/config/orchestrator/config.py). It only decides starts (BR-F5-09):

1. **Machine.** `over_machine_limit()` is `True` when a known CPU figure is at or over `max_cpu_percent`, or a known memory
   figure is at or over `max_memory_percent`. Their defaults are 85 and 80 percent. An unknown figure never counts as over
   its limit (UC-F5-10), and the reason is logged at `WARNING`.
2. **Agents.** `startable(ready_tasks, running_agents)` returns 0 when the machine is over a limit, and otherwise the
   number of ready tasks that fit under `max_agents` (default 8), never negative.
3. **One.** `may_start(running_agents)` tells whether one more agent may start.

The gate holds no running agent and has no method that stops one, so a limit passed while agents run only stops new
starts (BR-F5-09).

**Progress report.** [`ProgressReporter`](progress/reporter.py) builds one report of a run every `report_interval_s`
(default 120 seconds, REQ-T06-06), and prints it:

1. **Source.** [`ProgressSource`](progress/sources/source.py) is the abstract contract of a source: its `read()` gives
   a `RunSnapshot`, and raises `SEProgressSourceError` (a [`SEProgressError`](progress/exceptions/progress_errors.py))
   when the journal cannot be read. No source backed by the run's journal exists yet, and the plan leaves it to the run
   of a ticket (T5.07). The only source in the repository is the test stand-in.
2. **Machine.** The reporter reads the machine through the `MachineMeter`, as above.
3. **Report.** `build_report()` numbers the report, and holds the snapshot, which is left out when the journal cannot
   be read, the machine reading and the limits. Nothing else is read, so the report costs no model call.
4. **Clock.** `arm()` starts the clock with one reading. `tick()` reads the clock and prints a report when the interval
   has passed, returning `True`. Until it is armed, a tick only starts the clock and prints nothing.
5. **Print.** `report_now()` prints the report through a `ProgressReportPrinter`, and logs its number at `INFO`.

```mermaid
flowchart LR
    source[ProgressSource: journal] -->|read| snapshot[RunSnapshot]
    meter[MachineMeter: CPU and memory] -->|read| reading[MachineReading]
    clock[Clock: every report_interval_s] -->|tick| reporter[ProgressReporter]
    snapshot --> reporter
    reading --> reporter
    reporter -->|build_report| report[ProgressReport]
    report -->|print_report| printer[ProgressReportPrinter]
    meter --> gate[LimitGate]
    gate -->|startable: 0 over a limit| starts[New agents: 0 to max_agents]
    gate -.->|never stops| agents[Running agents]
```

## 🕸️ Code graph

![graphify graph of orchestrator](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `JournalRecorder` (21 edges),
`WorktreeFolder` (17 edges), `JournalStateFile` (16 edges), `AgentRunner` (13 edges) and `GitProcess` (13 edges), with
`MachineMeter` (12 edges) among the machine readers; the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/orchestrator
```

## 📁 Structure

```text
orchestrator/
├── README.md                          # This page
├── __init__.py                        # The orchestrator package
├── agent_runs/                        # One entity: an agent run, through an AI coding tool
│   ├── agent_run.py                   # AgentRunner: availability, command, timeout, answer
│   ├── request.py                     # AgentRunRequestBuilder: tier and tools of each agent kind
│   └── exceptions/
│       └── agent_run_errors.py        # SEAgentRunError, SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable
├── exceptions/                        # The error families of the fixed commands and the graph
│   ├── fixed_command_errors.py        # SEFixedCommandError and SEFixedCommandUnstartable
│   ├── graph_errors.py                # SEGraphError and its seven refusals
│   └── __init__.py                    # Re-exports every error, sorted in __all__
├── fixed_commands/                    # One entity: a fixed command
│   ├── fixed_command.py               # FixedCommand, a Runnable
│   └── factories/
│       └── factory.py                 # FixedCommandFactory, a RunnableFactory
├── graphs/                            # One entity: a task graph
│   └── graph.py                       # TaskGraph: checks and waves
├── journals/                          # The run journal, and the resume of a stopped run
│   ├── state_file.py                  # JournalStateFile: reads and atomically writes state.json
│   ├── plan_digest.py                 # JournalPlanDigest: sha256 digests of the plan and its tasks
│   ├── recorder.py                    # JournalRecorder: records each task's state as the run goes
│   ├── resume_planner.py              # JournalResumePlanner: checks the plan and finds where to resume
│   └── exceptions/
│       └── journal_errors.py          # The errors of the journal
├── limits/                            # One entity: the limit gate on the agents
│   └── gate.py                        # LimitGate: decides whether a new agent may start
├── machines/                          # One entity: the reading of the machine
│   └── meter.py                       # MachineMeter: CPU and memory through psutil, or not known
├── progress/                          # The progress report of a run
│   ├── reporter.py                    # ProgressReporter: builds and prints one report per interval
│   ├── sources/
│   │   └── source.py                  # ProgressSource: the abstract contract of a source of snapshots
│   └── exceptions/
│       └── progress_errors.py         # SEProgressError and SEProgressSourceError
├── worktrees/                         # The worktrees of a run, and the Git checks
│   ├── worktree.py                    # WorktreeFolder: create, list and remove the worktrees
│   ├── exceptions/
│   │   └── worktree_errors.py         # The errors of the worktrees and the Git guard
│   ├── guards/
│   │   └── guard.py                   # GitGuard: refuses the Git actions reserved to a person
│   └── processes/
│       └── process.py                 # GitProcess: runs Git as a list of arguments
└── handoffs/                          # The hand-offs of a ticket, and their integration
    ├── handoff.py                     # HandoffFile: saves, loads and removes a hand-off
    ├── exceptions/
    │   └── handoff_errors.py          # The errors of the hand-offs
    └── integrations/
        └── integration.py             # WaveIntegration: applies a wave's hand-offs in task order
```

## 🚀 Usage

The orchestrator is used from Python, by the commands of `src/hscaffold/commands/` (T5.02 onwards), in this order:

```python
from pathlib import Path

from hscaffold.orchestrator.fixed_commands.factories.factory import FixedCommandFactory
from hscaffold.orchestrator.graphs.graph import TaskGraph

waves = TaskGraph(tasks, agent_roles).waves()
command = FixedCommandFactory(["uv", "run", "pytest", "tests/orchestrator", "-n", "2"], Path(".")).create()
command.initialize()
command.run()
print(command.result.status)
```

`tasks` is a list of `PlanTask` and `agent_roles` maps each agent kind to its `AgentRole`. A caller that needs the
outcome reads `result` after `run()`, then calls `close()` in every case.

## ✅ Testing

```bash
uv run pytest tests/orchestrator -n 2
```

The tests of this folder live in `tests/orchestrator/`, and mirror its layout. A refused graph, a failing command, a
worktree, a hand-off and a conflict are tested with real plans, real Git repositories and real processes, never with
mocks.

## 📖 Related documentation

- [t06-orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md): the capability this folder builds.
- [REQ-T06-06, progress report every two minutes](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md).
- [REQ-T06-08, limits on agents, CPU and memory](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).
- [BR-F5-09, the machine is never saturated](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).
- [UC-F5-10, follow the progress of the runs](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).
- [S-F5-01, progress report](../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).
- [Repository layout](../../../docs/specs/03-technical/repository-layout.md) (D438).
- [REQ-T06-02, agents started through the AI coding tool adapter](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md).
- [I-T06-01, the agent run contract](../../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).
- [I-T05-01, the AI coding tool adapter interface](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- [REQ-T05-07, what a tool lacks is reported](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- [BR-F5-10, each agent kind runs on its tier](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- [REQ-T06-04, worktrees and hand-offs](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md).
- [REQ-T08-04, agents never take the actions reserved to a person](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- [E-F5-02, a plan and its task](../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md).
- [E-F5-03, the run journal](../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).
- [REQ-T06-05, the journal and the resume](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md).
- [UC-F5-11, resume a stopped run](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).
- [BR-F5-01, nothing is built before a person approves the plan](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md).
- [E-F5-04, a hand-off](../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md).
- [BR-F5-02, the tests come first](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md).
- [BR-F5-03, a file is owned by one task per wave](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md).
- [BR-F5-04, workers hand off uncommitted patches from their own worktrees](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md).
- [UC-F5-02, plan a ticket as a task graph](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md).
- [UC-F5-04, run a ticket in waves](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
- [Platforms budget](../../../docs/specs/05-non-functional/platforms.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
