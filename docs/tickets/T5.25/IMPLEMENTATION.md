# 🎫 T5.25: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A run with none of the new states prints T5.05's report unchanged, and its tests pass unchanged ([TICKET.md](TICKET.md) criterion 9, D47).
- Each value that cannot be read is `not known`, and nothing is guessed ([TICKET.md](TICKET.md) criterion 7, TKT-8).
- Each agent's instructions end with the turn limit of their setting, tied by a test ([TICKET.md](TICKET.md) criterion 8).
- One agent's failure marks that agent and never the run ([TICKET.md](TICKET.md) criterion 6).
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) is held by T5.31, so no configuration key or icon is added ([`docs/tickets/T5.25/PLAN.md:45`](../../../docs/tickets/T5.25/PLAN.md#L45), TKT-16).
- Layers only use the ones below ([`AGENT.md`](../../../AGENT.md), D54), and one class per file with at most five files a folder ([`AGENT.md`](../../../AGENT.md)).
- Tests set the clock and never sleep, to run on the three systems ([`docs/specs/05-non-functional/platforms.md`](../../../docs/specs/05-non-functional/platforms.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where each step's provider, model, reasoning and turns are written | A `## Steps` section | Columns in the Timings table | Two tables keyed by call id |
| [📜 D2](#d2) | How the report gets the evidence of each agent | Models and an optional method | An abstract method | A forgetful source shows nothing new |
| [📜 D3](#d3) | Where the states are worked out | A judge in the engine | The source sets the state | One more class |
| [📜 D4](#d4) | Which state wins when several apply | Failed, capped, deadlocked, stopped, silent | Stopped first | One state per line |
| [📜 D5](#d5) | Where an agent's turn limit comes from and how it reaches its instructions | Catalogue and optional argument | A configuration key | Callers must pass it |
| [📜 D6](#d6) | Which callers pass the limit and record a step | `TaskWorker` only | Every caller | Other agent runs leave no step |
| [📜 D7](#d7) | What to record as turns | `not known` | Read them per adapter | No turns yet |
| [📜 D8](#d8) | What counts as a deadlock | Mutual reachability | Direct pairs only | No single cycle shown |
| [📜 D9](#d9) | Where the silence limit lives | A `ClassVar` of 300 s | An [`app.yaml`](../../../src/hscaffold/conf/app.yaml) key | Not configurable |
| [📜 D10](#d10) | How the new states are drawn | Existing line kinds | New kinds and icons | Badge words differ from states |
| [📜 D11](#d11) | How the evidence models name their keys | snake_case keys | Kebab-case aliases | A later change |
| [📜 D12](#d12) | How to bring the Specifications section of the progress record up to date | The sync command | A hand edit | Relies on the tool |

## <a id="d1"></a>📜 D1: Where each step's provider, model, reasoning and turns are written

**Chosen:** a `## Steps` section of the ticket's progress file, written by `TicketSteps` · **Where:** [`src/hscaffold/module/ticket/timing/step/step.py:248-278`](../../../src/hscaffold/module/ticket/timing/step/step.py#L248-L278) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A new `## Steps` section | T5.12's Timings table, its pinned format and its tests stay unchanged (D47, REQ-T06-18 criterion 5); a call id is never written twice. | A second table keyed by the same call id, and a second class that rewrites the same file. |
| New columns in T5.12's Timings table | One row per call, with no join on the call id. | Changes a pinned format and its tests, against D47 and REQ-T06-18 criterion 5 on runs recorded before. |

**Trade-off:** a reader joins the two tables on the call id, in exchange for leaving recorded runs as they are.

**Revisit when:** the efficiency reports of T5.12 need both in one row, and the format may change.

## <a id="d2"></a>📜 D2: How the report gets the evidence of each agent

**Chosen:** two new models read through a non-abstract `ProgressSource.evidence()` that returns `None` · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/source/source.py:30-39`](../../../src/hscaffold/engine/orchestrator/run/progress/source/source.py#L30-L39) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate evidence models and an optional method | T5.05's stand-in source and report stay unchanged (D47); the snapshot keeps its shape but for `stopped`. | A source that forgets to override it silently shows no new state. No concrete source in the repository fills it yet. |
| An abstract `evidence()` | Every source would have to answer. | The existing stand-in of T5.05 would have to change, against criterion 9's unchanged tests. |
| Evidence fields on each line of the snapshot | One object to read and no matching by task id. | Mixes what is shown with what it is judged from, and changes the line model that T5.05's tests use. |

**Trade-off:** the compiler does not force a new source to give evidence.

**Revisit when:** the journal reader is written and `ProgressSource` has a real implementation.

## <a id="d3"></a>📜 D3: Where the states are worked out

**Chosen:** a new `AgentStateJudge` in the engine, between the source and the printer · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/state/state.py:188-210`](../../../src/hscaffold/engine/orchestrator/run/progress/state/state.py#L188-L210) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A judge with an injected clock | The states are tested with a fixed time and no sleep (NFR-PLAT-01); the source only reports facts and the printer only draws. | One more class, and `stopped` is set from the evidence alone (see the follow-ups). |
| The source sets each line's state itself | The state field already exists on the line. | Every source would repeat the rules and the order of the states. |
| The printer decides while drawing | No copy of the snapshot. | Puts run logic in the terminal layer of `core`, which is below `engine` (D54). |

**Trade-off:** a second pass over the lines of every report, which costs no model call.

**Revisit when:** another reader than the printer needs different rules.

## <a id="d4"></a>📜 D4: Which state wins when several apply

**Chosen:** failed, capped, deadlocked, stopped, then live or silent; only a running line can be stopped or silent · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/state/state.py:170-186`](../../../src/hscaffold/engine/orchestrator/run/progress/state/state.py#L170-L186) · **Source:** plan (interface of K09)

| Option | For | Against |
| --- | --- | --- |
| ✅ Agent evidence first, then the run's liveness | A failed or capped agent stays visible as such in a stopped run; a waiting agent is never called silent. | In a stopped run, a deadlocked or capped line does not say `stopped`: only the header does. |
| Stopped first for every line | One glance shows that nothing runs. | Hides why an agent ended, which REQ-T06-13 asks to tell apart. |

**Trade-off:** one state per line, so the less specific fact is dropped from the line.

**Revisit when:** the person wants both facts on one line.

## <a id="d5"></a>📜 D5: Where an agent's turn limit comes from and how it reaches its instructions

**Chosen:** the `turn-limit` of the catalogue entry of the tier's model, passed as an optional `max_turns` to the request builder · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:93-133`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L93-L133) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue lookup and optional argument | One setting per model (T5.16); existing callers get the same request (D47); the test ties the rendered line to `AgentRequest.max_turns`. | Every packaged entry is `not-known` today, so no live prompt has a limit yet; each caller must ask for the limit itself. |
| A new limit key in the configuration | The person could set it without editing a catalogue. | A second source for the same figure, and [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) is held by T5.31. |
| The builder looks the limit up itself | No caller could forget it. | `build` would need the adapter, and every existing caller would change. |

**Trade-off:** a caller that does not pass the limit runs without one.

**Revisit when:** a catalogue entry gets a real limit: the other callers must be wired first.

## <a id="d6"></a>📜 D6: Which callers pass the limit and record a step

**Chosen:** `TaskWorker` only · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:165-169`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L165-L169) · **Source:** plan, and a review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ The task worker only | Stays inside the approved plan's files; with no packaged limit, nothing visible differs for the other callers. | The ticket agent, the integrator, spec generation and the efficiency writer record no step, so REQ-T06-18's measure of zero steps without a provider and model is not met for them. |
| Wire every caller of the builder | Meets the measure for every agent run. | Touches five more modules and their tests, outside the approved plan. |

**Trade-off:** the records cover the task workers only.

**Revisit when:** before the first turn limit that is not `not-known` ships (see the follow-ups).

## <a id="d7"></a>📜 D7: What to record as turns

**Chosen:** `None`, written `not known` · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:228`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L228) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Record `not known` | Never guessed (TKT-8, REQ-T06-18 criterion 1); no adapter change. | No turns are recorded, and no live line can show capped from them. |
| Read the turns in each adapter now | The column and the capped state would carry data. | `AgentOutput` has no turns field, so every adapter and its model would change, outside this ticket. |

**Trade-off:** the turns column is empty until the adapters report them.

**Revisit when:** an adapter can read the turns of its tool.

## <a id="d8"></a>📜 D8: What counts as a deadlock

**Chosen:** tasks that each wait on the other, directly or through other tasks · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py:51-71`](../../../src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py#L51-L71) · **Source:** plan (interface of K02 and K09)

| Option | For | Against |
| --- | --- | --- |
| ✅ Mutual reachability | Catches cycles of any length and gives each task its sorted partners; needs no graph library. | One walk per task, and cycles that share a task are reported as one group. |
| Only two tasks that block each other directly | A simpler check. | Misses a cycle of three, which criterion 4 (tasks that block each other) covers. |

**Trade-off:** a group of tasks does not show which edge closes the cycle.

**Revisit when:** a run has so many tasks that one walk per task costs too much (no measurement was made).

## <a id="d9"></a>📜 D9: Where the silence limit lives

**Chosen:** the `ClassVar` `SILENT_AFTER_S = 300` with a constructor override · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/state/state.py:34`](../../../src/hscaffold/engine/orchestrator/run/progress/state/state.py#L34) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A class constant | Needs no change to [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), held by T5.31; 300 seconds fits the S-F5-01 mock-up, which shows 6 minutes of silence. | The person cannot change it without code, and [`AGENT.md`](../../../AGENT.md) prefers data in YAML. |
| The key `orchestrator.silent-after-s` | The name REQ-T06-13 proposes, with its default written out. | The key is Proposed and the file is held by another ticket (TKT-16). |

**Trade-off:** a value that is not configurable.

**Revisit when:** the owner confirms the key and T5.31 has released the file.

## <a id="d10"></a>📜 D10: How the new states are drawn

**Chosen:** reuse the theme's line kinds · **Where:** [`src/hscaffold/core/terminal/progress/report.py:43-51`](../../../src/hscaffold/core/terminal/progress/report.py#L43-L51) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing kinds | No change to the icon catalogue in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml); the doing text carries the state's word, so colour is never the only signal (S-F5-01). | A capped line shows the badge word `refused`, a silent one `warning` and a stopped one `skipped`; deadlocked and failed share a badge. |
| One new line kind and icon per state | Each badge would name its state. | Needs the catalogue file that T5.31 holds. |

**Trade-off:** badge words that do not match the state's name.

**Revisit when:** T5.31 releases the catalogue.

## <a id="d11"></a>📜 D11: How the evidence models name their keys

**Chosen:** snake_case field names with no alias · **Where:** [`src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py:37-46`](../../../src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py#L37-L46) · **Source:** read from the diff, and a review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain snake_case | They are built in memory only, like `RunSnapshot`. | Differs from `AgentStep` and `AgentCall`, and D38 asks kebab-case for keys of files the engine reads. |
| A kebab-case alias generator | Ready for a journal reader. | Nothing reads them from a file yet. |

**Trade-off:** an alias to add later.

**Revisit when:** T5.07's journal reader fills them from a file.

## <a id="d12"></a>📜 D12: How to bring the Specifications section of the progress record up to date

**Chosen:** run the ticket's sync command · **Where:** [`docs/tickets/T5.25/PROGRESS.md:6-20`](../../../docs/tickets/T5.25/PROGRESS.md#L6-L20) · **Source:** worker of the fix task of the progress record

| Option | For | Against |
| --- | --- | --- |
| ✅ [`ticket_refs.py`](../../../.claude/scripts/tickets/ticket_refs.py) `sync` | The section stays generated from [TICKET.md](TICKET.md), as the rule requires. It found nothing to change. | Relies on the tool's output. |
| Hand-edit the section's links | Direct. | The rule wants that section generated. |

**Trade-off:** trust in the tool's output.

**Revisit when:** the sync command writes a section that the check refuses.

## 🧐 Assumptions behind the choices

- Steps go in a new `## Steps` section and T5.12's Timings table is left alone: supports [D1](#d1).
- `ProgressSource.evidence()` returns `None` by default, so T5.05's report is unchanged: supports [D2](#d2).
- The turn limit is the catalogue's `turn-limit` for the tier's model, and every packaged entry is `not-known`: supports [D5](#d5) and [D6](#d6).
- Turns are recorded as `not known` because no adapter reports them yet: supports [D7](#d7).
- The silence limit is a class constant of 300 seconds, and the owner confirms the value: supports [D9](#d9).
- The new states reuse the theme's line kinds and each line's text carries the state's word: supports [D10](#d10).
- Running [`ticket_refs.py`](../../../.claude/scripts/tickets/ticket_refs.py) `sync` rather than editing by hand, and the file already matching: supports [D12](#d12).
