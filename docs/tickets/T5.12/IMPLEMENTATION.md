# 🎫 T5.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A recorded call is written once and a tool that reports no tokens gives `not known`, never an estimate (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md)).
- A report is kept only when every figure comes from the facts and every lever has a priority (criteria 3 and 4, UC-F7-06).
- No ticket step writes or commits a code graph, and the phase end draws them once in a change of its own (criteria 5 and 6, D57).
- "Done" must mean what the start rule means, on the configured development branch (BR-F5-08, TKT-23).
- Layers are `command`, `module`, `engine`, `extension`, `core`, `model`, each using only the ones below, and one class per file ([`AGENT.md`](../../../AGENT.md)).
- Collecting the facts of 30 tickets must take under 5 minutes, NFR-PERF-08 (Proposed).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When the report file is written | Check the answer first, write only when it passes | Write, then remove on failure | A failing answer leaves no file, so the analyst's text is only printed as findings |
| [📜 D2](#d2) | Where the fact reader gets "done" | Lazily, from `git.development-branch` of `harness.yaml` | Each caller builds `DoneTickets` | The reader depends on `HarnessConfigFile` and reads the file on each read |
| [📜 D3](#d3) | Who records agent calls | `TaskWorker` only | Record every agent kind | Planner, reviewer and others are missing from the timings |
| [📜 D4](#d4) | How the code graphs are drawn and published | A clean worktree and a branch of its own, one commit, no hooks | Draw in the main checkout | Hooks and signing are bypassed and the branch is not published |
| [📜 D5](#d5) | How graph hand-offs are stopped | Refused before integration | Let the commit step filter them | A refused task reruns with a wrong instruction |
| [📜 D6](#d6) | How the report's figures are checked | A figure must equal one taken from the facts | Allow computed figures | The analyst will fail the check often |
| [📜 D7](#d7) | How a call is recorded twice | Skipped by its call id | Append again | An id must be unique per task start |

## <a id="d1"></a>📜 D1: When the report file is written

**Chosen:** check, then write · **Where:** [`src/hscaffold/module/rule/efficiency/writing/writing.py:188`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L188) · **Source:** FIX task, reported by the worker after the review of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Check the text, write only when it passes | A bad answer never touches a valid existing report, so the start rule does not go back to holding the next phase. No restore logic. | `EfficiencyReportFile.remove` has no caller left in `src/`. |
| Write, then remove on failure | Reuses the file check ([`check.py:356`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L356)). | Overwrote a valid report, then removed it. Keeping it would need a restore of the previous file. |

**Trade-off:** the answer is checked in memory by `findings` ([`check.py:334`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L334)), and a failed text is never saved for the person to read.

**Revisit when:** a person needs to see a rejected report. Save it to a separate file then.

## <a id="d2"></a>📜 D2: Where the fact reader gets "done"

**Chosen:** lazy `_done()` · **Where:** [`src/hscaffold/module/rule/efficiency/fact/fact.py:72`](../../../src/hscaffold/module/rule/efficiency/fact/fact.py#L72) · **Source:** FIX task, after the review of round 1 found `develop` hard-coded

| Option | For | Against |
| --- | --- | --- |
| ✅ The reader resolves `DoneTickets` itself, from `harness.yaml`, unless one is given | One place fixes the four callers. Constructors read no file, so flows built without one still work. | The reader now depends on `HarnessConfigFile`. The loading and error mapping copy `RulesFlow.harness()`, and an unusable file surfaces as a rules error even from `PhaseEnd` (a follow-up). |
| Each caller passes `DoneTickets(root, self.harness().git.development_branch)` | The file is loaded once and the error type stays the caller's. | Four callers to change and to keep in step. |
| A `branch` argument on the reader | Explicit. | Still touches each caller. |

**Trade-off:** a little duplication for one fix. The reader reads `harness.yaml` on every `read()`.

**Revisit when:** the follow-up is done and callers pass the branch.

## <a id="d3"></a>📜 D3: Who records agent calls

**Chosen:** only `TaskWorker` · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:182-203`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L182-L203) · **Source:** the approved plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Record workers' runs | Workers are the bulk of the runs, and the approved plan scoped it so. | The planner, reviewer, integrator, explainer and analyst runs, some on the strongest tier, are absent from [`PROGRESS.md`](PROGRESS.md) and the facts. |
| Record every agent kind | The report would hold all time and tokens (REQ-T06-07). | Wider change in other modules. The reason it was left out is only "the approved plan scoped it this way". |

**Trade-off:** the report understates time and tokens.

**Revisit when:** a later ticket records the other agent runs (a follow-up).

## <a id="d4"></a>📜 D4: How the code graphs are drawn and published

**Chosen:** a clean worktree, one commit on `feature/code-graphs-<phase>` · **Where:** [`src/hscaffold/module/ticket/phase/drawing/drawing.py:224`](../../../src/hscaffold/module/ticket/phase/drawing/drawing.py#L224) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Draw in a clean worktree, commit only the graph paths that changed ([`drawing.py:113`](../../../src/hscaffold/module/ticket/phase/drawing/drawing.py#L113)) | D57 and criterion 6: a change of its own, and a second run changes nothing. The checkout is untouched. | The commit uses `--no-verify --no-gpg-sign` ([`drawing.py:188`](../../../src/hscaffold/module/ticket/phase/drawing/drawing.py#L188)), and starts from the local development branch. |
| Draw in the main checkout | No worktree to create. | Mixes graphs with the work of running tickets (TKT-16). |

The alternative was not named by a worker, and the reason for skipping hooks is not recorded. It is an open point.

**Trade-off:** bypassed hooks and signing, and no publication of the branch (an accepted assumption).

**Revisit when:** a publish module exists.

## <a id="d5"></a>📜 D5: How graph hand-offs are stopped

**Chosen:** refuse the hand-off before integration · **Where:** [`src/hscaffold/module/ticket/run/integration/integration.py:263`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L263) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse any hand-off with a graph path, log an event | Criterion 5: no graph reaches the ticket's tree. | The task reruns with `REFUSED_INSTRUCTION`, wrong when the task owns the path (a follow-up). |
| Filter the paths at commit time | Not considered in the diff. | Open point: no reason recorded. |

**Trade-off:** a blunt refusal for a clear rule.

**Revisit when:** code-graph refusals get their own instruction.

## <a id="d6"></a>📜 D6: How the report's figures are checked

**Chosen:** a figure must be one taken from the facts · **Where:** [`src/hscaffold/module/rule/efficiency/check/check.py:255`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L255) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Only figures present in the facts | Simple and strict, meets criteria 3 and 4 and "never an estimate". | Flags percentages, ratios and the previous report's figures, though UC-F7-06 allows a computed figure that names its inputs. |
| Allow computed figures | Matches UC-F7-06. | Needs rules for naming inputs; no worker proposed them. |

**Trade-off:** the analyst may fail the check often.

**Revisit when:** the previous report's figures join the known set (a follow-up).

## <a id="d7"></a>📜 D7: How a repeated call is recorded

**Chosen:** skip a call with a known id · **Where:** [`src/hscaffold/module/ticket/timing/timing.py:304`](../../../src/hscaffold/module/ticket/timing/timing.py#L304) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip by `call_id` | Each call counts once (criterion 1, TKT-10, TKT-23). | The id must be unique: the worker builds it from the task id and the start time ([`worker.py:193`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L193)). |
| Always append | Simpler. | A re-run would count a call twice. |

**Trade-off:** the file is read and rewritten on each record.

**Revisit when:** a measure shows the rewrite is slow for a long run.

## 🧐 Assumptions behind the choices

- The graph branch is never published: supports [D4](#d4).
