🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T06-01 Agent run contract

# 🔌 I-T06-01 Agent run contract

**Status:** ✅ specified

## 🧭 Purpose

The agent run contract is what the orchestrator needs to run one task of a plan: prepare a worktree, start an agent in it through the AI coding tool adapter, take its hand-off, run a fixed command, and integrate. The orchestrator implements it once; the adapters supply the tool-specific part through [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). The names below are Proposed. Every operation that starts a process (an agent, a fixed command, Git) is an `AsyncRunnable`, one per run, built by its factory.

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `start_worktree(ticket, task)` | A ticket id, a task of the plan | A `Worktree`: its path beside the main checkout, the tree it starts from | `SEWorktreeCreateFailed` |
| `AgentRun(adapter, request)`, awaited with `execute()` | An `AgentRequest` | An `AgentResult`, in its `result` | `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable` |
| `OneShotAgent[AnswerT](kind, task, brief, answer, config)`, awaited with `execute()` | An agent kind, a task id, a brief, the Pydantic model of the answer | The validated answer in its `answer`, the call's record in its `record` ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [REQ-T06-22](../../../03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)) | `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid`, `SEAgentNotDone`, `SEAgentWriteRefused` |
| `handoff(task)` | A task id | A `HandOff` ([E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)): the patch of the task's changes and its record | `SEHandOffOutsideTask` |
| `integrate(wave)` | The task ids of a wave, in task order | The integrated ids, or the first conflict with its files | `SEIntegrationConflict` |
| `run_fixed(command)` | A `FixedCommand`: the argument list, the folder, the timeout in seconds | A `FixedResult`: the exit code, the captured output, the duration | `SEFixedCommandTimeout` |
| `step_kinds()` | None | The registry of the step kinds the code knows: run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish ([REQ-T06-14](../../../03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)) | A kind that a workflow pack names and the registry lacks: named |
| `record(event)` | A task state change, a timing, a token count | Nothing: the journal ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)) is written | `SEJournalUnwritable` |
| `report()` | none | The progress report of [S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md) as data | none |
| `cleanup(run)` | A run | Nothing: every worktree and process of the run is removed | none |

## 🏷️ Data exchanged

- **AgentRequest**: `task_id`, `agent_kind`, `tier` (`strong`, `mid`, `light`, [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)), `prompt` (the task's brief, its interface and the links it names, [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)), `tools` (generic names: `read`, `search`, `edit`, `write`, `shell`), `worktree` (the folder it works in), `files` (the files the task owns), `reasoning` (`low`, `medium` or `high`, optional, turned into the provider's own setting by [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), `max_turns` (optional), `timeout_s`, and the shape of the expected result.
- **AgentResult**: `status` (`done`, `blocked`, `failed`), `blocked-by` (each file of another task and what to change), `assumptions`, `handoff`, `tokens` per model or `not known`, `turns` used and whether the limit was reached, `started` and `ended` in UTC, the path of the raw log, and the lacks reported by the adapter ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The first four fields are those of [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md).
- **FixedCommand** and **FixedResult**: as above. A fixed command never reaches an adapter.

A request without `reasoning` or `max_turns` is run as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), and an adapter that lacks either reports it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). An `AgentRequest` holds no credential and the environment of the agent holds none of the engine's tokens ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🚨 Errors

| Error | Raised when | The engine reports it |
| --- | --- | --- |
| `SEAgentUnavailable` | The tool is missing, not signed in, or has no headless mode | The run does not start; the message names the tool and the fix |
| `SEAgentTimeout` | An agent runs past `timeout_s` | The task is `failed`, its process group stopped |
| `SEAgentOutputUnreadable` | The answer cannot be read | Retried once, then `failed`, never read as a pass |
| `SEHandOffOutsideTask` | A patch touches a file the task does not own | Refused, the task goes back to its owner ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)) |
| `SEIntegrationConflict` | Two patches of a wave do not apply together | The integrator resolves it, still with no commit ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)) |
| `SEFixedCommandTimeout` | A fixed command runs past its timeout | The command's process group is stopped, the task is `failed` |
| `SEWorktreeCreateFailed` | A worktree cannot be made | Nothing is left behind ([REQ-T06-04](../../../03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)) |
| `SEJournalUnwritable` | The journal cannot be written | The run stops; the next run resumes |
| `SEAgentAnswerInvalid` | A one-off call's answer is refused by its model | Retried by the kind's policy, then mapped by the module to its own family ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) |
| `SEAgentNotDone` | A one-off call's run ends blocked or failed, or with no structured result | As `SEAgentAnswerInvalid` |
| `SEAgentWriteRefused` | A read-only agent changed its throwaway worktree | Not retried; nothing reaches the project ([REQ-T06-23](../../../03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)) |

## 🪛 Implementations

One: the orchestrator of `src/hscaffold/engine/orchestrator/`, used by the ticket commands ([F5](../../../02-functional/f05-tickets/README.md)), the adoption agent ([F2](../../../02-functional/f02-project-adoption/README.md)), the retro-specs ([F4](../../../02-functional/f04-specifications/README.md)) and the QA fleet ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)). A test uses a stand-in runner that implements the same operations without a process. There is no registration: a module asks for the orchestrator, and a different tool is a different adapter, not a different orchestrator ([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)).

## 🔖 Versioning

The contract is internal to the engine and versioned with it. A field added to a request or a result has a default, so a stand-in written earlier keeps working. The journal and the hand-off records carry a schema version so that a run started by an older engine can be resumed or refused with both versions named.

## 🧪 Tests

Contract tests of the orchestrator against the stand-in executable of each adapter ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)): a task is run, handed off and integrated; a blocked task names the file; an unreadable answer is retried once; a timeout stops the group; a fixed command's exit code decides; `cleanup` leaves no worktree and no process. On Windows, macOS and Linux.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): Cursor's headless runs. [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): the limits on tokens or cost that a request or a run may carry.

---

⬆️ [Up](README.md)
