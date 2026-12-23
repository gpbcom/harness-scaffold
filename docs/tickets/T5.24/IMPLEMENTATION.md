# 🎫 T5.24: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The gate and the integration give a path to the same task, brace groups expanded ([TICKET.md](TICKET.md), criterion 1; [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
- An agent is retried once, and a second ending without a result is never a pass ([REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)).
- One verdict file, read in pages that never cut a check ([REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)).
- A run with no failure behaves as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 10).
- A question the specifications do not answer gets the most conservative option ([TKT-8](../../harness/rules/tkt-8.md)).
- A runnable is built only by a factory, and a folder holds at most five Python files ([AGENT.md](../../../AGENT.md)).
- The review fix round and the ticket run were held by T5.09, so this ticket does not change them ([PLAN.md](PLAN.md), assumptions).

No worker reported a decision, so the choices below come from the plan and the diff.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How `files` entries are read | One class, `FileOwnership` | Each caller keeps its own matching | The hook now follows a wider grammar |
| [📜 D2](#d2) | How a timeout or a skip reaches the verdict file | New status enum, derived when the record is built | Add a status to the done check's own enum | A timeout is inferred, not reported |
| [📜 D3](#d3) | Where the retry happens | Inside the worker, same worktree | The wave's retry of a failed task | A second runnable layer around the agent run |
| [📜 D4](#d4) | How the cause of an ending is known | Marker phrases in the answer text | The adapter reports it | A new wording is read as no cause |
| [📜 D5](#d5) | What happens to a path no entry matches | Single closest owner, else an assumption | Guess an owner | Some blockers reach no task |
| [📜 D6](#d6) | How far routing is wired | Router and verdict blockers only | Change the review fix round too | No run routes a check's blockers yet |
| [📜 D7](#d7) | Which worktrees are kept | Those with no saved hand-off, marked by a file | Every task not integrated | A refused hand-off loses its worktree |
| [📜 D8](#d8) | How tests written first are protected | Refused at integration | The ownership rules alone | A test-writer file cannot be moved by any task |

## <a id="d1"></a>📜 D1: How `files` entries are read

**Chosen:** one class shared by the gate, the integration and the router · **Where:** [`src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py:9-35`](../../../src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py#L9-L35) · **Source:** plan (K14, K18, K22)

| Option | For | Against |
| --- | --- | --- |
| ✅ One `FileOwnership` class | Meets criterion 1: one reading, so a path has one owner in the hook ([`src/hscaffold/module/rule/hook/guard/ownership/ownership.py:113`](../../../src/hscaffold/module/rule/hook/guard/ownership/ownership.py#L113)) and in the integration ([`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:408`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L408)) | A custom glob translator to keep ([`src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py:132-173`](../../../src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py#L132-L173)) |
| Each caller keeps its own matching | No change to working code | The hook matched exact paths and folder prefixes and the integration exact entries, so the two could disagree, which REQ-T06-10 rules out |

**Trade-off:** globs and braces are now honoured where they were not before. The folder test of an appended file still compares the raw entries ([`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:220`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L220)).

**Revisit when:** a plan needs a pattern form the translator does not read.

## <a id="d2"></a>📜 D2: How a timeout or a skip reaches the verdict file

**Chosen:** `CheckStatus` with `timed-out` and `skipped`, derived from the done report · **Where:** [`src/hscaffold/module/ticket/verdict/record/record.py:35-55`](../../../src/hscaffold/module/ticket/verdict/record/record.py#L35-L55) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate enum, derived | `DoneStatus` and `DoneVerdict` stay as they are, so the T5.08 tests pass unchanged (D47) | A timeout is recognised by "failed, no exit code, with evidence", which ties the builder to how the done gate writes it |
| Add the status to the done check's enum | The gate would state the timeout itself | Changes T5.08's models and tests |

**Trade-off:** an inference in place of a reported fact. Neither status can pass: a passed record holding a failing check is refused ([`src/hscaffold/model/module/ticket/verdict/record/record.py:137-141`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L137-L141)).

**Revisit when:** the done gate writes another kind of failure with no exit code and an evidence file, which would be recorded as `timed-out`.

## <a id="d3"></a>📜 D3: Where the retry happens

**Chosen:** `AgentRetry` inside the worker, in the same worktree · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:185-217`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/retry.py#L185-L217) · **Source:** plan (K17, K21)

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the worker | The second run sees the first one's files and notes (REQ-T06-11); a final flag stops the wave from running it a third time ([`src/hscaffold/module/ticket/run/wave/wave.py:384-386`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L384-L386)) | Another runnable and factory |
| The wave's existing retry of a failed task | Already there | The plan keeps the retry in the worker so that the earlier work is in the same worktree and no agent is retried more than once |

**Trade-off:** two kinds of retry now exist, one for an ending without result and the wave's one for a refused or failed task.

**Revisit when:** a run needs more than two attempts (`ATTEMPTS_MAX`, [`src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:47`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/retry.py#L47), records the limit).

## <a id="d4"></a>📜 D4: How the cause of an ending is known

**Chosen:** fixed lower-case marker phrases in `ClassVar`s · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/ending/ending.py:25-31`](../../../src/hscaffold/engine/orchestrator/run/agent/ending/ending.py#L25-L31) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Markers in the class | Works with the adapters as they are, which report neither a turn limit nor a full context | Data in Python, against AGENT.md's "Data and enums"; a new wording falls back to `no-answer` or to no retry |
| A catalogue in `conf/app.yaml` | Follows the data rule | The file was held by T5.31 and T6.07 |
| The adapter reports the cause | Exact | No adapter does so today |

**Trade-off:** a result with no structured answer and no marker is not retried ([`src/hscaffold/engine/orchestrator/run/agent/ending/ending.py:83-84`](../../../src/hscaffold/engine/orchestrator/run/agent/ending/ending.py#L83-L84)).

**Revisit when:** `app.yaml` is free, or an adapter reports the cause.

## <a id="d5"></a>📜 D5: What happens to a path no entry matches

**Chosen:** the only task sharing the most leading folders, else an assumption · **Where:** [`src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py:284-313`](../../../src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py#L284-L313) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Single closest owner, else assumption | REQ-T06-10 criterion 10 and TKT-8: a tie or no shared folder never guesses | A root file outside every entry reaches no task |
| Always pick a task (first in plan order) | Every blocker is fixed by someone | An invented owner |

The paths themselves are read from the blocker's text by one pattern, which keeps a leading dot and leaves out `..` segments ([`src/hscaffold/engine/orchestrator/fix/router/router.py:102-117`](../../../src/hscaffold/engine/orchestrator/fix/router/router.py#L102-L117)). A bare decimal is also read as a path, see the follow-up in [EXPLAIN.md](EXPLAIN.md).

**Trade-off:** fewer blockers are fixed automatically.

**Revisit when:** assumptions from unowned paths become frequent; nobody has measured it.

## <a id="d6"></a>📜 D6: How far routing is wired

**Chosen:** `FixRouter` serves the worker's fixer status and the verdict file gives its blockers; the review fix round is unchanged · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:242-249`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L242-L249) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave the review fix round | It was held by T5.09 (TKT-16) | No run calls `FixRouter.route`; criterion 2 is tested with a stand-in review |
| Change the review fix round now | A run would route check blockers | Would change files another open ticket held |

**Trade-off:** the routing is delivered as a part for a later change to adopt.

**Revisit when:** the review fix round adopts `FixRouter`.

## <a id="d7"></a>📜 D7: Which worktrees are kept

**Chosen:** the worktree of a worker that saved no hand-off, marked by `<ticket>-<task>.kept` · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:271-280`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L271-L280) · **Source:** plan, and the review for the alternative

| Option | For | Against |
| --- | --- | --- |
| ✅ No saved hand-off, marker file | A saved hand-off already holds the work as a patch; `remove_all` can skip a kept folder from the marker alone ([`src/hscaffold/engine/orchestrator/worktree/keep/keep.py:79-92`](../../../src/hscaffold/engine/orchestrator/worktree/keep/keep.py#L79-L92)) | A hand-off refused later at integration loses its worktree, short of criterion 7's "each task not integrated"; existing T5.07 tests had to change |
| Keep every task not integrated | Matches criterion 7's words | The worker removes a handed-off worktree before integration runs, so integration would need the worktree to be left in place |

**Trade-off:** the refused hand-off case is not covered. Kept folders stay until a person's prune, which this ticket does not build.

**Revisit when:** the work of a refused hand-off is needed after the run, or kept folders pile up.

## <a id="d8"></a>📜 D8: How tests written first are protected

**Chosen:** integration refuses any task's patch that deletes or renames away a file of a test-writer task · **Where:** [`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:419-430`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L419-L430) · **Source:** plan; the use of `git apply --summary` is read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse at integration | Holds whatever the task owns (BR-F5-02); Git says what the patch removes ([`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:226-250`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L226-L250)) | Parses Git's summary text, renames and quoting included ([`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:115-146`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L115-L146)) |
| The ownership rules alone | No new parsing | They let a task that owns the test delete or move it |

**Trade-off:** a legitimate move of such a test needs a change of plan.

**Revisit when:** a ticket must rename a test written first. Why the summary was preferred over reading the patch headers is not recorded (open point).

## 🧐 Assumptions behind the choices

- A blocker path with a `..` segment (`../other/a.py`, `src/../b.py`) is left out of `files_named`, so it routes to no owner, the conservative choice under TKT-8: supports [D5](#d5).
