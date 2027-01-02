# 🎫 T9.73: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Steps, verdicts and exit codes stay those of today (acceptance criterion 6 of [TICKET.md](TICKET.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Each check holds its times and slot wait, each throttle wait is in the run's journal, each distinct refusal is written once and each ticket of a phase has its approval-to-start time ([REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)).
- A command run again on the same input does nothing twice ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- Layers, one class per file, five files per folder and the logging rules ([`AGENT.md`](../../../AGENT.md)).
- Documentation graphs are drawn when a phase ends, not by a ticket ([TKT-29](../../harness/rules/tkt-29.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the measures live | Optional fields and new event kinds in existing records | A new file of measures | Each record's model grows |
| [📜 D2](#d2) | What makes a refusal distinct | The exact text of the reason | A structured key | A reworded reason is written again |
| [📜 D3](#d3) | How the first build run is marked | A new progress event from the group run | The journal's start event | A single run is stamped before its own gate |
| [📜 D4](#d4) | Where refusals are written | The group run, never `judge()` | Write inside `judge()` | A forced ticket waiting for the machine leaves no event |
| [📜 D5](#d5) | How the hook finds its run | The worktree folder name | Pass the ticket and task to the hook | It depends on the naming of the folder |
| [📜 D6](#d6) | Which step carries the gate's slot wait | The first heavy step run | Spread or store it apart | Per-step waits are not exact shares |
| [📜 D7](#d7) | How the recorder reaches the throttle | A `recorder` argument before `logger` | Build it in the run factory from the request | It passes through two layers |
| [📜 D8](#d8) | Where the worker creates the recorder | Where it builds the retry, from `root / ".git"` | Create it in `__init__` or inject it | A test cannot substitute it |
| [📜 D9](#d9) | How a duration is measured | Difference of the clock's stamps, never negative | Monotonic time | A clock set back gives zero or a short duration |
| [📜 D10](#d10) | How the worker's wait is tested | By its effect in the journal | Intercept the factory | About one second of waiting |
| [📜 D11](#d11) | How the READMEs are extended | One new subsection | Rewrite or edit in place | The text sits as a separate block |
| [📜 D12](#d12) | Whether graphs are redrawn | No | Draw them now | Graphs stay stale until the phase ends |

## <a id="d1"></a>📜 D1: Where the measures live

**Chosen:** optional fields and new enum members in the records that exist · **Where:** [`src/hscaffold/model/module/ticket/done/verdict/verdict.py:70`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py#L70), [`src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py:22`](../../../src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py#L22) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the verdict, the journal event, the slot and the ticket facts | [REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) names the verdict file, the run's journal and the progress file. Files written before still load | Four models and their exception files grow |
| A separate file of measures | Existing models stay as they are | The requirement names the records where the measures must be |

**Trade-off:** larger models, for records that old files still satisfy and that need no new reader.

**Revisit when:** the owner confirms the "(Proposed)" items of the requirement with other names or places.

## <a id="d2"></a>📜 D2: What makes a refusal distinct

**Chosen:** the exact text of the reason, with line breaks read as spaces · **Where:** [`src/hscaffold/module/ticket/start/rule/queue/queue.py:91-99`](../../../src/hscaffold/module/ticket/start/rule/queue/queue.py#L91-L99) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare the text | The start verdict gives reasons as a list of strings. The plan states that they name only the rule, tickets and files, never a time or a count | A reworded reason is recorded again. A future reason with a count would be written at each change of the count |
| A structured key of rule and named tickets or files | It would not depend on wording | The verdict would have to carry that key, which it does not today |

**Trade-off:** dependence on the wording, to leave the start rule's verdict unchanged.

**Revisit when:** a reason of the start rule includes a time or a count.

## <a id="d3"></a>📜 D3: How the start of the first build run is marked

**Chosen:** a `Build run started` event in the progress file, written once by the group run · **Where:** [`src/hscaffold/module/ticket/start/rule/queue/queue.py:108-120`](../../../src/hscaffold/module/ticket/start/rule/queue/queue.py#L108-L120), [`src/hscaffold/module/ticket/group/run/run.py:397-411`](../../../src/hscaffold/module/ticket/group/run/run.py#L397-L411) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A new progress event | It sits beside the `Plan approved` event, in a file of the repository that the facts reader already reads | A single run is stamped before the run's own gate, and only the first stamp counts |
| The journal's start event | It exists already | The journal lives in the Git directory, not in the versioned ticket folder |
| Stamp after the run's gate passes | The approval-to-start time would be exact | The stamp would have to come from inside the ticket run, not the group run |

**Trade-off:** a run that then stops at its gate fixes the start too early. A follow-up of the first review round records this in [PROGRESS.md](PROGRESS.md).

**Revisit when:** the phase figures show starts that built nothing.

## <a id="d4"></a>📜 D4: Where refusals are written

**Chosen:** the group run asks the start rule to record, and `judge()` writes nothing · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:334-338`](../../../src/hscaffold/module/ticket/group/run/run.py#L334-L338), [`src/hscaffold/module/ticket/start/rule/rule.py:353-365`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L353-L365) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Record from the group run | The plan states that the board's views call `judge()`, so reading the board changes no file | Every caller that refuses a ticket must ask for the record |
| Record inside `judge()` | No caller could forget it | Viewing the board would write to progress files |

**Trade-off:** one explicit call. A forced ticket that only waits for the machine records nothing, although the same hold is recorded without `--force`. The class notes state the behaviour but give no reason: this is an open point, also listed in [PROGRESS.md](PROGRESS.md).

**Revisit when:** the person wants the machine limit counted for forced runs too.

## <a id="d5"></a>📜 D5: How the hand-back hook finds its run

**Chosen:** parse the worktree folder name `<ticket>-<task>` · **Where:** [`src/hscaffold/module/rule/hook/check/check.py:396-409`](../../../src/hscaffold/module/rule/hook/check/check.py#L396-L409) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the folder name | The worktree folder is already named this way, and the constructor of the hook is unchanged | A folder that matches the pattern but belongs to no run is only caught by the missing journal |
| Pass the ticket and task to the hook in its event or environment | It would not depend on a name | The starter of the worker would have to set them |

**Trade-off:** when the name or the journal is not found, nothing is recorded and the decision is unchanged. The journal is also written from the worker's process without a lock, which a follow-up of the first review round records in [PROGRESS.md](PROGRESS.md).

**Revisit when:** worktree folders are named otherwise, or give-up events are seen to be lost.

## <a id="d6"></a>📜 D6: Which step carries the gate's slot wait

**Chosen:** the first heavy step run, and an end-to-end step adds its lock wait · **Where:** [`src/hscaffold/module/ticket/done/check/gate/gate.py:279-293`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L279-L293) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Charge the first heavy step | The gate takes one slot for all its steps, and every check of the verdict still has its own figure, zero when it did not wait | The figure of that step includes a wait that served the later ones too |
| Record the gate's wait apart, outside the checks | It would not favour one step | Criterion 1 asks for the wait on each check |

**Trade-off:** the sum of the waits stays right, while one step carries the shared part.

**Revisit when:** a slot is taken per step.

## <a id="d7"></a>📜 D7: How the recorder reaches the throttle

**Chosen:** a `recorder` argument just before `logger` in the three constructors, passed by keyword · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/factory/factory.py:35`](../../../src/hscaffold/engine/orchestrator/run/agent/factory/factory.py#L35), [`src/hscaffold/engine/orchestrator/run/agent/retry/factory/factory.py:33`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/factory/factory.py#L33), [`src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:68`](../../../src/hscaffold/engine/orchestrator/run/agent/retry/retry.py#L68) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Before `logger` | Existing positional callers of `throttle` and `worktree` are unaffected, and the logger stays last as [`AGENT.md`](../../../AGENT.md) asks | The caller that knows the ticket passes the recorder through two layers |
| Straight after `request` | It would sit beside the data of the run | It would shift the positions of existing arguments |
| Build the recorder inside the run factory from the request | Nothing to pass through | The caller that knows the ticket would no longer choose it |

**Trade-off:** two layers of passing for unchanged callers. A throttle that is given keeps its own recorder.

**Revisit when:** more run data has to travel the same way.

## <a id="d8"></a>📜 D8: Where the worker creates the recorder

**Chosen:** where it builds the retry, from `root / ".git"`, as the agent call does · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:199`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L199) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Create it in the method | The change stays in one method, and the constructor and attributes are unchanged | A test cannot substitute the recorder |
| Create it in `__init__` and keep it as an attribute | A test could read or replace it | It adds an attribute |
| Inject it from the worker's factory | A test could pass its own | It changes the factory and the constructor |

**Trade-off:** less to change, at the price of testing through the journal (see [D10](#d10)). Using `root / ".git"` rather than the common Git directory is right only while the root is the main checkout.

**Revisit when:** a run's root can be a linked worktree.

## <a id="d9"></a>📜 D9: How a duration is measured

**Chosen:** the difference of the injected clock's stamps, with the end never before the start · **Where:** [`src/hscaffold/module/ticket/done/check/gate/gate.py:194`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L194) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Difference of the stamps | Start, end and duration always agree, and a fixed clock makes tests exact | A clock change while a command runs makes the duration wrong |
| Monotonic time for the duration | Unaffected by clock changes, as the waits already are | The duration could disagree with the two stamps |

**Trade-off:** wall-clock accuracy for a consistent record. The class notes say a clock set back gives zero, never an error.

**Revisit when:** durations are used to hold a performance budget.

## <a id="d10"></a>📜 D10: How the worker's wait is tested

**Chosen:** hold the only slot, run the worker with `wait-limit-s` 1, and look for the `throttle-wait` event of K01 in the journal · **Where:** [`tests/module/ticket/run/worker/test_worker.py:378`](../../../tests/module/ticket/run/worker/test_worker.py#L378) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Check the effect | It covers worker, retry, run factory and throttle with real objects and no name the plan does not set | About one second of waiting, and it patches `HOME` to isolate the throttle folder |
| Replace or intercept the retry factory to inspect the recorder | Instant | It would not prove that the event is written |
| Expose the retry or recorder as a new attribute | Easy to inspect | The plan does not set that name |

**Trade-off:** a slower test for a proof of the whole chain.

**Revisit when:** the throttle takes an injected clock.

## <a id="d11"></a>📜 D11: How the READMEs of the module and engine folders are extended

**Chosen:** one new subsection with its own Mermaid diagram at the end of How it works, before Code graph · **Where:** [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md), [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Add a subsection | A smaller, safer diff in READMEs of 1,200 to 2,200 lines | The new text sits as a separate block |
| Rewrite each README from the template | One coherent text | A large diff to review |
| Edit the existing sections in place | Facts sit where readers look | Many scattered edits |

**Trade-off:** coherence for a small diff. The wave worker path is not yet described, as a follow-up in [EXPLAIN.md](EXPLAIN.md) says.

**Revisit when:** those READMEs are next rewritten.

## <a id="d12"></a>📜 D12: Whether the code graphs are redrawn

**Chosen:** leave the Code graph paragraphs and `.graphify/` folders as they are · **Where:** [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Do not draw | [TKT-29](../../harness/rules/tkt-29.md) has graphs drawn when a phase ends | They stay stale until then |
| Draw them now with `readmes.py graph` | Graphs match the code | It goes against that rule |

**Trade-off:** stale graphs until the end of the phase.

**Revisit when:** the phase ends.

## 🧐 Assumptions behind the choices

- `TaskWorker` builds its recorder from `root / ".git"`, as `AgentCall` does: K20's approved brief asks for this, and the root of `TaskWorker` is documented as the main checkout: supports [D8](#d8).
