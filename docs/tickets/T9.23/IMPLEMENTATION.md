# 🎫 T9.23: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The four classes keep only a brief, an answer model and an error decorator, with no request, run, retry loop or direct catch of `SEAgentRunError` ([acceptance criterion 1](TICKET.md), [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- No tier, tool or time limit is named by these classes ([REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
- Read-only agents run in a throwaway worktree, the integrator in the main checkout without committing ([REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), [BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).
- Messages and exit codes stay as before ([acceptance criterion 3](TICKET.md)).
- Callers outside the roadmap row's areas keep their constructor positions, so new parameters are optional ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Keep the ticket module's agents read-only, although the explainer's kind is `editing` | A request builder of the module that turns every editing kind read-only | Route the explainer with its `editing` catalogue entry | A second catalogue view; the explainer keeps its catalogue time limit of 3600 s |
| [📜 D2](#d2) | How the integrator is asked | A direct one-shot call in the main checkout | Route it through `TicketAgent.ask` with a builder | Two call sites in the ticket module |
| [📜 D3](#d3) | What the integrator and the analyst answer | A Pydantic answer model for each | No structured answer, read status and text as before | A plain-text answer is now refused |
| [📜 D4](#d4) | Who retries, and how often | The call's policy `agent.default` | The classes' own loops | The reviewer's message repeats a number held elsewhere; the integrator may be asked twice |
| [📜 D5](#d5) | How earlier messages are kept | Guards plus a small `except` that reads `__cause__` | A guard subclass or cause formatter | Logic beyond the decorator |
| [📜 D6](#d6) | How the ticket's cost is shown | An optional `cost`, `None` when any call has none | Sum the known costs only | One unpriced call hides the whole cost |
| [📜 D7](#d7) | How journal calls join [`PROGRESS.md`](PROGRESS.md) figures | Count them as distinct, once per `call` id | Match them with the [`PROGRESS.md`](PROGRESS.md) calls | A call written in both places would count twice |
| [📜 D8](#d8) | Where the routing for a given adapter lives | `TicketAgent.routing_for`, reused by the two others | A shared helper or `AgentRouting` | The integrator and report build a `TicketAgent` for one method |

## <a id="d1"></a>📜 D1: How the module's agents stay read-only

**Chosen:** `TicketRequestBuilder`, which gives every editing kind the read-only tools · **Where:** [`src/hscaffold/module/ticket/agent/request/request.py:41-62`](../../../src/hscaffold/module/ticket/agent/request/request.py#L41-L62) · **Source:** plan (K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Builder of the module | Meets D47 for the explainer; leaves `conf/app.yaml`, outside the ticket's areas, unchanged; `OneShotAgent` then makes a throwaway worktree by itself | The catalogue has a second view; tools of a ticket call no longer read from `app.yaml` alone |
| Run the explainer with its catalogue entry | One source for tools | The explainer would be able to change files, which it cannot today (D47) |
| Change the explainer's entry in `app.yaml` | One source for tools | Outside the areas of the roadmap row, as TICKET.md records; the kind is also named by the pipeline steps |

**Trade-off:** a module-level override is the price of not touching the catalogue. The time limit comes from the catalogue entry, so the explainer's limit goes from the earlier 1800 s of `TicketAgent` to 3600 s ([`src/hscaffold/conf/app.yaml:7478`](../../../src/hscaffold/conf/app.yaml#L7478)).

**Revisit when:** a ticket may edit `conf/app.yaml` and can make the explainer's entry read-only there, which would remove the builder.

## <a id="d2"></a>📜 D2: How the integrator is asked

**Chosen:** a direct `OneShotAgentFactory` call with the shipped `editing` entry, in the main checkout · **Where:** [`src/hscaffold/module/ticket/run/integration/integration.py:296-323`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L296-L323) · **Source:** worker decision K17 and plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct call | BR-F5-04 and REQ-T06-23 want the integrator to edit the main checkout; no builder to undo | A second place in the module builds a one-shot call |
| Route it through `TicketAgent.ask` with a builder | One call path in the module | `ask` is read-only by construction and takes a template file, while the integrator's brief comes from `WorkerPrompt`; it would need another builder and another parameter |
| Keep it in the README's list of `TicketAgent.ask` kinds and add a caveat on each step | One list to read | The README would not match the code (the alternative K17 rejected) |

**Trade-off:** the README describes two paths. A code change that routes the integrator through `TicketAgent` would need it rewritten.

**Revisit when:** a later ticket unifies the editing calls, or the T9.28 `agent-run-path` rule asks for one path.

## <a id="d3"></a>📜 D3: What the integrator and the analyst answer

**Chosen:** `IntegratorAnswer` and `EfficiencyAnalystAnswer` · **Where:** [`src/hscaffold/model/module/ticket/run/integrator/integrator.py:17-42`](../../../src/hscaffold/model/module/ticket/run/integrator/integrator.py#L17-L42), [`src/hscaffold/model/module/rule/efficiency/analyst/analyst.py:10-42`](../../../src/hscaffold/model/module/rule/efficiency/analyst/analyst.py#L10-L42) · **Source:** plan (K09, K10)

| Option | For | Against |
| --- | --- | --- |
| ✅ An answer model each | The one-shot call needs a structured answer (REQ-T06-20 criterion 3); every integrator key is optional, so `{"status": "done"}` alone is accepted | Both refuse unknown keys, and a run that is done with no structured result is not done |
| Keep reading status and text | Accepts what was accepted before | The one-shot call has no such mode |

**Trade-off:** an integrator or analyst answering in plain text was accepted before (when done, and for the analyst non-empty) and is now refused ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:426-429`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L426-L429)). `ANSWER_LINE` ([`src/hscaffold/module/rule/efficiency/writing/writing.py:58-60`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L58-L60)) asks the analyst for the JSON object. TICKET.md states that what each command accepts or refuses stays as before; this is where the two differ.

**Revisit when:** real tool runs show plain-text answers being refused.

## <a id="d4"></a>📜 D4: Who retries, and how often

**Chosen:** the call's default policy `agent.default`, two attempts · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:487-494`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L487-L494), [`src/hscaffold/conf/app.yaml:8477-8479`](../../../src/hscaffold/conf/app.yaml#L8477-L8479) · **Source:** plan (K13, K14), REQ-T06-20

| Option | For | Against |
| --- | --- | --- |
| ✅ The call's policy | One place for retries; the reviewer's loop is gone; the classes keep no loop, as acceptance criterion 1 asks | `ReviewAgent.ATTEMPTS_MAX` still repeats the number for its message |
| Keep the reviewer's own loop | The message and the count sit together | Acceptance criterion 1 forbids a retry loop in these classes |
| A policy of one attempt for the integrator | No second run on a checkout the first may have edited | Not what REQ-T06-20 and the plan take as the default |

**Trade-off:** the integrator, asked once before, may now be asked twice in the main checkout after a run not done or a refused answer. The HEAD check still covers both attempts ([`src/hscaffold/module/ticket/run/integration/integration.py:347-351`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L347-L351)). Whether edits left by a first attempt harm the second is an open point: nothing in the diff undoes them.

**Revisit when:** the `agent.default` policy changes (the reviewer's message then goes stale), or a retried integrator leaves a bad checkout.

## <a id="d5"></a>📜 D5: How earlier messages are kept

**Chosen:** `AsyncCallGuard` for the mapping, plus an `except` that rebuilds the message from `__cause__` · **Where:** [`src/hscaffold/module/ticket/agent/agent.py:239-248`](../../../src/hscaffold/module/ticket/agent/agent.py#L239-L248), [`src/hscaffold/module/rule/efficiency/writing/writing.py:238-245`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L238-L245) · **Source:** read from the diff, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Guards and a small `except` | Acceptance criterion 3 asks for the same messages; `AsyncCallGuard` takes a fixed cause and action or the caught ones | Logic beyond the decorator in two classes |
| A guard subclass or cause formatter | The classes would hold the decorator only | Changes `core/call/guard`, which the reviewer names as a follow-up, not a task of this ticket |
| One fixed message | No extra code | Loses the field and the model's cause, against criterion 3 |

**Trade-off:** a few lines of error handling stay in the classes.

**Revisit when:** T9.28 writes the `agent-run-path` rule, or a third class needs the same rebuild.

## <a id="d6"></a>📜 D6: How the ticket's cost is shown

**Chosen:** `cost: Optional[float]`, `None` when one call has no cost or there is no journal call · **Where:** [`src/hscaffold/module/rule/efficiency/fact/fact.py:217-218`](../../../src/hscaffold/module/rule/efficiency/fact/fact.py#L217-L218), [`src/hscaffold/model/module/rule/efficiency/ticket/ticket.py:245-265`](../../../src/hscaffold/model/module/rule/efficiency/ticket/ticket.py#L245-L265) · **Source:** plan (K11, K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Unknown when any call is unknown | TKT-8: no figure is guessed; same rule as the tokens | One call without a price hides the cost of all |
| Sum the known costs | A figure is always shown | It understates the cost without saying so |

**Trade-off:** less often a figure, never a wrong one. [`PROGRESS.md`](PROGRESS.md) calls carry no cost, so the figure covers the one-off calls only.

**Revisit when:** calls of [`PROGRESS.md`](PROGRESS.md) record a cost, or a partial figure with a count of unpriced calls is wanted.

## <a id="d7"></a>📜 D7: How journal calls join the [`PROGRESS.md`](PROGRESS.md) figures

**Chosen:** add them, each `call` id once, as distinct from the [`PROGRESS.md`](PROGRESS.md) calls · **Where:** [`src/hscaffold/module/rule/efficiency/fact/fact.py:186-191`](../../../src/hscaffold/module/rule/efficiency/fact/fact.py#L186-L191), [`src/hscaffold/module/rule/efficiency/fact/fact.py:209-216`](../../../src/hscaffold/module/rule/efficiency/fact/fact.py#L209-L216) · **Source:** plan (K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Count as distinct | The ids of the two sources cannot be matched, as the plan records; acceptance criterion 6 asks each call once | A call recorded in both places would count twice |
| Match the two sources | No double count | No common id exists to match on |

**Trade-off:** duration is rounded down to whole seconds per journal call. A journal that cannot be read raises `SECallJournalUnreadable` and is not skipped (NFR-REL-07).

**Revisit when:** both records carry the same call id.

## <a id="d8"></a>📜 D8: Where the routing for a given adapter lives

**Chosen:** `TicketAgent.routing_for`, built by the integration and the report writing · **Where:** [`src/hscaffold/module/ticket/agent/agent.py:176-193`](../../../src/hscaffold/module/ticket/agent/agent.py#L176-L193), [`src/hscaffold/module/ticket/run/integration/integration.py:317`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L317), [`src/hscaffold/module/rule/efficiency/writing/writing.py:154`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L154) · **Source:** plan (K12), review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ A public method of `TicketAgent` | Written once (D36 asks similar logic to be written once) | The two other classes build a `TicketAgent` with its lookup and builder only for this |
| A shared helper, or a method of `AgentRouting` | No tie to the read-only ticket agent | `AgentRouting` is engine code outside the ticket's areas |

**Trade-off:** a small odd dependency instead of a change to the engine.

**Revisit when:** a fourth caller needs the routing, or the engine's routing is next changed.

## 🧐 Assumptions behind the choices

None. The reviewer listed no accepted assumption; the choices above rest on those recorded in [TICKET.md](TICKET.md) and [PLAN.md](PLAN.md).
