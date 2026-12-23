
# 🎫 T5.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The run is built on the task graph, worktrees, hand-offs and journal of T5.01 to T5.04, whose engine files this ticket does not change ([TICKET.md](TICKET.md), acceptance criteria 1 to 8).
- A runnable is an `AsyncRunnable` built only in its factory, and a command class holds no logic ([`AGENT.md`](../../../AGENT.md), "Lifecycle" and "The rule that is reversed").
- One class per file, no module-level code, folders of one singular word, so regexes and tables are `ClassVar`s ([`AGENT.md`](../../../AGENT.md), "File shape").
- A task failing twice stops the run, and no worktree or temporary file is left whatever the outcome (criteria 7 and 8).
- Nothing is invented: UC-F5-04 and FL-F5-02 are Proposed, so `--force` is not built (assumptions of [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the command runs | Factory, `asyncio.run(run.execute())`, `run.exit_code` | Add the run to `PlanApprovalGate` | One more object, no logic in the command |
| [📜 D2](#d2) | Rounds of a wave | One loop of rounds, one integrate call per round | One retry loop per task | A barrier between rounds |
| [📜 D3](#d3) | Counting running agents | Plain counter after `may_start` | `asyncio.Semaphore` | Relies on the single-threaded loop |
| [📜 D4](#d4) | Worker errors | `gather(return_exceptions=True)`, first error re-raised | Plain `gather` or `TaskGroup` | Every worktree closes first |
| [📜 D5](#d5) | Conflict handling | Integrator, then `_apply_rest` with `--include` | `--exclude`, or file by file | Escaping of four glob characters |
| [📜 D6](#d6) | Recording integration | Check the journal state first | Catch `SEJournalTransitionRefused` | One extra journal read |
| [📜 D7](#d7) | Invalid plan graph | `waves()` raises `SETicketPlanUnreadable` | `current()` returns `False` | Wider change in the plan document |
| [📜 D8](#d8) | Unknown status in an answer | Raw check in `TaskWorker.run` | Change `AgentRun` | Small duplicated check |
| [📜 D9](#d9) | Own files on a changed plan | Keep old, append new | Only the new ones | Files of removed tasks stay listed |
| [📜 D10](#d10) | `close()` failure | Swallow only when the run failed | Always swallow or always raise | None of the two silent cases |
| [📜 D11](#d11) | Pack keys of the test load | `PythonPack.ID`, `TypeScriptPack.ID` | Literal names or file extensions | Module imports two packs |
| [📜 D12](#d12) | Helpers of the worker | Created inside its methods | Constructor arguments | Not swappable in tests |
| [📜 D13](#d13) | Gate helpers | `ClassVar`s and private methods of one class | A link-reader class | A larger class |
| [📜 D14](#d14) | READMEs and merge with develop | Run section added, both sides kept | Take one side wholesale | Hand-fixed tree, checked with `git merge-tree` |

## <a id="d1"></a>📜 D1: How the command runs

**Chosen:** factory, executed, exit code read · **Where:** [`src/hscaffold/command/ticket/ticket.py:102-116`](../../../src/hscaffold/command/ticket/ticket.py#L102-L116) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ `TicketRunFactory(...).create()`, `asyncio.run(run.execute())` | The run is an `AsyncRunnable` built in its factory and the command holds no logic, as the layout rules demand | One more object than a gate call |
| Add the run to `PlanApprovalGate` | Fewer classes | The gate would run agents, and the command rules forbid the logic |

**Trade-off:** one extra class for rule compliance. **Revisit when:** T5.11 adds a start rule that must run before the run.

## <a id="d2"></a>📜 D2: Rounds of a wave

**Chosen:** a loop of rounds · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:341-399`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L341-L399) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Rounds: run the todo, integrate all hand-offs in one call, compute the next todo | Keeps task order, and lets owners of blocking files be integrated before blocked tasks are handled | A barrier between rounds |
| Recursion per task | Short code | Integration order would be lost |
| One independent retry loop per task | No barrier | Integration is one ordered call, so tasks could not be ordered |

**Trade-off:** a retried task waits for the slowest of its round. **Revisit when:** wave time is shown to be dominated by that wait; no measure exists yet.

## <a id="d3"></a>📜 D3: Counting running agents

**Chosen:** a plain counter raised right after `may_start`, with no `await` between · **Where:** [`wave.py:235-240`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L235-L240) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain attribute | `LimitGate` decides by agents running, which the counter mirrors; the event loop makes check and increment atomic | Breaks if made multi-threaded |
| `asyncio.Semaphore` | Standard tool | Cannot mirror a decision made by `LimitGate` |
| A lock around the check | Explicit | Needless with no `await` between |

**Trade-off:** correctness rests on the single-threaded loop. **Revisit when:** workers run in threads.

## <a id="d4"></a>📜 D4: Worker errors

**Chosen:** `gather(return_exceptions=True)` then re-raise the first · **Where:** [`wave.py:267-289`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L267-L289) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Gather all, raise afterwards | Every worker closes its worktree before the error rises (criterion 7) | Later errors are not reported |
| Plain `gather` | Simplest | Siblings may still be running when the error rises |
| `TaskGroup` | Structured | Cancels siblings, which would leave their worktrees mid-work |

**Trade-off:** only the first error is shown. **Revisit when:** a person needs every error of a round.

## <a id="d5"></a>📜 D5: Conflict handling

**Chosen:** the integrator resolves the conflicting files, then `_apply_rest` applies the others · **Where:** [`integration.py:172-238`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L172-L238), [`_escape`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L132) · **Source:** K18, FIX-K18+K07, review round 3

| Option | For | Against |
| --- | --- | --- |
| ✅ `git apply --check`, then `--binary --include=<escaped file>` for the rest, hand-off kept on failure | A failure leaves the checkout untouched; `HandoffFile` stays unchanged | Escapes only the four glob characters Git documents |
| Apply the whole patch with `--exclude` | One call | Not chosen by the worker; the reason is not recorded |
| Change `HandoffFile.integrate` to apply files one by one | Simple | It is an engine file outside this ticket |
| `:(literal)` pathspec | Exact | Not supported by `git apply --include` |

Review round 3 found that unescaped names holding `[` were skipped without an error and the work lost; `_escape` fixes it, tested for `[` only.

**Trade-off:** the integrator is also run through the engine's request builder, so it gets the editing tools it needs. **Revisit when:** a case for `*`, `?` or a backslash fails (a follow-up), or `HandoffFile` saves with `--no-renames`.

## <a id="d6"></a>📜 D6: Recording integration

**Chosen:** check that the journal state is `HANDED_OFF` before `task_integrated` · **Where:** [`integration.py:105`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L105) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit state check | Blocked tasks stay blocked, no exception as control flow | One extra journal read |
| Catch `SEJournalTransitionRefused` | No extra read | An exception as control flow |

**Trade-off:** one read. **Revisit when:** the journal read becomes costly.

## <a id="d7"></a>📜 D7: A refused task graph

**Chosen:** `waves()` raises `SETicketPlanUnreadable` naming the graph error · **Where:** [`document.py:419-440`](../../../src/hscaffold/module/ticket/plan/document/document.py#L419-L440) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise in `waves()` | No second check in the run gate; every caller gets one readable error | `current()` and `show()` now raise for an invalid graph rather than report a stale plan |
| `current()` returns `False` and the gate reads the graph itself | No behaviour change elsewhere | A second check in the gate |
| Catch `SEGraphError` only in `current()` | Narrow | The other callers still see a raw `SEGraphError` |

**Trade-off:** a general behaviour change in the plan document. **Revisit when:** a caller needs a stale answer for an invalid graph.

## <a id="d8"></a>📜 D8: An unknown status in an answer

**Chosen:** check the raw status key in `TaskWorker.run` before the `match` · **Where:** [`worker.py:167-219`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L167-L219) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw check in the worker | The engine stays unchanged, as the brief demands | A small duplicated check |
| Change `AgentRun` to refuse unknown statuses | One place | An engine file outside the ticket |
| Trust `AgentRun`'s default of done | No code | An unknown status would pass as done |

**Revisit when:** `AgentRun` refuses unknown statuses itself.

## <a id="d9"></a>📜 D9: Own files on a changed plan

**Chosen:** keep the old own files, append the new · **Where:** [`run.py:139-172`](../../../src/hscaffold/module/ticket/run/run.py#L139-L172) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Old kept, new appended | Files of the first run stay in the journal (tested) | Lists files of tasks since removed |
| Only the new | Exact | Loses the files of the first run |

**Revisit when:** files of removed tasks cause a refusal. See the ownership follow-up.

## <a id="d10"></a>📜 D10: A clean-up failure in `close()`

**Chosen:** swallow `SEGitError` and `OSError` only when the run failed · **Where:** [`run.py:211-229`](../../../src/hscaffold/module/ticket/run/run.py#L211-L229) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Conditional | Never hides the run's error; a failed clean-up after success is not silent | Two paths to test |
| Always swallow | Simple | Leaves worktrees silently after success (criterion 7) |
| Always raise | Simple | Hides the run's own error |

**Revisit when:** a lock per ticket changes who may clean up.

## <a id="d11"></a>📜 D11: Pack keys of the test load

**Chosen:** key the tables and `problem()` on `PythonPack.ID` and `TypeScriptPack.ID` · **Where:** [`load.py:53-58`](../../../src/hscaffold/module/ticket/run/load/load.py#L53-L58), [`load.py:291-309`](../../../src/hscaffold/module/ticket/run/load/load.py#L291-L309) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Pack ids | No language name written in the engine's code; the layer rules allow the import | The module imports two pack classes |
| Literal `python`/`typescript` | Simple | Fails `test_language_name` |
| File extension | No import | Breaks the stand-in `go` pack test, all of whose stand-ins use `.py` |
| Output format | No keys | Drops the `pack_id` contract |

**Revisit when:** a third pack needs a table entry.

## <a id="d12"></a>📜 D12: Helpers of the worker

**Chosen:** `WorktreeFolder`, `HandoffFile`, `WorkerPrompt` and the request builder are created inside the methods · **Where:** [`worker.py:134-165`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L134-L165) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the methods | The constructor stays as the interface fixes it | Cannot be swapped in tests |
| Constructor arguments | Swappable | Changes the pinned interface |

The agent is built through `AgentRunFactory` and run with `execute()`, so that a runnable is built only in a factory. **Revisit when:** a test needs to swap one of them.

## <a id="d13"></a>📜 D13: Helpers of the gate

**Chosen:** the link and scheme patterns as `ClassVar`s and private methods of `TicketRunGate`; two messages for a tool not installed and without a headless mode · **Where:** [`gate.py:38-95`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L38-L95), [`gate.py:150-170`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L150-L170) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One class | One file and one class, as the interface lists; the person is told which is missing | A larger class |
| A link-reader class | Smaller classes | Not in the interface |
| Module-level regexes | Short | Forbidden by the layout rules |

**Revisit when:** the link rules grow.

## <a id="d14"></a>📜 D14: READMEs and the merge with develop

**Chosen:** the run section added to the READMEs, one flowchart node pair in the command README, and the develop conflict resolved by a three-way merge keeping both sides · **Where:** [`src/hscaffold/module/ticket/README.md:383-405`](../../../src/hscaffold/module/ticket/README.md#L383-L405), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K23, K24

| Option | For | Against |
| --- | --- | --- |
| ✅ Both sides kept, exit codes added to the existing list of step 16 | Develop's done-check text and the run text both stay | The tree order is fixed by hand, so it was verified with `git merge-tree` |
| Take develop's file and re-apply by hand | Clean base | More risk of losing text |
| Keep only the ticket's version | Simple | Drops develop's text |

The READMEs above the ticket module are left out of date, as a follow-up in [EXPLAIN.md](EXPLAIN.md). **Revisit when:** T5.28 edits the same files.

## 🧐 Assumptions behind the choices

- UC-F5-04 and FL-F5-02 are still Proposed, so `--force` is not built: supports [D1](#d1).
- The start rule, done check, review and assignee belong to other tickets: supports [D1](#d1) and [D13](#d13).
- The stand-in AI tool follows the one of T5.02's contract suites: supports [D11](#d11).
