# 🎫 T9.19: The one-shot agent call, with its credit, journal and cost

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [🔌 I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
- [📌 REQ-T06-28](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)
- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T06-16: Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
- [📌 REQ-T01-09: Errors and retries through ParamSpec decorators of core](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)
- [📌 REQ-T06-09: One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📌 REQ-T06-07: Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [Architecture](../../technical/architecture.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.19 builds the one-off agent call: `OneShotAgent[AnswerT]`, an `AsyncRunnable`, and its factory, in `engine/orchestrator/run/agent/call/`. It runs one agent of a kind through its routed adapter. It takes a credit share and a throttle slot, retries through `AsyncCallGuard` by the `agent.default` policy, and validates the structured result as the answer model. A read-only kind works in a throwaway worktree and a kind with no tools in an empty folder (T9.18), and a write there refuses the answer. Every call adds one line to `.git/hscaffold/calls.jsonl`, or to `~/.hscaffold/calls/<digest>.jsonl` when the project has no `.git` folder, with its tokens per model and its cost, or `not-known`.

The plan has 19 tasks in six waves:
- **Wave 1:** eight test-writers, one per behaviour: the request and output fields, the `CallRecord` and `CallUsage` models, `orchestrator.credit`, the two new errors, the calls journal, the usage meter, the call's answer, retry, record and scratch, and the call's limits with the factory.
- **Waves 2 to 5:** the implementers. First, side by side, the model fields `agent_kind`, `rate_limited` and `cost_usd`, the journal models, `OrchestratorConfig.credit`, `SEAgentAnswerInvalid` and `SEAgentNotDone`, and the `agent.default` retry entry. Then `CallJournal` and `CallUsageMeter`, then `OneShotAgent`, then its factory.
- **Wave 6:** two doc-writers update the four READMEs that are not containers above the changed files.

The start rule makes this ticket wait for T9.54. Every engine change sits under `src/hscaffold/engine/orchestrator/README.md`, which T9.54 holds and TKT-29 makes this ticket update. Since the ticket waits anyway, it also takes the other held files it needs: `OrchestratorConfig` and its exceptions and tests, two more READMEs, and `conf/app.yaml` with `conf/README.md`, which T9.39 also holds. No shared lock file or manifest is touched. No new file goes into `tests/engine/orchestrator/run/agent/`, which already holds five Python files.

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-22, REQ-T06-23 and REQ-T06-28 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names, keys, paths and defaults marked (Proposed) are taken as written.
- REQ-T06-22 lists no criterion for the throttle slot, though its title and the roadmap row name it: criterion 7 above takes it from REQ-T06-28, with that page's settings, wait limit and behaviour with no `orchestrator.throttle`. Where the warning of its criterion 7 is written for a one-off call is not stated: the call logs it and adds no field to the journal line.
- The retry entry `agent.default` of `conf/app.yaml` retries an unreadable answer only today; adding `SEAgentAnswerInvalid` and `SEAgentNotDone` to it needs `src/hscaffold/conf/app.yaml`, which the roadmap row's areas do not list: the plan changes only that entry there.
- The roadmap places the call in `engine/orchestrator/run/agent/call/`, under the `run/agent/` folder REQ-T06-20 names.
- The agent kind on the request may need `engine/orchestrator/run/agent/request.py`, which the areas do not list: the most conservative option is to set it from the call and change that file only if it cannot be done otherwise.
- The rate-limit field on the output is added here with a default that means not marked; T9.20 makes the adapters mark it, so the tests use a stand-in output.
- Limits on tokens or money a call may spend are open ([Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md)): no limit is applied.
- The relayed user message ("Yes") was addressed to the coordinator. It answers whether to claim, plan, approve and start eight tickets, and asks nothing of this planner, so nothing in this plan follows from it (TKT-19).
- Held files, the conflict between my instructions: every engine change of this ticket sits under `src/hscaffold/engine/orchestrator/README.md`. That README belongs to no container and is held by T9.54, and TKT-29 and check_plan require this ticket to own it. That contradicts the planner rule never to give a held file, and no plan can satisfy both. So T9.19 must wait for T9.54 in any case. Since it waits anyway, the plan also takes the other T9.54 files it needs: `model/core/config/orchestrator/config.py`, its exceptions and test for `orchestrator.credit`, `model/core/config/README.md` and `model/engine/orchestrator/run/journal/README.md`. It also takes `conf/app.yaml` and `conf/README.md`, held by T9.39 as well, for the `agent.default` entry the ticket's own assumption names. The start rule starts T9.19 once T9.54 and T9.39 are merged.
- `orchestrator.credit` holds a `CreditPolicy` (budgets per provider), read into `OrchestratorConfig` as REQ-T06-22 criterion 1 proposes. Without it, `HarnessConfigFile` would refuse a `harness.yaml` that holds the key, because the section forbids extra keys.
- `OneShotAgent` takes `project` (the project root) besides I-T06-01's kind, task, brief, answer and config. It also takes optional `ticket` and `command` for the journal line. `routing`, `requests`, `throttle`, `credit` and `journal` can be injected for tests' stand-ins, never a tier, a tool or an adapter of the caller's own. `folder` is the caller's folder for an editing kind, and the folder of the project mapped into the worktree for a read-only kind.
- The rate-limit field on `AgentOutput` is `rate_limited: bool = False`, with no delay. The call reports the hold with no delay, so the credit check's own back-off applies. T9.20 makes the adapters mark it.
- The tool-reported cost is a new `AgentOutput.cost_usd: Optional[float] = None`. No adapter fills it yet, so the catalogue price, or not known, is used until one does.
- `AgentOutput.tokens` gives one count per model, with no split between input and output. So the catalogue price applies only when a model's input and output prices are both known and equal. Otherwise the cost is not known, never an estimate.
- Tokens are summed over the attempts whose output reports them. An attempt that ended with no output (a timeout, a missing tool) adds none, since nothing reported its tokens.
- The structured result is validated as the answer model without the `status` key that `AgentRun` reads, unless the answer model has a field of that name. Answer models forbid extra keys.
- A run marked `rate_limited` raises `SEAgentNotDone` after reporting the hold, so the policy retries it and the retry waits for the hold in the credit check (REQ-T06-22 criterion 3).
- The journal line is written in `close()`, which `execute()` runs before any error leaves it. A call whose `initialize` failed writes `attempts: 0`. A cancelled call writes `status: failed` with `error: CancelledError`. A journal that cannot be written is logged at WARNING and does not change the call's outcome, so the failure is not silent (NFR-REL-07).
- The record's status is `refused` for `SEAgentAnswerInvalid` and `SEAgentWriteRefused`, `done` when an answer is set, and `failed` otherwise. `waited-s` counts only the wait for the credit share, as REQ-T06-22 says (for credit).
- The journal goes to `<project>/.git/hscaffold/calls.jsonl` only when `.git` is a folder. A linked worktree's `.git` file, or no `.git`, sends the line to `~/.hscaffold/calls/<sha256 of the resolved project path>.jsonl`.
- The calls journal models sit in the roadmap's area `model/engine/orchestrator/run/journal/call/`, and `CallUsage` beside them in `usage/`. The engine writer sits in `engine/orchestrator/run/journal/call/`, and the call, its factory and its usage meter in `engine/orchestrator/run/agent/call/`.
- `agent_kind` is set on the built request with `model_copy`, so `engine/orchestrator/run/agent/request.py`, outside the areas, is not changed (the ticket's own assumption).
- No limit is put on the tokens or money a call may spend, since Q11 is open.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 5 of 5 |
| 3 | [K14](#k14), [K15](#k15), [K19](#k19) | 3 of 3 |
| 4 | [K16](#k16) | 1 of 1 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: agent_kind on the request, rate_limited and cost_usd on the output | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: CallRecord, CallStatus and CallUsage models of the calls journal | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests: orchestrator.credit read into the orchestrator section | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests: SEAgentAnswerInvalid and SEAgentNotDone in the SEAgentRunError family | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: CallJournal, the locked JSON-lines journal of the calls | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests: CallUsageMeter, the tokens and cost of a call | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests: OneShotAgent answer, request, retry, record and throwaway worktree | 🧪 test-writer | none | [K13](#k13), [K16](#k16) |
| 1 | [K08](#k08) Tests: OneShotAgent throttle slot, credit share, rate limit, two processes, and its factory | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 2 | [K09](#k09) Model: agent_kind on AgentRequest, rate_limited and cost_usd on AgentOutput | 🐍 implementer | [K01](#k01) | [K15](#k15), [K16](#k16) |
| 2 | [K10](#k10) Model: CallRecord, CallStatus and CallUsage of the calls journal | 🐍 implementer | [K02](#k02) | [K14](#k14), [K15](#k15), [K19](#k19), [K16](#k16) |
| 2 | [K11](#k11) Model: orchestrator.credit in OrchestratorConfig | 🐍 implementer | [K03](#k03) | [K19](#k19), [K16](#k16) |
| 2 | [K12](#k12) Engine: SEAgentAnswerInvalid and SEAgentNotDone | 🐍 implementer | [K04](#k04) | [K16](#k16), [K18](#k18) |
| 2 | [K13](#k13) Configuration: agent.default retries a refused answer and a run not done | 🐍 implementer | [K07](#k07) | [K19](#k19), [K16](#k16) |
| 3 | [K14](#k14) Engine: CallJournal, the locked journal of the calls | 🐍 implementer | [K05](#k05), [K10](#k10) | [K16](#k16), [K18](#k18) |
| 3 | [K15](#k15) Engine: CallUsageMeter, the tokens and cost of a call | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10) | [K16](#k16), [K18](#k18) |
| 3 | [K19](#k19) READMEs: calls journal models, orchestrator.credit and the agent.default retry entry | 📝 doc-writer | [K10](#k10), [K11](#k11), [K13](#k13) | none |
| 4 | [K16](#k16) Engine: OneShotAgent[AnswerT], the one-off agent call | 🐍 implementer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |
| 5 | [K17](#k17) Engine: OneShotAgentFactory | 🐍 implementer | [K08](#k08), [K16](#k16) | [K18](#k18) |
| 6 | [K18](#k18) README: the one-off agent call in the orchestrator's README | 📝 doc-writer | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: agent_kind on the request, rate_limited and cost_usd on the output"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: CallRecord, CallStatus and CallUsage models of the calls journal"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: orchestrator.credit read into the orchestrator section"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: SEAgentAnswerInvalid and SEAgentNotDone in the SEAgentRunError family"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: CallJournal, the locked JSON-lines journal of the calls"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: CallUsageMeter, the tokens and cost of a call"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: OneShotAgent answer, request, retry, record and throwaway worktree"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: OneShotAgent throttle slot, credit share, rate limit, two processes, and its factory"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Model: agent_kind on AgentRequest, rate_limited and cost_usd on AgentOutput"]:::implementer
    K10["K10 · 🐍 implementer<br/>Model: CallRecord, CallStatus and CallUsage of the calls journal"]:::implementer
    K11["K11 · 🐍 implementer<br/>Model: orchestrator.credit in OrchestratorConfig"]:::implementer
    K12["K12 · 🐍 implementer<br/>Engine: SEAgentAnswerInvalid and SEAgentNotDone"]:::implementer
    K13["K13 · 🐍 implementer<br/>Configuration: agent.default retries a refused answer and a run not done"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Engine: CallJournal, the locked journal of the calls"]:::implementer
    K15["K15 · 🐍 implementer<br/>Engine: CallUsageMeter, the tokens and cost of a call"]:::implementer
    K19["K19 · 📝 doc-writer<br/>READMEs: calls journal models, orchestrator.credit and the agent.default retry entry"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Engine: OneShotAgent[AnswerT], the one-off agent call"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Engine: OneShotAgentFactory"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README: the one-off agent call in the orchestrator's README"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K04 --> K12
  K07 --> K13
  K05 --> K14
  K10 --> K14
  K06 --> K15
  K09 --> K15
  K10 --> K15
  K10 --> K19
  K11 --> K19
  K13 --> K19
  K07 --> K16
  K08 --> K16
  K09 --> K16
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K08 --> K17
  K16 --> K17
  K12 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: agent_kind on the request, rate_limited and cost_usd on the output

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/run/request/test_request.py`
- `tests/model/extension/adapter/ai/run/output/test_output.py`

**Done when:** `uv run ruff check tests/model/extension/adapter/ai/run` passes. The new tests fail only because the fields and exceptions are missing. Once K09 lands, `uv run pytest tests/model/extension/adapter/ai/run -n 2` passes.

**Brief:**

Write the tests, before the code, of two new model fields of the agent run contract.

What to test:
- `AgentRequest.agent_kind` is the agent kind the run is for. It is `None` by default, accepts an `AgentKind` or its string value, and refuses a `bool`, an unknown string or another type with `SEAgentRequestInvalidAgentKind`. See I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) and REQ-T06-20 criterion 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- `AgentOutput.rate_limited` marks a rate-limit answer. It is `False` by default and when `None`, and refuses anything but a bool. See REQ-T06-22 criterion 3 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- `AgentOutput.cost_usd` is the cost the tool reports. It is `None` by default, accepts an int or float of at least 0 as a float, and refuses a bool, a negative number or a string. See REQ-T06-22 criterion 7.

How to write them:
- Extend the existing `TestAgentRequest` and `TestAgentOutput` classes. Keep the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) covering the new fields, and add cases with `pytest.mark.parametrize`.
- Assert the specific exception. Use no mocks.
- Follow AGENT.md, Tests. The layout is in [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra="forbid"`, `frozen=True`):
- New field `agent_kind: Optional[AgentKind] = Field(default=None, description="The agent kind the run is for, or None when not named.")`, placed after `task_id`.
- Validator `@field_validator("agent_kind", mode="before") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.
- Every other field is unchanged.

Module `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:
- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`

Module `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra="forbid"`, `frozen=True`):
- `COST_USD_MIN: ClassVar[float] = 0.0`.
- New field `rate_limited: bool = Field(default=False, description="Whether the tool ended on a rate-limit answer.")`.
- New field `cost_usd: Optional[float] = Field(default=None, description="The cost the tool reported, in US dollars, or None when not known.")`.
- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode="before"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.
- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode="before"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.
- `text`, `result` and `tokens` are unchanged.

Module `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:
- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.
- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.

### <a id="k02"></a>K02: Tests: CallRecord, CallStatus and CallUsage models of the calls journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/call/test_call.py`
- `tests/model/engine/orchestrator/run/journal/call/test_enums.py`
- `tests/model/engine/orchestrator/run/journal/call/usage/test_usage.py`

**Done when:** `uv run ruff check tests/model/engine/orchestrator/run/journal/call` passes. Once K10 lands, `uv run pytest tests/model/engine/orchestrator/run/journal/call -n 2` passes.

**Brief:**

Write the tests, before the code, of the models of the journal of the one-off calls.

The specifications:
- REQ-T06-22 criteria 5, 7 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).

What to test:
- `test_call.py`, `TestCallRecord`:
  - The six model tests.
  - Every key of the line in kebab-case (`waited-s`), and the exact key set: `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited-s`, `status`, `error`, `tokens`, `cost`.
  - `not-known` written for `None` tokens and cost, and read back as `None`.
  - A naive datetime refused, and an aware one turned to UTC.
  - `ended` before `started` refused with `SECallRecordEndedBeforeStarted`.
  - `error` holding anything but a type name refused.
  - `line()` giving one line with no line feed, which `model_validate_json` reads back equal.
  - Each field's exception asserted by type.
- `test_enums.py`, `TestEnums`: the values of `CallStatus`.
- `usage/test_usage.py`, `TestCallUsage`: the six model tests, and the refusals of tokens and cost.

Follow AGENT.md, Tests (one `Test<Subject>` class per file, no mocks, parametrize), and [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:
- `@unique class CallStatus(StrEnum)` with `DONE = "done"`, `FAILED = "failed"`, `REFUSED = "refused"`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.
- `model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.
- ClassVars:
  - `NOT_KNOWN: ClassVar[str] = "not-known"`
  - `CALL_PATTERN: ClassVar[str] = r"^[0-9a-f]{32}$"`
  - `ERROR_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"`
  - `ATTEMPTS_MIN: ClassVar[int] = 0`
  - `WAITED_S_MIN: ClassVar[float] = 0.0`
  - `TOKENS_MIN: ClassVar[int] = 0`
  - `COST_MIN: ClassVar[float] = 0.0`
- Fields in this order, keys in kebab-case:
  - `call: str` (a uuid4 hex)
  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)
  - `task: str`
  - `ticket: Optional[str] = None`
  - `command: Optional[str] = None`
  - `tool: str`
  - `provider: Optional[str] = None`
  - `model: Optional[str] = None`
  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)
  - `started: datetime`
  - `ended: datetime`
  - `attempts: int`
  - `waited_s: float` (key `waited-s`)
  - `status: CallStatus`
  - `error: Optional[str] = None`
  - `tokens: Optional[Dict[str, int]] = None`
  - `cost: Optional[float] = None`
- Every field has a `Field(description=...)`.
- Validators, all `mode="before"`, each raising its own exception:
  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).
  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).
  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).
  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).
  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).
  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).
  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).
  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).
  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).
  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).
  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).
  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).
- `@model_validator(mode="after")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.
- `@field_serializer("tokens", "cost")` writes `NOT_KNOWN` for `None`.
- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.

Module `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:
- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).
- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra="forbid"`, `frozen=True`.
- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.
- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.
- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:
- `SEInvalidCallUsageException(SEInvalidModelException)` first.
- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.

### <a id="k03"></a>K03: Tests: orchestrator.credit read into the orchestrator section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/orchestrator/test_config.py` passes. Once K11 lands, `uv run pytest tests/model/core/config/orchestrator -n 2` passes.

**Brief:**

Extend `TestOrchestratorConfig` with the tests of the new `credit` field: the key `orchestrator.credit` of `harness.yaml`, read into the `orchestrator` section.

The specifications:
- REQ-T06-22 criteria 1 and 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).

What to test:
- `credit` is absent by default (`None`), and stays out of the serialised section when unset.
- A mapping such as `{"budgets": {"claude": {"requests-per-minute": 10, "tokens-per-minute": 1000}}}` gives a `CreditPolicy` equal to `CreditPolicy.model_validate` of it.
- An existing `CreditPolicy` is kept.
- A non-mapping, or a mapping `CreditPolicy` refuses, raises `SEOrchestratorConfigInvalidCredit`.
- A section with `credit` round-trips through `serialize_section`.

Keep every existing test passing and the six model tests covering the new field. This file is held by T9.54 now, and the ticket starts once T9.54 is merged: start from its version on `develop`. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):
- New field `credit: Optional[CreditPolicy] = Field(default=None, description="The budget of each provider in the credit check, absent unless written.")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.
- Validator `@field_validator("credit", mode="before") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:
  - `None` stays `None`.
  - A `CreditPolicy` stays.
  - A mapping gives `CreditPolicy.model_validate(value)`.
  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.
- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.
- Every other field is unchanged.
- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.

Module `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:
- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`

### <a id="k04"></a>K04: Tests: SEAgentAnswerInvalid and SEAgentNotDone in the SEAgentRunError family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/agent/exception` passes. Once K12 lands, `uv run pytest tests/engine/orchestrator/run/agent/exception -n 2` passes.

**Brief:**

Extend the tests of `agent_run_errors.py` with the two new errors of the one-off call.

The specifications:
- REQ-T06-20 criteria 3 and 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).

What to test:
- Both errors are direct subclasses of `SEAgentRunError`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception`.
- Their attributes are stripped: `task_id`, `tool`, `kind` and `field` for `SEAgentAnswerInvalid`, `status` for `SEAgentNotDone`.
- Their cause and action are kept.
- The existing three errors are unchanged.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:
- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.
- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`
  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.
  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.
- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`
  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.
  - Attribute `status` (the status the run ended with), stripped.
- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.
- The file holds the base first, then the others sorted by name. No message holds an answer's text.

### <a id="k05"></a>K05: Tests: CallJournal, the locked JSON-lines journal of the calls

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/journal/call/test_call.py`
- `tests/engine/orchestrator/run/journal/call/exception/test_call_journal_errors.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/journal/call` passes. Once K14 lands, `uv run pytest tests/engine/orchestrator/run/journal/call -n 2` passes.

**Brief:**

Write the tests, before the code, of `CallJournal`: where the line of each one-off call goes, and how it is appended.

The specifications:
- REQ-T06-22 criteria 5, 6, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- NFR-REL-07 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).
- Platforms ([docs/specs/05-non-functional/platforms.md](docs/specs/05-non-functional/platforms.md)).

What to test (`TestCallJournal` in `test_call.py`):
- `path` is `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.
- With no `.git` folder, `path` is `<home>/.hscaffold/calls/<sha256 hex of str(project.resolve())>.jsonl`. Use `home=tmp_path`, never the real home.
- A project path with spaces and non-ASCII letters works.
- `append` makes the folders and adds exactly one line per record. Two appends give two lines, read back by `read()` as equal records.
- `read()` is `[]` with no file. A broken line raises `SECallJournalUnreadable`.
- An unwritable place (a file where the folder should be) raises `SECallJournalUnwritable`.
- Two processes appending at once (`multiprocessing` or `subprocess`, no mocks) leave only whole lines, every one a valid `CallRecord`.
- The lines hold none of the brief, prompt or answer: a record holds only its fields.

`TestCallJournalErrors` in `exception/test_call_journal_errors.py` checks the family.

Build the records with `CallRecord` (K10's model, pinned below). Follow AGENT.md, Tests: coroutines only through `asyncio.run`, no async tests, no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.
- ClassVars:
  - `FILE_NAME: ClassVar[str] = "calls.jsonl"`
  - `GIT_FOLDER: ClassVar[str] = ".git"`
  - `ENGINE_FOLDER: ClassVar[str] = "hscaffold"`
  - `HOME_FOLDER: ClassVar[str] = ".hscaffold"`
  - `CALLS_FOLDER: ClassVar[str] = "calls"`
  - `SUFFIX: ClassVar[str] = ".jsonl"`
  - `LOCK_SUFFIX: ClassVar[str] = ".lock"`
  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`
- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.
- `@property def path(self) -> Path`:
  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.
  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode("utf-8")).hexdigest()>.jsonl`.
- `def append(self, record: CallRecord) -> None`:
  - Makes the parent folder.
  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).
  - Appends `record.line() + "\n"` with `encoding="utf-8"`.
  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.
- `def read(self) -> List[CallRecord]`:
  - Every non-empty line, through `CallRecord.model_validate_json`.
  - `[]` when there is no file.
  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.
- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.

Module `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:
- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`
- `class SECallJournalUnreadable(SECallJournalError)`.
- `class SECallJournalUnwritable(SECallJournalError)`.
- Each is built as `SEError(cause, action)`.

### <a id="k06"></a>K06: Tests: CallUsageMeter, the tokens and cost of a call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/call/usage/test_usage.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/agent/call/usage` passes. Once K15 lands, `uv run pytest tests/engine/orchestrator/run/agent/call/usage -n 2` passes.

**Brief:**

Write the tests, before the code, of `CallUsageMeter`: the tokens and the cost of a call, over its attempts.

The specifications:
- REQ-T06-22 criterion 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
- REQ-T06-18 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).

What to test (`TestCallUsageMeter`):
- With no output, tokens and cost are `None`.
- Two outputs with tokens give the sum per model, and the same output added once counts once.
- Outputs without tokens give `None` tokens.
- A tool-reported `cost_usd` on every output gives their sum.
- Missing reported costs fall back to the catalogue: a `ProviderCatalog` whose models' input and output prices are known and equal gives tokens × price.
- Unequal or unknown prices, a model missing from the catalogue, or no catalogue give `None`. Never an estimate.

Build real `AgentOutput` and `ProviderCatalog` models, with no mocks. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.
- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.
- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.
- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):
  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.
  - `cost`, in this order:
    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.
    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.
    3. Otherwise `None` (not known), never an estimate.
- Logs at `DEBUG` what it decided, never a figure of a credential.

### <a id="k07"></a>K07: Tests: OneShotAgent answer, request, retry, record and throwaway worktree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/call/call/conftest.py`
- `tests/engine/orchestrator/run/agent/call/call/test_answer.py`
- `tests/engine/orchestrator/run/agent/call/call/test_retry.py`
- `tests/engine/orchestrator/run/agent/call/call/test_record.py`
- `tests/engine/orchestrator/run/agent/call/call/test_scratch.py`
- `tests/engine/orchestrator/run/agent/call/stand_in_answer.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/agent/call` passes. Once K16 lands, `uv run pytest tests/engine/orchestrator/run/agent/call/call -n 2` passes on Linux, and the CI matrix runs it on Windows and macOS.

**Brief:**

Write the stand-in tests of `OneShotAgent[AnswerT]` against the stand-in AI tool, before the code.

The specifications:
- REQ-T06-20 criteria 1 to 5 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- REQ-T06-21 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
- REQ-T06-16 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
- REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- REQ-T06-22 criteria 5, 6, 7, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).

What each file tests:
- `test_answer.py`, `TestAnswer`:
  - A done run with a structured result gives a typed `answer` of the stand-in model.
  - The request carries the kind's tier, tools and timeout from the catalogue and `agent_kind`, and its adapter comes from the routing.
  - A blocked or failed run, or a done run with no result, raises `SEAgentNotDone` with the status.
  - A refused result raises `SEAgentAnswerInvalid`, naming the kind, the task and the first field, never the answer's text.
- `test_retry.py`, `TestRetry`:
  - With the shipped `agent.default` policy, a refused answer, a run not done and an unreadable answer each start a second `AgentRun` and then raise (2 attempts).
  - A missing tool (`SEAgentUnavailable`) and a timeout (`SEAgentTimeout`) are not retried (1 attempt).
  - A second attempt that succeeds returns its answer.
- `test_record.py`, `TestRecord`:
  - One line per call in the journal, for a done, a failed, a refused and a cancelled call, written before the error leaves `execute()`.
  - `record` equals that line, with `attempts`, `status`, an `error` that is a type name only, `tokens` summed over the attempts, and `cost` or `not-known`.
  - A failed `initialize` still writes a line, with 0 attempts.
  - A second call writes a new line (no resume).
  - Neither the log (`caplog`) nor the line holds the brief, the prompt or the answer, and the log names the kind, the task, the tool, the status and the attempts.
- `test_scratch.py`, `TestScratch`:
  - A read-only kind in a Git project works in a throwaway worktree beside the checkout, never the project, with a caller's folder mapped into it.
  - A write there raises `SEAgentWriteRefused`, not retried, and the project is unchanged.
  - A kind with no tools works in an empty folder.
  - An editing kind works in the caller's folder.
  - The worktree or folder is gone after a done, a failed and a refused call (`git worktree list`).
  - A project path with spaces and non-ASCII letters works.

How to set them up:
- `stand_in_answer.py` holds one stand-in Pydantic answer model (`extra="forbid"`).
- `conftest.py` holds the fixtures, none of them autouse: a temporary project (a Git one where needed), a `HarnessConfig`, the routing to a stand-in adapter through `AgentRouting(config, adapters=...)`, and `CreditCheck(CreditPolicy(), folder=tmp)`, `MachineThrottle(None, ..., folder=tmp)` and `CallJournal(project, home=tmp)`, all in `tmp_path`.
- Reuse `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` and `stand_in_output.py`. Do not add a file to `tests/engine/orchestrator/run/agent/`, which already holds five Python files.
- K08 writes `test_limit.py` in the same folder at the same time, without relying on your fixtures.
- Run coroutines only through `asyncio.run`: no async test, no mocks.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:
- `AnswerT = TypeVar("AnswerT", bound=BaseModel)` (module-level type variable).
- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.

ClassVar:
- `POLICY: ClassVar[str] = "agent.default"`: the key of `call-retry` in `conf/app.yaml`.

Constructor:
- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.
- Imports:
  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`
  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`
  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`
  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`
  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`
  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`
  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`
- Defaults when `None`:
  - `AgentRouting(config)`
  - `AgentRunRequestBuilder()`
  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`
  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`
  - `CallJournal(project)`
- `project` is the project root (the main checkout).
- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.

Attributes set by `execute()`:
- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.
- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.
- `attempts: int`: the agent runs started.
- `waited_s: float`: the seconds waited for the credit share, over all attempts.

`async def initialize(self) -> None`:
- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.
- Picks the folder the agent works in:
  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.
  - `NONE`: `ScratchChoice().for_no_tools(project)`.
  - `EDITING`: `folder` (or `project`), with no scratch space.
- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.

`async def run(self) -> None`:
- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.
- One attempt:
  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.
  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.
  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.
  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.
  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.
- Then, in this order:
  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.
  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.
  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.
  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.
  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.
- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.
- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.

`async def close(self) -> None`:
- Disposes the scratch space (`await space.dispose()`).
- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.
- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.
- Safe after a failed or partial `initialize`, and when called twice.

The record:
- `call`: a new `uuid4().hex`.
- `kind`, `task`, `ticket` and `command`: as given.
- `tool`: `routing.tool_for(kind)`.
- `provider`: `routing.provider_for(kind)`.
- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.
- `reasoning`: the request's.
- `started` and `ended`: in UTC.
- `attempts` and `waited_s`: as counted.
- `status`:
  - `CallStatus.DONE` when `answer` is set.
  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.
  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error="CancelledError"`.
- `error`: the type name of the error the call ended on.
- `tokens` and `cost`: from `CallUsageMeter.usage()`.

Errors raised from `execute()`:
- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).
- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).

Logging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.

Module `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:
- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).
- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.
- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.

`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.

### <a id="k08"></a>K08: Tests: OneShotAgent throttle slot, credit share, rate limit, two processes, and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/call/call/test_limit.py`
- `tests/engine/orchestrator/run/agent/call/stand_in_child.py`
- `tests/engine/orchestrator/run/agent/call/stand_in_verdict.py`
- `tests/engine/orchestrator/run/agent/call/factory/test_factory.py`
- `tests/engine/orchestrator/run/agent/call/verdict/stand_in_verdict.py`

**Done when:** `uv run ruff check tests/engine/orchestrator/run/agent/call` passes. Once K16 and K17 land, `uv run pytest tests/engine/orchestrator/run/agent/call/call/test_limit.py tests/engine/orchestrator/run/agent/call/factory -n 2` passes on Linux, and the CI matrix runs it on Windows and macOS.

**Brief:**

Write the stand-in tests of the limits of `OneShotAgent` and of `OneShotAgentFactory`, before the code.

The specifications:
- REQ-T06-22 criteria 1 to 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).
- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
- REQ-T06-20 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- NFR-REL-08 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).
- Platforms ([docs/specs/05-non-functional/platforms.md](docs/specs/05-non-functional/platforms.md)).

What to test:
- `test_limit.py`, `TestLimit`:
  - With a throttle set, the call takes one slot of the running cap and one start of the per-minute cap, and the slot is free again after a done, a failed and a cancelled call.
  - With `orchestrator.credit`, the call waits for a share of one request and no tokens of its kind's provider, and gives it back after a done, a failed and a cancelled call.
  - With no `orchestrator.credit`, it takes no budget and waits only while a rate-limit hold is on its provider.
  - A run whose output has `rate_limited=True` reports a hold to the credit check, and the retry waits for it.
  - `waited_s` counts the credit wait.
  - Two processes calling at once (`stand_in_child.py`, run with `subprocess` and loading its helpers by path), against a stand-in provider of one request a minute in a shared temporary credit folder, start their agents one after the other.
- `factory/test_factory.py`, `TestOneShotAgentFactory`: `create()` gives a new `OneShotAgent` each time, with the given kind, task and answer model.

How to set them up:
- `stand_in_verdict.py` holds your own stand-in Pydantic answer model. K07 writes `stand_in_answer.py` and the folder's `conftest.py` at the same time, so do not rely on them.
- Use the stand-in AI tool of `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` through `AgentRouting(config, adapters=...)`.
- Keep every credit, throttle and journal folder in `tmp_path`, injected through the constructor.
- Run coroutines only through `asyncio.run`: no async tests, no mocks.
- Do not add files to `tests/engine/orchestrator/run/agent/`, which is at its limit of five Python files.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:
- `AnswerT = TypeVar("AnswerT", bound=BaseModel)` (module-level type variable).
- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.

ClassVar:
- `POLICY: ClassVar[str] = "agent.default"`: the key of `call-retry` in `conf/app.yaml`.

Constructor:
- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.
- Imports:
  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`
  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`
  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`
  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`
  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`
  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`
  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`
- Defaults when `None`:
  - `AgentRouting(config)`
  - `AgentRunRequestBuilder()`
  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`
  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`
  - `CallJournal(project)`
- `project` is the project root (the main checkout).
- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.

Attributes set by `execute()`:
- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.
- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.
- `attempts: int`: the agent runs started.
- `waited_s: float`: the seconds waited for the credit share, over all attempts.

`async def initialize(self) -> None`:
- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.
- Picks the folder the agent works in:
  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.
  - `NONE`: `ScratchChoice().for_no_tools(project)`.
  - `EDITING`: `folder` (or `project`), with no scratch space.
- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.

`async def run(self) -> None`:
- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.
- One attempt:
  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.
  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.
  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.
  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.
  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.
- Then, in this order:
  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.
  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.
  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.
  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.
  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.
- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.
- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.

`async def close(self) -> None`:
- Disposes the scratch space (`await space.dispose()`).
- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.
- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.
- Safe after a failed or partial `initialize`, and when called twice.

The record:
- `call`: a new `uuid4().hex`.
- `kind`, `task`, `ticket` and `command`: as given.
- `tool`: `routing.tool_for(kind)`.
- `provider`: `routing.provider_for(kind)`.
- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.
- `reasoning`: the request's.
- `started` and `ended`: in UTC.
- `attempts` and `waited_s`: as counted.
- `status`:
  - `CallStatus.DONE` when `answer` is set.
  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.
  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error="CancelledError"`.
- `error`: the type name of the error the call ended on.
- `tokens` and `cost`: from `CallUsageMeter.usage()`.

Errors raised from `execute()`:
- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).
- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).

Logging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.

Module `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:
- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).
- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.
- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.

`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.

### <a id="k09"></a>K09: Model: agent_kind on AgentRequest, rate_limited and cost_usd on AgentOutput

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/run/request/request.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/output.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/exception/agent_output_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/exception/__init__.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai/run -n 2`, `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/extension/adapter/ai/run` is clean.

**Brief:**

Add the agent kind to the request and the rate-limit and cost fields to the output of an agent run, as the interface pins them.

The specifications:
- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)): a field added to a request or a result has a default.
- REQ-T06-20 criterion 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- REQ-T06-22 criteria 3 and 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).

How to write it:
- Follow AGENT.md, Pydantic models: `Field(description=...)`, a `mode="before"` validator raising its own exception, no `@classmethod`, bools refused for numbers, no logging in `model/`.
- Messages read `Invalid <field>: {value!r}.` then `Must ...`, following the `exception-and-log-messages` skill.
- Add the exceptions to the grouped files after the base, sorted, and re-export them in the sorted `__all__`.
- Touch no adapter: T9.20 makes them mark `rate_limited`.

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra="forbid"`, `frozen=True`):
- New field `agent_kind: Optional[AgentKind] = Field(default=None, description="The agent kind the run is for, or None when not named.")`, placed after `task_id`.
- Validator `@field_validator("agent_kind", mode="before") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.
- Every other field is unchanged.

Module `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:
- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`

Module `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra="forbid"`, `frozen=True`):
- `COST_USD_MIN: ClassVar[float] = 0.0`.
- New field `rate_limited: bool = Field(default=False, description="Whether the tool ended on a rate-limit answer.")`.
- New field `cost_usd: Optional[float] = Field(default=None, description="The cost the tool reported, in US dollars, or None when not known.")`.
- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode="before"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.
- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode="before"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.
- `text`, `result` and `tokens` are unchanged.

Module `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:
- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.
- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.

### <a id="k10"></a>K10: Model: CallRecord, CallStatus and CallUsage of the calls journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K15](#k15), [K19](#k19), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/call/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/call.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/exception/call_record_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/usage/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/usage/usage.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/usage/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/call/usage/exception/call_usage_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` is clean.

**Brief:**

Create the models of the journal of the one-off calls, in the roadmap's area `model/engine/orchestrator/run/journal/call/`, as the interface pins them.

The specifications:
- REQ-T06-22 criteria 5, 7 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- The layout in [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).

How to write it:
- Follow AGENT.md, Pydantic models, Exceptions and Data and enums: `@unique` StrEnum with `Attributes:` in its docstring, kebab-case keys (D38), `Field(description=...)`, no logging, imports of `hscaffold.model` and `hscaffold.core.exception` only.
- Do not touch the existing `journal.py`, `enums.py` or `exception/` of the parent folder.
- Each new `__init__.py` holds only a one-line docstring, or nothing, as its neighbours do.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:
- `@unique class CallStatus(StrEnum)` with `DONE = "done"`, `FAILED = "failed"`, `REFUSED = "refused"`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.
- `model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.
- ClassVars:
  - `NOT_KNOWN: ClassVar[str] = "not-known"`
  - `CALL_PATTERN: ClassVar[str] = r"^[0-9a-f]{32}$"`
  - `ERROR_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"`
  - `ATTEMPTS_MIN: ClassVar[int] = 0`
  - `WAITED_S_MIN: ClassVar[float] = 0.0`
  - `TOKENS_MIN: ClassVar[int] = 0`
  - `COST_MIN: ClassVar[float] = 0.0`
- Fields in this order, keys in kebab-case:
  - `call: str` (a uuid4 hex)
  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)
  - `task: str`
  - `ticket: Optional[str] = None`
  - `command: Optional[str] = None`
  - `tool: str`
  - `provider: Optional[str] = None`
  - `model: Optional[str] = None`
  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)
  - `started: datetime`
  - `ended: datetime`
  - `attempts: int`
  - `waited_s: float` (key `waited-s`)
  - `status: CallStatus`
  - `error: Optional[str] = None`
  - `tokens: Optional[Dict[str, int]] = None`
  - `cost: Optional[float] = None`
- Every field has a `Field(description=...)`.
- Validators, all `mode="before"`, each raising its own exception:
  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).
  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).
  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).
  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).
  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).
  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).
  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).
  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).
  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).
  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).
  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).
  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).
- `@model_validator(mode="after")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.
- `@field_serializer("tokens", "cost")` writes `NOT_KNOWN` for `None`.
- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.

Module `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:
- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).
- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra="forbid"`, `frozen=True`.
- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.
- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.
- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.

Module `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:
- `SEInvalidCallUsageException(SEInvalidModelException)` first.
- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.

### <a id="k11"></a>K11: Model: orchestrator.credit in OrchestratorConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K19](#k19), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`

**Done when:** `uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/core/config -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/core/config` is clean.

**Brief:**

Read the key `orchestrator.credit` of `harness.yaml` into the `orchestrator` section, as the interface pins it, so that a harness.yaml holding it is accepted and the one-off call can take its policy.

The specifications:
- REQ-T06-22 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)): the key of REQ-T06-09, read into the `orchestrator` section (Proposed).
- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).

How to write it:
- The value is the existing `CreditPolicy` model of `model/engine/orchestrator/limit/credit/policy/`. Do not redefine it.
- Follow AGENT.md, Pydantic models and Exceptions. Keep the cause with `raise ... from error`.
- These files are held by T9.54 now, and the ticket starts once T9.54 is merged: start from their version on `develop`, and change only what this field needs.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):
- New field `credit: Optional[CreditPolicy] = Field(default=None, description="The budget of each provider in the credit check, absent unless written.")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.
- Validator `@field_validator("credit", mode="before") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:
  - `None` stays `None`.
  - A `CreditPolicy` stays.
  - A mapping gives `CreditPolicy.model_validate(value)`.
  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.
- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.
- Every other field is unchanged.
- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.

Module `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:
- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`

### <a id="k12"></a>K12: Engine: SEAgentAnswerInvalid and SEAgentNotDone

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/exception/agent_run_errors.py`
- `src/hscaffold/engine/orchestrator/run/agent/exception/__init__.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent` is clean.

**Brief:**

Add the two new errors of the one-off call to the family `SEAgentRunError`, as the interface pins them.

The specifications:
- REQ-T06-20 criteria 3 and 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).

How to write it:
- Follow AGENT.md, Exceptions: the base first, then the others sorted by name, re-exported in a sorted `__all__`.
- Every class and method gets a Google docstring with `Args:`.
- Change nothing of the existing three errors.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:
- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.
- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`
  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.
  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.
- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`
  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.
  - Attribute `status` (the status the run ended with), stripped.
- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.
- The file holds the base first, then the others sorted by name. No message holds an answer's text.

### <a id="k13"></a>K13: Configuration: agent.default retries a refused answer and a run not done

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K19](#k19), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `tests/core/call/policy/test_file.py`

**Done when:** `uv run pytest tests/core/call tests/model/core/call -n 2` passes. `grep -n 'SEAgentNotDone' src/hscaffold/conf/app.yaml` shows the `agent.default` entry only. Once K16 lands, `tests/engine/orchestrator/run/agent/call/call/test_retry.py` passes.

**Brief:**

In `src/hscaffold/conf/app.yaml`, change only the entry `call-retry.agent.default`: add `SEAgentAnswerInvalid` and `SEAgentNotDone` to its `retried` list, giving `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`. Keep `attempts: 2`, `wait-s: 0.0`, `factor: 1.0` and `wait-s-max: 0.0`.

With this entry the one-off call makes two attempts in all, again only after an unreadable answer, a refused answer or a run not done, never after a missing tool or a timeout. See REQ-T06-20 criterion 5 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) and REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).

This matches the ticket's assumption on `agent.default`. The file is held by T9.39 and T9.54 now, and the ticket starts once both are merged: start from its version on `develop` and touch no other entry.

In `tests/core/call/policy/test_file.py`, change only the `agent.default` row of `test_each_shipped_default_retries_exactly_its_errors` to the new sorted list `["SEAdapterOutputUnreadable", "SEAgentAnswerInvalid", "SEAgentNotDone", "SEAgentOutputUnreadable"]`; keep every other test of the file as it is.

### <a id="k14"></a>K14: Engine: CallJournal, the locked journal of the calls

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K10](#k10) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/journal/call/__init__.py`
- `src/hscaffold/engine/orchestrator/run/journal/call/call.py`
- `src/hscaffold/engine/orchestrator/run/journal/call/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/run/journal/call/exception/call_journal_errors.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/journal` is clean.

**Brief:**

Write `CallJournal`, which appends each one-off call's `CallRecord` as one JSON line under a file lock and reads the lines back, as the interface pins it.

The specifications:
- REQ-T06-22 criteria 5, 6, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- NFR-REL-07 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).
- Security NFR-SEC-02 ([docs/specs/05-non-functional/security.md](docs/specs/05-non-functional/security.md)).

How to write it:
- Use the engine's `FileLock` (`hscaffold.core.file.lock.lock`), as the credit and throttle ledgers do.
- Follow AGENT.md:
  - The logger is the last constructor argument.
  - Lazy log arguments: `DEBUG` for the path chosen, `INFO` for a line appended, `ERROR` just before each raise.
  - `encoding="utf-8"`.
  - `error` as the caught name, and keep the cause.
  - Google docstrings with `Attributes:` listing every ClassVar.
- Log no record content.
- Leave the existing `journal.py` of the parent folder, held by T9.54, untouched.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.
- ClassVars:
  - `FILE_NAME: ClassVar[str] = "calls.jsonl"`
  - `GIT_FOLDER: ClassVar[str] = ".git"`
  - `ENGINE_FOLDER: ClassVar[str] = "hscaffold"`
  - `HOME_FOLDER: ClassVar[str] = ".hscaffold"`
  - `CALLS_FOLDER: ClassVar[str] = "calls"`
  - `SUFFIX: ClassVar[str] = ".jsonl"`
  - `LOCK_SUFFIX: ClassVar[str] = ".lock"`
  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`
- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.
- `@property def path(self) -> Path`:
  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.
  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode("utf-8")).hexdigest()>.jsonl`.
- `def append(self, record: CallRecord) -> None`:
  - Makes the parent folder.
  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).
  - Appends `record.line() + "\n"` with `encoding="utf-8"`.
  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.
- `def read(self) -> List[CallRecord]`:
  - Every non-empty line, through `CallRecord.model_validate_json`.
  - `[]` when there is no file.
  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.
- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.

Module `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:
- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`
- `class SECallJournalUnreadable(SECallJournalError)`.
- `class SECallJournalUnwritable(SECallJournalError)`.
- Each is built as `SEError(cause, action)`.

### <a id="k15"></a>K15: Engine: CallUsageMeter, the tokens and cost of a call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09), [K10](#k10) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/call/__init__.py`
- `src/hscaffold/engine/orchestrator/run/agent/call/usage/__init__.py`
- `src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent/call/usage -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent/call` is clean.

**Brief:**

Create the package `engine/orchestrator/run/agent/call/` (its `__init__.py`) and write `CallUsageMeter`, as the interface pins it. It sums the tokens of a call's attempts per model and gives the cost: the tool's reported one, else the provider catalogue's prices, else not known. Never an estimate.

The specifications:
- REQ-T06-22 criterion 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
- REQ-T06-18 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).

An `AgentOutput` gives one token count per model, with no split between input and output. So a catalogue price applies only when both prices of the model are known and equal.

How to write it:
- Follow AGENT.md: the logger last, lazy `DEBUG` logs, Google docstrings.
- The public method returns the `CallUsage` model, never a dictionary.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.
- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.
- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.
- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):
  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.
  - `cost`, in this order:
    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.
    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.
    3. Otherwise `None` (not known), never an estimate.
- Logs at `DEBUG` what it decided, never a figure of a credential.

### <a id="k19"></a>K19: READMEs: calls journal models, orchestrator.credit and the agent.default retry entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K10](#k10), [K11](#k11), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update three READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), as TKT-29 asks.

1. `src/hscaffold/model/engine/orchestrator/run/journal/README.md`:
   - The new `call/` folder: `CallRecord`, one line of the journal of the one-off calls, with its kebab-case keys and `not-known` for unknown tokens and cost. Also `CallStatus` (`done`, `failed`, `refused`), `CallUsage`, and their exceptions.
   - Say that this journal is a record and not a point to resume from: the run journal of a ticket stays the one of REQ-T06-05.
   - Link REQ-T06-22 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
2. `src/hscaffold/model/core/config/README.md`:
   - The new `orchestrator.credit` key of the `orchestrator` section (Proposed), validated by `CreditPolicy`, and `SEOrchestratorConfigInvalidCredit`.
   - Link REQ-T06-22 criterion 1 and REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
3. `src/hscaffold/conf/README.md`:
   - `call-retry.agent.default` now retries `SEAgentAnswerInvalid` and `SEAgentNotDone` besides the unreadable answers, two attempts in all.
   - Link REQ-T06-20 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) and REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).

How to write them:
- Prose on how it works and the Mermaid diagrams updated where the change shows.
- British English, no em dash.
- Do not touch `.graphify/`.
- These files are held by T9.54 (and `conf/README.md` also by T9.39) now, and the ticket starts once they are merged: start from their versions on `develop`.

### <a id="k16"></a>K16: Engine: OneShotAgent[AnswerT], the one-off agent call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/call/call.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent/call -n 2`, `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent` is clean.

**Brief:**

Write `OneShotAgent[AnswerT]`, the one engine path for a one-off agent call, as the interface pins it.

The specifications:
- REQ-T06-20 criteria 1 to 5 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- REQ-T06-22 criteria 1 to 7, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
- REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).
- REQ-T06-21 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
- REQ-T06-16 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
- REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- NFR-REL-07 and NFR-REL-08 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).

Build only on the prerequisites' interfaces. Redefine none of them:
- `AgentRun` and `AgentRunFactory` (T9.53)
- `AgentRunRequestBuilder` (T9.17)
- `AgentRouting`
- `MachineThrottle` and `CreditCheck` (T9.53)
- `ScratchChoice` and its spaces (T9.18)
- `AsyncCallGuard` (T9.16)

Check whether T9.18's `ScratchChoice` already removes what a killed call left. If it does not, sweep the leftovers through T9.18's `ScratchHome.sweep()` in `initialize`. Do not change `engine/orchestrator/run/agent/request.py`: set `agent_kind` on the built request with `model_copy`.

How to write it:
- Follow AGENT.md, Lifecycle: `initialize`, `run` and `close` only, inputs in the constructor, results in attributes. AgentRun is built only through its factory.
- Follow AGENT.md, Logging: `INFO` for what was done, `ERROR` before each raise, and no brief, prompt, answer or credential in any log or line.
- File shape: async methods after the sync ones in each banner.
- Typing: `TypeVar` bound to `BaseModel`, no `Any`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:
- `AnswerT = TypeVar("AnswerT", bound=BaseModel)` (module-level type variable).
- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.

ClassVar:
- `POLICY: ClassVar[str] = "agent.default"`: the key of `call-retry` in `conf/app.yaml`.

Constructor:
- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.
- Imports:
  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`
  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`
  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`
  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`
  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`
  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`
  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`
- Defaults when `None`:
  - `AgentRouting(config)`
  - `AgentRunRequestBuilder()`
  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`
  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`
  - `CallJournal(project)`
- `project` is the project root (the main checkout).
- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.

Attributes set by `execute()`:
- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.
- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.
- `attempts: int`: the agent runs started.
- `waited_s: float`: the seconds waited for the credit share, over all attempts.

`async def initialize(self) -> None`:
- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.
- Picks the folder the agent works in:
  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.
  - `NONE`: `ScratchChoice().for_no_tools(project)`.
  - `EDITING`: `folder` (or `project`), with no scratch space.
- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.

`async def run(self) -> None`:
- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.
- One attempt:
  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.
  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.
  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.
  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.
  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.
- Then, in this order:
  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.
  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.
  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.
  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.
  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.
- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.
- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.

`async def close(self) -> None`:
- Disposes the scratch space (`await space.dispose()`).
- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.
- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.
- Safe after a failed or partial `initialize`, and when called twice.

The record:
- `call`: a new `uuid4().hex`.
- `kind`, `task`, `ticket` and `command`: as given.
- `tool`: `routing.tool_for(kind)`.
- `provider`: `routing.provider_for(kind)`.
- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.
- `reasoning`: the request's.
- `started` and `ended`: in UTC.
- `attempts` and `waited_s`: as counted.
- `status`:
  - `CallStatus.DONE` when `answer` is set.
  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.
  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error="CancelledError"`.
- `error`: the type name of the error the call ended on.
- `tokens` and `cost`: from `CallUsageMeter.usage()`.

Errors raised from `execute()`:
- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).
- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).

Logging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.

Module `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:
- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).
- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.
- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.

`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.

### <a id="k17"></a>K17: Engine: OneShotAgentFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K16](#k16) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/call/factory/__init__.py`
- `src/hscaffold/engine/orchestrator/run/agent/call/factory/factory.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent/call -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent/call` is clean.

**Brief:**

Write `OneShotAgentFactory[AnswerT]`, the `RunnableFactory` that builds a one-off call, as the interface pins it. See REQ-T06-20 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)), I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) and D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).

Use `AgentRunFactory` in `engine/orchestrator/run/agent/factory/factory.py` as the model: the constructor stores the arguments, and `create()` builds a new runnable each time. Follow AGENT.md, Lifecycle and factories: a runnable is built only in `factory/`, and the factory subclasses `RunnableFactory[<Runnable>]`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:
- `AnswerT = TypeVar("AnswerT", bound=BaseModel)` (module-level type variable).
- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.

ClassVar:
- `POLICY: ClassVar[str] = "agent.default"`: the key of `call-retry` in `conf/app.yaml`.

Constructor:
- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.
- Imports:
  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`
  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`
  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`
  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`
  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`
  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`
  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`
- Defaults when `None`:
  - `AgentRouting(config)`
  - `AgentRunRequestBuilder()`
  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`
  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`
  - `CallJournal(project)`
- `project` is the project root (the main checkout).
- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.

Attributes set by `execute()`:
- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.
- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.
- `attempts: int`: the agent runs started.
- `waited_s: float`: the seconds waited for the credit share, over all attempts.

`async def initialize(self) -> None`:
- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.
- Picks the folder the agent works in:
  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.
  - `NONE`: `ScratchChoice().for_no_tools(project)`.
  - `EDITING`: `folder` (or `project`), with no scratch space.
- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.

`async def run(self) -> None`:
- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.
- One attempt:
  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.
  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.
  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.
  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.
  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.
- Then, in this order:
  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.
  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.
  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.
  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.
  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.
- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.
- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.

`async def close(self) -> None`:
- Disposes the scratch space (`await space.dispose()`).
- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.
- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.
- Safe after a failed or partial `initialize`, and when called twice.

The record:
- `call`: a new `uuid4().hex`.
- `kind`, `task`, `ticket` and `command`: as given.
- `tool`: `routing.tool_for(kind)`.
- `provider`: `routing.provider_for(kind)`.
- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.
- `reasoning`: the request's.
- `started` and `ended`: in UTC.
- `attempts` and `waited_s`: as counted.
- `status`:
  - `CallStatus.DONE` when `answer` is set.
  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.
  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error="CancelledError"`.
- `error`: the type name of the error the call ended on.
- `tokens` and `cost`: from `CallUsageMeter.usage()`.

Errors raised from `execute()`:
- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).
- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).

Logging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.

Module `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:
- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).
- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.
- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.

`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.

### <a id="k18"></a>K18: README: the one-off agent call in the orchestrator's README

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update `src/hscaffold/engine/orchestrator/README.md`, in the shape of the `readme` skill (`.claude/skills/readme/`), with the one-off agent call. TKT-29 asks for it.

What to add:
- `OneShotAgent[AnswerT]` and `OneShotAgentFactory` in `run/agent/call/`.
- How a call works: the routed adapter and the kind's catalogue entry, the agent kind on the request, the credit share of `orchestrator.credit` and the throttle slot, the retries of `agent.default`, the typed answer, and `SEAgentAnswerInvalid` and `SEAgentNotDone`.
- The throwaway worktree, or empty folder, of a read-only or no-tools kind, and `SEAgentWriteRefused`.
- `CallUsageMeter`, with tokens per model and the cost or not known.
- `CallJournal` in `run/journal/call/`: `.git/hscaffold/calls.jsonl`, or `~/.hscaffold/calls/<digest>.jsonl` with no Git folder, its keys, and the file lock.
- The (Proposed) items, marked as such, with their links:
  - REQ-T06-20 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))
  - REQ-T06-22 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md))
  - REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))
  - REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md))
  - I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md))
  - D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))

How to write it:
- Prose on how it works, the folder tree, and the Mermaid diagram updated with the call's path.
- British English, no em dash.
- Do not draw or touch `.graphify/`: graphs are drawn when the phase ends.
- The file is held by T9.54 now, and the ticket starts once T9.54 is merged: start from its version on `develop`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: agent_kind on the request, rate_limited and cost_usd on the output",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/run/request/test_request.py",
      "tests/model/extension/adapter/ai/run/output/test_output.py"
    ],
    "brief": "Write the tests, before the code, of two new model fields of the agent run contract.\n\nWhat to test:\n- `AgentRequest.agent_kind` is the agent kind the run is for. It is `None` by default, accepts an `AgentKind` or its string value, and refuses a `bool`, an unknown string or another type with `SEAgentRequestInvalidAgentKind`. See I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) and REQ-T06-20 criterion 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- `AgentOutput.rate_limited` marks a rate-limit answer. It is `False` by default and when `None`, and refuses anything but a bool. See REQ-T06-22 criterion 3 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- `AgentOutput.cost_usd` is the cost the tool reports. It is `None` by default, accepts an int or float of at least 0 as a float, and refuses a bool, a negative number or a string. See REQ-T06-22 criterion 7.\n\nHow to write them:\n- Extend the existing `TestAgentRequest` and `TestAgentOutput` classes. Keep the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) covering the new fields, and add cases with `pytest.mark.parametrize`.\n- Assert the specific exception. Use no mocks.\n- Follow AGENT.md, Tests. The layout is in [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- New field `agent_kind: Optional[AgentKind] = Field(default=None, description=\"The agent kind the run is for, or None when not named.\")`, placed after `task_id`.\n- Validator `@field_validator(\"agent_kind\", mode=\"before\") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.\n- Every other field is unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:\n- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`\n\nModule `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- `COST_USD_MIN: ClassVar[float] = 0.0`.\n- New field `rate_limited: bool = Field(default=False, description=\"Whether the tool ended on a rate-limit answer.\")`.\n- New field `cost_usd: Optional[float] = Field(default=None, description=\"The cost the tool reported, in US dollars, or None when not known.\")`.\n- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode=\"before\"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.\n- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode=\"before\"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.\n- `text`, `result` and `tokens` are unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:\n- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.\n- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.",
    "done_when": "`uv run ruff check tests/model/extension/adapter/ai/run` passes. The new tests fail only because the fields and exceptions are missing. Once K09 lands, `uv run pytest tests/model/extension/adapter/ai/run -n 2` passes.",
    "interface": "Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- New field `agent_kind: Optional[AgentKind] = Field(default=None, description=\"The agent kind the run is for, or None when not named.\")`, placed after `task_id`.\n- Validator `@field_validator(\"agent_kind\", mode=\"before\") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.\n- Every other field is unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:\n- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`\n\nModule `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- `COST_USD_MIN: ClassVar[float] = 0.0`.\n- New field `rate_limited: bool = Field(default=False, description=\"Whether the tool ended on a rate-limit answer.\")`.\n- New field `cost_usd: Optional[float] = Field(default=None, description=\"The cost the tool reported, in US dollars, or None when not known.\")`.\n- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode=\"before\"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.\n- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode=\"before\"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.\n- `text`, `result` and `tokens` are unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:\n- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.\n- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: CallRecord, CallStatus and CallUsage models of the calls journal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/call/test_call.py",
      "tests/model/engine/orchestrator/run/journal/call/test_enums.py",
      "tests/model/engine/orchestrator/run/journal/call/usage/test_usage.py"
    ],
    "brief": "Write the tests, before the code, of the models of the journal of the one-off calls.\n\nThe specifications:\n- REQ-T06-22 criteria 5, 7 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).\n- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).\n- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n\nWhat to test:\n- `test_call.py`, `TestCallRecord`:\n  - The six model tests.\n  - Every key of the line in kebab-case (`waited-s`), and the exact key set: `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited-s`, `status`, `error`, `tokens`, `cost`.\n  - `not-known` written for `None` tokens and cost, and read back as `None`.\n  - A naive datetime refused, and an aware one turned to UTC.\n  - `ended` before `started` refused with `SECallRecordEndedBeforeStarted`.\n  - `error` holding anything but a type name refused.\n  - `line()` giving one line with no line feed, which `model_validate_json` reads back equal.\n  - Each field's exception asserted by type.\n- `test_enums.py`, `TestEnums`: the values of `CallStatus`.\n- `usage/test_usage.py`, `TestCallUsage`: the six model tests, and the refusals of tokens and cost.\n\nFollow AGENT.md, Tests (one `Test<Subject>` class per file, no mocks, parametrize), and [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:\n- `@unique class CallStatus(StrEnum)` with `DONE = \"done\"`, `FAILED = \"failed\"`, `REFUSED = \"refused\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.\n- `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- ClassVars:\n  - `NOT_KNOWN: ClassVar[str] = \"not-known\"`\n  - `CALL_PATTERN: ClassVar[str] = r\"^[0-9a-f]{32}$\"`\n  - `ERROR_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"`\n  - `ATTEMPTS_MIN: ClassVar[int] = 0`\n  - `WAITED_S_MIN: ClassVar[float] = 0.0`\n  - `TOKENS_MIN: ClassVar[int] = 0`\n  - `COST_MIN: ClassVar[float] = 0.0`\n- Fields in this order, keys in kebab-case:\n  - `call: str` (a uuid4 hex)\n  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)\n  - `task: str`\n  - `ticket: Optional[str] = None`\n  - `command: Optional[str] = None`\n  - `tool: str`\n  - `provider: Optional[str] = None`\n  - `model: Optional[str] = None`\n  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)\n  - `started: datetime`\n  - `ended: datetime`\n  - `attempts: int`\n  - `waited_s: float` (key `waited-s`)\n  - `status: CallStatus`\n  - `error: Optional[str] = None`\n  - `tokens: Optional[Dict[str, int]] = None`\n  - `cost: Optional[float] = None`\n- Every field has a `Field(description=...)`.\n- Validators, all `mode=\"before\"`, each raising its own exception:\n  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).\n  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).\n  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).\n  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).\n  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).\n  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).\n  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).\n  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).\n  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).\n  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).\n  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).\n  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).\n- `@model_validator(mode=\"after\")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.\n- `@field_serializer(\"tokens\", \"cost\")` writes `NOT_KNOWN` for `None`.\n- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:\n- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).\n- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra=\"forbid\"`, `frozen=True`.\n- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.\n- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.\n- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:\n- `SEInvalidCallUsageException(SEInvalidModelException)` first.\n- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.",
    "done_when": "`uv run ruff check tests/model/engine/orchestrator/run/journal/call` passes. Once K10 lands, `uv run pytest tests/model/engine/orchestrator/run/journal/call -n 2` passes.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:\n- `@unique class CallStatus(StrEnum)` with `DONE = \"done\"`, `FAILED = \"failed\"`, `REFUSED = \"refused\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.\n- `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- ClassVars:\n  - `NOT_KNOWN: ClassVar[str] = \"not-known\"`\n  - `CALL_PATTERN: ClassVar[str] = r\"^[0-9a-f]{32}$\"`\n  - `ERROR_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"`\n  - `ATTEMPTS_MIN: ClassVar[int] = 0`\n  - `WAITED_S_MIN: ClassVar[float] = 0.0`\n  - `TOKENS_MIN: ClassVar[int] = 0`\n  - `COST_MIN: ClassVar[float] = 0.0`\n- Fields in this order, keys in kebab-case:\n  - `call: str` (a uuid4 hex)\n  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)\n  - `task: str`\n  - `ticket: Optional[str] = None`\n  - `command: Optional[str] = None`\n  - `tool: str`\n  - `provider: Optional[str] = None`\n  - `model: Optional[str] = None`\n  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)\n  - `started: datetime`\n  - `ended: datetime`\n  - `attempts: int`\n  - `waited_s: float` (key `waited-s`)\n  - `status: CallStatus`\n  - `error: Optional[str] = None`\n  - `tokens: Optional[Dict[str, int]] = None`\n  - `cost: Optional[float] = None`\n- Every field has a `Field(description=...)`.\n- Validators, all `mode=\"before\"`, each raising its own exception:\n  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).\n  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).\n  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).\n  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).\n  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).\n  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).\n  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).\n  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).\n  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).\n  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).\n  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).\n  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).\n- `@model_validator(mode=\"after\")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.\n- `@field_serializer(\"tokens\", \"cost\")` writes `NOT_KNOWN` for `None`.\n- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:\n- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).\n- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra=\"forbid\"`, `frozen=True`.\n- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.\n- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.\n- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:\n- `SEInvalidCallUsageException(SEInvalidModelException)` first.\n- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: orchestrator.credit read into the orchestrator section",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/test_config.py"
    ],
    "brief": "Extend `TestOrchestratorConfig` with the tests of the new `credit` field: the key `orchestrator.credit` of `harness.yaml`, read into the `orchestrator` section.\n\nThe specifications:\n- REQ-T06-22 criteria 1 and 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).\n\nWhat to test:\n- `credit` is absent by default (`None`), and stays out of the serialised section when unset.\n- A mapping such as `{\"budgets\": {\"claude\": {\"requests-per-minute\": 10, \"tokens-per-minute\": 1000}}}` gives a `CreditPolicy` equal to `CreditPolicy.model_validate` of it.\n- An existing `CreditPolicy` is kept.\n- A non-mapping, or a mapping `CreditPolicy` refuses, raises `SEOrchestratorConfigInvalidCredit`.\n- A section with `credit` round-trips through `serialize_section`.\n\nKeep every existing test passing and the six model tests covering the new field. This file is held by T9.54 now, and the ticket starts once T9.54 is merged: start from its version on `develop`. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):\n- New field `credit: Optional[CreditPolicy] = Field(default=None, description=\"The budget of each provider in the credit check, absent unless written.\")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.\n- Validator `@field_validator(\"credit\", mode=\"before\") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:\n  - `None` stays `None`.\n  - A `CreditPolicy` stays.\n  - A mapping gives `CreditPolicy.model_validate(value)`.\n  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.\n- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.\n- Every other field is unchanged.\n- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.\n\nModule `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:\n- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`",
    "done_when": "`uv run ruff check tests/model/core/config/orchestrator/test_config.py` passes. Once K11 lands, `uv run pytest tests/model/core/config/orchestrator -n 2` passes.",
    "interface": "Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):\n- New field `credit: Optional[CreditPolicy] = Field(default=None, description=\"The budget of each provider in the credit check, absent unless written.\")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.\n- Validator `@field_validator(\"credit\", mode=\"before\") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:\n  - `None` stays `None`.\n  - A `CreditPolicy` stays.\n  - A mapping gives `CreditPolicy.model_validate(value)`.\n  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.\n- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.\n- Every other field is unchanged.\n- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.\n\nModule `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:\n- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: SEAgentAnswerInvalid and SEAgentNotDone in the SEAgentRunError family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py"
    ],
    "brief": "Extend the tests of `agent_run_errors.py` with the two new errors of the one-off call.\n\nThe specifications:\n- REQ-T06-20 criteria 3 and 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).\n\nWhat to test:\n- Both errors are direct subclasses of `SEAgentRunError`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception`.\n- Their attributes are stripped: `task_id`, `tool`, `kind` and `field` for `SEAgentAnswerInvalid`, `status` for `SEAgentNotDone`.\n- Their cause and action are kept.\n- The existing three errors are unchanged.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:\n- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.\n- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`\n  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.\n  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.\n- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`\n  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.\n  - Attribute `status` (the status the run ended with), stripped.\n- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.\n- The file holds the base first, then the others sorted by name. No message holds an answer's text.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/agent/exception` passes. Once K12 lands, `uv run pytest tests/engine/orchestrator/run/agent/exception -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:\n- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.\n- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`\n  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.\n  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.\n- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`\n  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.\n  - Attribute `status` (the status the run ended with), stripped.\n- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.\n- The file holds the base first, then the others sorted by name. No message holds an answer's text.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: CallJournal, the locked JSON-lines journal of the calls",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/journal/call/test_call.py",
      "tests/engine/orchestrator/run/journal/call/exception/test_call_journal_errors.py"
    ],
    "brief": "Write the tests, before the code, of `CallJournal`: where the line of each one-off call goes, and how it is appended.\n\nThe specifications:\n- REQ-T06-22 criteria 5, 6, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- NFR-REL-07 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n- Platforms ([docs/specs/05-non-functional/platforms.md](docs/specs/05-non-functional/platforms.md)).\n\nWhat to test (`TestCallJournal` in `test_call.py`):\n- `path` is `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.\n- With no `.git` folder, `path` is `<home>/.hscaffold/calls/<sha256 hex of str(project.resolve())>.jsonl`. Use `home=tmp_path`, never the real home.\n- A project path with spaces and non-ASCII letters works.\n- `append` makes the folders and adds exactly one line per record. Two appends give two lines, read back by `read()` as equal records.\n- `read()` is `[]` with no file. A broken line raises `SECallJournalUnreadable`.\n- An unwritable place (a file where the folder should be) raises `SECallJournalUnwritable`.\n- Two processes appending at once (`multiprocessing` or `subprocess`, no mocks) leave only whole lines, every one a valid `CallRecord`.\n- The lines hold none of the brief, prompt or answer: a record holds only its fields.\n\n`TestCallJournalErrors` in `exception/test_call_journal_errors.py` checks the family.\n\nBuild the records with `CallRecord` (K10's model, pinned below). Follow AGENT.md, Tests: coroutines only through `asyncio.run`, no async tests, no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.\n- ClassVars:\n  - `FILE_NAME: ClassVar[str] = \"calls.jsonl\"`\n  - `GIT_FOLDER: ClassVar[str] = \".git\"`\n  - `ENGINE_FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `HOME_FOLDER: ClassVar[str] = \".hscaffold\"`\n  - `CALLS_FOLDER: ClassVar[str] = \"calls\"`\n  - `SUFFIX: ClassVar[str] = \".jsonl\"`\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`\n- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.\n- `@property def path(self) -> Path`:\n  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.\n  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode(\"utf-8\")).hexdigest()>.jsonl`.\n- `def append(self, record: CallRecord) -> None`:\n  - Makes the parent folder.\n  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).\n  - Appends `record.line() + \"\\n\"` with `encoding=\"utf-8\"`.\n  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.\n- `def read(self) -> List[CallRecord]`:\n  - Every non-empty line, through `CallRecord.model_validate_json`.\n  - `[]` when there is no file.\n  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.\n- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.\n\nModule `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:\n- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`\n- `class SECallJournalUnreadable(SECallJournalError)`.\n- `class SECallJournalUnwritable(SECallJournalError)`.\n- Each is built as `SEError(cause, action)`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/journal/call` passes. Once K14 lands, `uv run pytest tests/engine/orchestrator/run/journal/call -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.\n- ClassVars:\n  - `FILE_NAME: ClassVar[str] = \"calls.jsonl\"`\n  - `GIT_FOLDER: ClassVar[str] = \".git\"`\n  - `ENGINE_FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `HOME_FOLDER: ClassVar[str] = \".hscaffold\"`\n  - `CALLS_FOLDER: ClassVar[str] = \"calls\"`\n  - `SUFFIX: ClassVar[str] = \".jsonl\"`\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`\n- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.\n- `@property def path(self) -> Path`:\n  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.\n  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode(\"utf-8\")).hexdigest()>.jsonl`.\n- `def append(self, record: CallRecord) -> None`:\n  - Makes the parent folder.\n  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).\n  - Appends `record.line() + \"\\n\"` with `encoding=\"utf-8\"`.\n  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.\n- `def read(self) -> List[CallRecord]`:\n  - Every non-empty line, through `CallRecord.model_validate_json`.\n  - `[]` when there is no file.\n  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.\n- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.\n\nModule `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:\n- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`\n- `class SECallJournalUnreadable(SECallJournalError)`.\n- `class SECallJournalUnwritable(SECallJournalError)`.\n- Each is built as `SEError(cause, action)`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: CallUsageMeter, the tokens and cost of a call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/call/usage/test_usage.py"
    ],
    "brief": "Write the tests, before the code, of `CallUsageMeter`: the tokens and the cost of a call, over its attempts.\n\nThe specifications:\n- REQ-T06-22 criterion 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).\n- REQ-T06-18 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).\n\nWhat to test (`TestCallUsageMeter`):\n- With no output, tokens and cost are `None`.\n- Two outputs with tokens give the sum per model, and the same output added once counts once.\n- Outputs without tokens give `None` tokens.\n- A tool-reported `cost_usd` on every output gives their sum.\n- Missing reported costs fall back to the catalogue: a `ProviderCatalog` whose models' input and output prices are known and equal gives tokens × price.\n- Unequal or unknown prices, a model missing from the catalogue, or no catalogue give `None`. Never an estimate.\n\nBuild real `AgentOutput` and `ProviderCatalog` models, with no mocks. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.\n- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.\n- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.\n- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):\n  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.\n  - `cost`, in this order:\n    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.\n    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.\n    3. Otherwise `None` (not known), never an estimate.\n- Logs at `DEBUG` what it decided, never a figure of a credential.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/agent/call/usage` passes. Once K15 lands, `uv run pytest tests/engine/orchestrator/run/agent/call/usage -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.\n- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.\n- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.\n- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):\n  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.\n  - `cost`, in this order:\n    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.\n    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.\n    3. Otherwise `None` (not known), never an estimate.\n- Logs at `DEBUG` what it decided, never a figure of a credential.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: OneShotAgent answer, request, retry, record and throwaway worktree",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/call/call/conftest.py",
      "tests/engine/orchestrator/run/agent/call/call/test_answer.py",
      "tests/engine/orchestrator/run/agent/call/call/test_retry.py",
      "tests/engine/orchestrator/run/agent/call/call/test_record.py",
      "tests/engine/orchestrator/run/agent/call/call/test_scratch.py",
      "tests/engine/orchestrator/run/agent/call/stand_in_answer.py"
    ],
    "brief": "Write the stand-in tests of `OneShotAgent[AnswerT]` against the stand-in AI tool, before the code.\n\nThe specifications:\n- REQ-T06-20 criteria 1 to 5 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- REQ-T06-21 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).\n- REQ-T06-16 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).\n- REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).\n- REQ-T06-22 criteria 5, 6, 7, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).\n- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).\n- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).\n- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n\nWhat each file tests:\n- `test_answer.py`, `TestAnswer`:\n  - A done run with a structured result gives a typed `answer` of the stand-in model.\n  - The request carries the kind's tier, tools and timeout from the catalogue and `agent_kind`, and its adapter comes from the routing.\n  - A blocked or failed run, or a done run with no result, raises `SEAgentNotDone` with the status.\n  - A refused result raises `SEAgentAnswerInvalid`, naming the kind, the task and the first field, never the answer's text.\n- `test_retry.py`, `TestRetry`:\n  - With the shipped `agent.default` policy, a refused answer, a run not done and an unreadable answer each start a second `AgentRun` and then raise (2 attempts).\n  - A missing tool (`SEAgentUnavailable`) and a timeout (`SEAgentTimeout`) are not retried (1 attempt).\n  - A second attempt that succeeds returns its answer.\n- `test_record.py`, `TestRecord`:\n  - One line per call in the journal, for a done, a failed, a refused and a cancelled call, written before the error leaves `execute()`.\n  - `record` equals that line, with `attempts`, `status`, an `error` that is a type name only, `tokens` summed over the attempts, and `cost` or `not-known`.\n  - A failed `initialize` still writes a line, with 0 attempts.\n  - A second call writes a new line (no resume).\n  - Neither the log (`caplog`) nor the line holds the brief, the prompt or the answer, and the log names the kind, the task, the tool, the status and the attempts.\n- `test_scratch.py`, `TestScratch`:\n  - A read-only kind in a Git project works in a throwaway worktree beside the checkout, never the project, with a caller's folder mapped into it.\n  - A write there raises `SEAgentWriteRefused`, not retried, and the project is unchanged.\n  - A kind with no tools works in an empty folder.\n  - An editing kind works in the caller's folder.\n  - The worktree or folder is gone after a done, a failed and a refused call (`git worktree list`).\n  - A project path with spaces and non-ASCII letters works.\n\nHow to set them up:\n- `stand_in_answer.py` holds one stand-in Pydantic answer model (`extra=\"forbid\"`).\n- `conftest.py` holds the fixtures, none of them autouse: a temporary project (a Git one where needed), a `HarnessConfig`, the routing to a stand-in adapter through `AgentRouting(config, adapters=...)`, and `CreditCheck(CreditPolicy(), folder=tmp)`, `MachineThrottle(None, ..., folder=tmp)` and `CallJournal(project, home=tmp)`, all in `tmp_path`.\n- Reuse `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` and `stand_in_output.py`. Do not add a file to `tests/engine/orchestrator/run/agent/`, which already holds five Python files.\n- K08 writes `test_limit.py` in the same folder at the same time, without relying on your fixtures.\n- Run coroutines only through `asyncio.run`: no async test, no mocks.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/agent/call` passes. Once K16 lands, `uv run pytest tests/engine/orchestrator/run/agent/call/call -n 2` passes on Linux, and the CI matrix runs it on Windows and macOS.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: OneShotAgent throttle slot, credit share, rate limit, two processes, and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/call/call/test_limit.py",
      "tests/engine/orchestrator/run/agent/call/stand_in_child.py",
      "tests/engine/orchestrator/run/agent/call/stand_in_verdict.py",
      "tests/engine/orchestrator/run/agent/call/factory/test_factory.py",
      "tests/engine/orchestrator/run/agent/call/verdict/stand_in_verdict.py"
    ],
    "brief": "Write the stand-in tests of the limits of `OneShotAgent` and of `OneShotAgentFactory`, before the code.\n\nThe specifications:\n- REQ-T06-22 criteria 1 to 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).\n- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).\n- REQ-T06-20 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n- NFR-REL-08 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n- Platforms ([docs/specs/05-non-functional/platforms.md](docs/specs/05-non-functional/platforms.md)).\n\nWhat to test:\n- `test_limit.py`, `TestLimit`:\n  - With a throttle set, the call takes one slot of the running cap and one start of the per-minute cap, and the slot is free again after a done, a failed and a cancelled call.\n  - With `orchestrator.credit`, the call waits for a share of one request and no tokens of its kind's provider, and gives it back after a done, a failed and a cancelled call.\n  - With no `orchestrator.credit`, it takes no budget and waits only while a rate-limit hold is on its provider.\n  - A run whose output has `rate_limited=True` reports a hold to the credit check, and the retry waits for it.\n  - `waited_s` counts the credit wait.\n  - Two processes calling at once (`stand_in_child.py`, run with `subprocess` and loading its helpers by path), against a stand-in provider of one request a minute in a shared temporary credit folder, start their agents one after the other.\n- `factory/test_factory.py`, `TestOneShotAgentFactory`: `create()` gives a new `OneShotAgent` each time, with the given kind, task and answer model.\n\nHow to set them up:\n- `stand_in_verdict.py` holds your own stand-in Pydantic answer model. K07 writes `stand_in_answer.py` and the folder's `conftest.py` at the same time, so do not rely on them.\n- Use the stand-in AI tool of `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` through `AgentRouting(config, adapters=...)`.\n- Keep every credit, throttle and journal folder in `tmp_path`, injected through the constructor.\n- Run coroutines only through `asyncio.run`: no async tests, no mocks.\n- Do not add files to `tests/engine/orchestrator/run/agent/`, which is at its limit of five Python files.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "done_when": "`uv run ruff check tests/engine/orchestrator/run/agent/call` passes. Once K16 and K17 land, `uv run pytest tests/engine/orchestrator/run/agent/call/call/test_limit.py tests/engine/orchestrator/run/agent/call/factory -n 2` passes on Linux, and the CI matrix runs it on Windows and macOS.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Model: agent_kind on AgentRequest, rate_limited and cost_usd on AgentOutput",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/run/request/request.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/output.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/exception/agent_output_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/exception/__init__.py"
    ],
    "brief": "Add the agent kind to the request and the rate-limit and cost fields to the output of an agent run, as the interface pins them.\n\nThe specifications:\n- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)): a field added to a request or a result has a default.\n- REQ-T06-20 criterion 2 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- REQ-T06-22 criteria 3 and 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n\nHow to write it:\n- Follow AGENT.md, Pydantic models: `Field(description=...)`, a `mode=\"before\"` validator raising its own exception, no `@classmethod`, bools refused for numbers, no logging in `model/`.\n- Messages read `Invalid <field>: {value!r}.` then `Must ...`, following the `exception-and-log-messages` skill.\n- Add the exceptions to the grouped files after the base, sorted, and re-export them in the sorted `__all__`.\n- Touch no adapter: T9.20 makes them mark `rate_limited`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- New field `agent_kind: Optional[AgentKind] = Field(default=None, description=\"The agent kind the run is for, or None when not named.\")`, placed after `task_id`.\n- Validator `@field_validator(\"agent_kind\", mode=\"before\") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.\n- Every other field is unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:\n- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`\n\nModule `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- `COST_USD_MIN: ClassVar[float] = 0.0`.\n- New field `rate_limited: bool = Field(default=False, description=\"Whether the tool ended on a rate-limit answer.\")`.\n- New field `cost_usd: Optional[float] = Field(default=None, description=\"The cost the tool reported, in US dollars, or None when not known.\")`.\n- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode=\"before\"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.\n- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode=\"before\"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.\n- `text`, `result` and `tokens` are unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:\n- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.\n- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai/run -n 2`, `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/extension/adapter/ai/run` is clean.",
    "interface": "Module `hscaffold.model.extension.adapter.ai.run.request.request`, class `AgentRequest(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- New field `agent_kind: Optional[AgentKind] = Field(default=None, description=\"The agent kind the run is for, or None when not named.\")`, placed after `task_id`.\n- Validator `@field_validator(\"agent_kind\", mode=\"before\") def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]`. `None` stays `None`. An `AgentKind` or its string value gives the `AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums.AgentKind`). Anything else (a `bool`, an unknown string, another type) raises `SEAgentRequestInvalidAgentKind` with `Invalid agent_kind: {value!r}.` then `Must be one of ...`.\n- Every other field is unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.request.exception` (re-exports in a sorted `__all__`), file `agent_request_exceptions.py`:\n- `class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`, docstring `Exception raised when an invalid ``agent_kind`` is provided.`\n\nModule `hscaffold.model.extension.adapter.ai.run.output.output`, class `AgentOutput(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`):\n- `COST_USD_MIN: ClassVar[float] = 0.0`.\n- New field `rate_limited: bool = Field(default=False, description=\"Whether the tool ended on a rate-limit answer.\")`.\n- New field `cost_usd: Optional[float] = Field(default=None, description=\"The cost the tool reported, in US dollars, or None when not known.\")`.\n- Validator `validate_rate_limited(cls, value: Optional[JsonValue]) -> bool`, `mode=\"before\"`. `None` gives `False`, a `bool` stays, and anything else raises `SEAgentOutputInvalidRateLimited`.\n- Validator `validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]`, `mode=\"before\"`. `None` stays `None`, and an `int` or `float` of at least `COST_USD_MIN` gives a `float`. A `bool`, another type or a smaller number raises `SEAgentOutputInvalidCostUsd`.\n- `text`, `result` and `tokens` are unchanged.\n\nModule `hscaffold.model.extension.adapter.ai.run.output.exception` (re-exports in a sorted `__all__`), file `agent_output_exceptions.py`:\n- `class SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`.\n- `class SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Model: CallRecord, CallStatus and CallUsage of the calls journal",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/call/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/call.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/exception/call_record_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/usage/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/usage/usage.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/usage/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/call/usage/exception/call_usage_exceptions.py"
    ],
    "brief": "Create the models of the journal of the one-off calls, in the roadmap's area `model/engine/orchestrator/run/journal/call/`, as the interface pins them.\n\nThe specifications:\n- REQ-T06-22 criteria 5, 7 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).\n- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).\n- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n- The layout in [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).\n\nHow to write it:\n- Follow AGENT.md, Pydantic models, Exceptions and Data and enums: `@unique` StrEnum with `Attributes:` in its docstring, kebab-case keys (D38), `Field(description=...)`, no logging, imports of `hscaffold.model` and `hscaffold.core.exception` only.\n- Do not touch the existing `journal.py`, `enums.py` or `exception/` of the parent folder.\n- Each new `__init__.py` holds only a one-line docstring, or nothing, as its neighbours do.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:\n- `@unique class CallStatus(StrEnum)` with `DONE = \"done\"`, `FAILED = \"failed\"`, `REFUSED = \"refused\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.\n- `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- ClassVars:\n  - `NOT_KNOWN: ClassVar[str] = \"not-known\"`\n  - `CALL_PATTERN: ClassVar[str] = r\"^[0-9a-f]{32}$\"`\n  - `ERROR_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"`\n  - `ATTEMPTS_MIN: ClassVar[int] = 0`\n  - `WAITED_S_MIN: ClassVar[float] = 0.0`\n  - `TOKENS_MIN: ClassVar[int] = 0`\n  - `COST_MIN: ClassVar[float] = 0.0`\n- Fields in this order, keys in kebab-case:\n  - `call: str` (a uuid4 hex)\n  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)\n  - `task: str`\n  - `ticket: Optional[str] = None`\n  - `command: Optional[str] = None`\n  - `tool: str`\n  - `provider: Optional[str] = None`\n  - `model: Optional[str] = None`\n  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)\n  - `started: datetime`\n  - `ended: datetime`\n  - `attempts: int`\n  - `waited_s: float` (key `waited-s`)\n  - `status: CallStatus`\n  - `error: Optional[str] = None`\n  - `tokens: Optional[Dict[str, int]] = None`\n  - `cost: Optional[float] = None`\n- Every field has a `Field(description=...)`.\n- Validators, all `mode=\"before\"`, each raising its own exception:\n  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).\n  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).\n  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).\n  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).\n  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).\n  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).\n  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).\n  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).\n  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).\n  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).\n  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).\n  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).\n- `@model_validator(mode=\"after\")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.\n- `@field_serializer(\"tokens\", \"cost\")` writes `NOT_KNOWN` for `None`.\n- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:\n- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).\n- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra=\"forbid\"`, `frozen=True`.\n- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.\n- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.\n- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:\n- `SEInvalidCallUsageException(SEInvalidModelException)` first.\n- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` is clean.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.call.enums`:\n- `@unique class CallStatus(StrEnum)` with `DONE = \"done\"`, `FAILED = \"failed\"`, `REFUSED = \"refused\"`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.call`: `class CallRecord(BaseModel)`, one line of the journal of the one-off calls.\n- `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- ClassVars:\n  - `NOT_KNOWN: ClassVar[str] = \"not-known\"`\n  - `CALL_PATTERN: ClassVar[str] = r\"^[0-9a-f]{32}$\"`\n  - `ERROR_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"`\n  - `ATTEMPTS_MIN: ClassVar[int] = 0`\n  - `WAITED_S_MIN: ClassVar[float] = 0.0`\n  - `TOKENS_MIN: ClassVar[int] = 0`\n  - `COST_MIN: ClassVar[float] = 0.0`\n- Fields in this order, keys in kebab-case:\n  - `call: str` (a uuid4 hex)\n  - `kind: AgentKind` (`hscaffold.model.extension.adapter.ai.run.enums`)\n  - `task: str`\n  - `ticket: Optional[str] = None`\n  - `command: Optional[str] = None`\n  - `tool: str`\n  - `provider: Optional[str] = None`\n  - `model: Optional[str] = None`\n  - `reasoning: Optional[ReasoningLevel] = None` (`hscaffold.model.extension.catalog.enums.ReasoningLevel`)\n  - `started: datetime`\n  - `ended: datetime`\n  - `attempts: int`\n  - `waited_s: float` (key `waited-s`)\n  - `status: CallStatus`\n  - `error: Optional[str] = None`\n  - `tokens: Optional[Dict[str, int]] = None`\n  - `cost: Optional[float] = None`\n- Every field has a `Field(description=...)`.\n- Validators, all `mode=\"before\"`, each raising its own exception:\n  - `call` must match `CALL_PATTERN` (`SECallRecordInvalidCall`).\n  - `kind` is an `AgentKind` or its value (`SECallRecordInvalidKind`).\n  - `task` and `tool` are non-empty strings, stripped (`SECallRecordInvalidTask`, `SECallRecordInvalidTool`).\n  - `ticket`, `command`, `provider` and `model` are `None` or a non-empty string, stripped (`SECallRecordInvalidTicket`, `SECallRecordInvalidCommand`, `SECallRecordInvalidProvider`, `SECallRecordInvalidModel`).\n  - `reasoning` is `None`, a `ReasoningLevel` or its value (`SECallRecordInvalidReasoning`).\n  - `started` and `ended` are a timezone-aware `datetime` or ISO 8601 string, turned to UTC. A naive one is refused (`SECallRecordInvalidStarted`, `SECallRecordInvalidEnded`).\n  - `attempts` is an `int` of at least `ATTEMPTS_MIN`, never a `bool` (`SECallRecordInvalidAttempts`).\n  - `waited_s` is an `int` or `float` of at least `WAITED_S_MIN`, never a `bool`, kept as a `float` (`SECallRecordInvalidWaitedS`).\n  - `status` is a `CallStatus` or its value (`SECallRecordInvalidStatus`).\n  - `error` is `None` or a string matching `ERROR_PATTERN`, a type name only (`SECallRecordInvalidError`).\n  - `tokens`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is a mapping of non-empty model names to `int` of at least `TOKENS_MIN`, never `bool` (`SECallRecordInvalidTokens`).\n  - `cost`: `None` or `NOT_KNOWN` gives `None`. Otherwise it is an `int` or `float` of at least `COST_MIN`, never `bool`, kept as a `float` (`SECallRecordInvalidCost`).\n- `@model_validator(mode=\"after\")`: `ended` before `started` raises `SECallRecordEndedBeforeStarted`.\n- `@field_serializer(\"tokens\", \"cost\")` writes `NOT_KNOWN` for `None`.\n- Public method `def line(self) -> str`: the record as one JSON line (`model_dump_json(by_alias=True)`), no line feed. `CallRecord.model_validate_json` reads it back equal.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_record_exceptions.py`:\n- `SEInvalidCallRecordException(SEInvalidModelException)` first (`hscaffold.core.exception`).\n- Then, sorted by name, each of the exceptions above as its subclass: `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: `class CallUsage(BaseModel)`, `extra=\"forbid\"`, `frozen=True`.\n- `TOKENS_MIN: ClassVar[int] = 0` and `COST_MIN: ClassVar[float] = 0.0`.\n- `tokens: Optional[Dict[str, int]] = None`: the tokens per model summed over the attempts, `None` when not known. Validated as `CallRecord.tokens`, raising `SECallUsageInvalidTokens`.\n- `cost: Optional[float] = None`: in US dollars, `None` when not known. An `int` or `float` of at least `COST_MIN`, never `bool`, raising `SECallUsageInvalidCost`.\n\nModule `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception` (sorted `__all__`), file `call_usage_exceptions.py`:\n- `SEInvalidCallUsageException(SEInvalidModelException)` first.\n- Then `SECallUsageInvalidCost` and `SECallUsageInvalidTokens`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Model: orchestrator.credit in OrchestratorConfig",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py"
    ],
    "brief": "Read the key `orchestrator.credit` of `harness.yaml` into the `orchestrator` section, as the interface pins it, so that a harness.yaml holding it is accepted and the one-off call can take its policy.\n\nThe specifications:\n- REQ-T06-22 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)): the key of REQ-T06-09, read into the `orchestrator` section (Proposed).\n- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).\n\nHow to write it:\n- The value is the existing `CreditPolicy` model of `model/engine/orchestrator/limit/credit/policy/`. Do not redefine it.\n- Follow AGENT.md, Pydantic models and Exceptions. Keep the cause with `raise ... from error`.\n- These files are held by T9.54 now, and the ticket starts once T9.54 is merged: start from their version on `develop`, and change only what this field needs.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):\n- New field `credit: Optional[CreditPolicy] = Field(default=None, description=\"The budget of each provider in the credit check, absent unless written.\")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.\n- Validator `@field_validator(\"credit\", mode=\"before\") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:\n  - `None` stays `None`.\n  - A `CreditPolicy` stays.\n  - A mapping gives `CreditPolicy.model_validate(value)`.\n  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.\n- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.\n- Every other field is unchanged.\n- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.\n\nModule `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:\n- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`",
    "done_when": "`uv run pytest tests/model/core/config -n 2`, `uv run pytest tests/core/config -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/model/core/config` is clean.",
    "interface": "Module `hscaffold.model.core.config.orchestrator.config`, class `OrchestratorConfig(HarnessSection)` (existing):\n- New field `credit: Optional[CreditPolicy] = Field(default=None, description=\"The budget of each provider in the credit check, absent unless written.\")`. `CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`.\n- Validator `@field_validator(\"credit\", mode=\"before\") def validate_credit(cls, value: JsonValue) -> Optional[CreditPolicy]`:\n  - `None` stays `None`.\n  - A `CreditPolicy` stays.\n  - A mapping gives `CreditPolicy.model_validate(value)`.\n  - Anything else raises `SEOrchestratorConfigInvalidCredit`. So does any exception `CreditPolicy.model_validate` raises (an `SEInvalidModelException` subclass or a pydantic `ValidationError`), raised `from` it.\n- `serialize_section` writes `credit` only when it is set, as the dump of the `CreditPolicy`.\n- Every other field is unchanged.\n- Shape in `harness.yaml`: `orchestrator: {credit: {budgets: {<provider id>: {requests-per-minute: <int>, tokens-per-minute: <int>}}}}`.\n\nModule `hscaffold.model.core.config.orchestrator.exception` (re-exports in a sorted `__all__`), file `orchestrator_config_exceptions.py`:\n- `class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`, docstring `Exception raised when an invalid ``credit`` is provided.`",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Engine: SEAgentAnswerInvalid and SEAgentNotDone",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/exception/agent_run_errors.py",
      "src/hscaffold/engine/orchestrator/run/agent/exception/__init__.py"
    ],
    "brief": "Add the two new errors of the one-off call to the family `SEAgentRunError`, as the interface pins them.\n\nThe specifications:\n- REQ-T06-20 criteria 3 and 4 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).\n\nHow to write it:\n- Follow AGENT.md, Exceptions: the base first, then the others sorted by name, re-exported in a sorted `__all__`.\n- Every class and method gets a Google docstring with `Args:`.\n- Change nothing of the existing three errors.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:\n- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.\n- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`\n  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.\n  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.\n- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`\n  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.\n  - Attribute `status` (the status the run ended with), stripped.\n- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.\n- The file holds the base first, then the others sorted by name. No message holds an answer's text.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent` is clean.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`, re-exported by `hscaffold.engine.orchestrator.run.agent.exception` in a sorted `__all__`:\n- `class SEAgentRunError(SEError)` (existing): `__init__(self, task_id: str, tool: str, cause: str, action: str) -> None`, attributes `task_id` and `tool`, stripped.\n- `class SEAgentAnswerInvalid(SEAgentRunError)`, docstring `Raised when the structured answer of a run is refused by the answer model.`\n  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`.\n  - Attributes `kind` (the agent kind's value) and `field` (the first field refused), both stripped, besides `task_id` and `tool`.\n- `class SEAgentNotDone(SEAgentRunError)`, docstring `Raised when a run ends blocked or failed, or done with no structured result.`\n  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`.\n  - Attribute `status` (the status the run ended with), stripped.\n- Both are direct subclasses of `SEAgentRunError`, beside `SEAgentOutputUnreadable`, `SEAgentTimeout` and `SEAgentUnavailable`, which are unchanged.\n- The file holds the base first, then the others sorted by name. No message holds an answer's text.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Configuration: agent.default retries a refused answer and a run not done",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "tests/core/call/policy/test_file.py"
    ],
    "brief": "In `src/hscaffold/conf/app.yaml`, change only the entry `call-retry.agent.default`: add `SEAgentAnswerInvalid` and `SEAgentNotDone` to its `retried` list, giving `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`. Keep `attempts: 2`, `wait-s: 0.0`, `factor: 1.0` and `wait-s-max: 0.0`.\n\nWith this entry the one-off call makes two attempts in all, again only after an unreadable answer, a refused answer or a run not done, never after a missing tool or a timeout. See REQ-T06-20 criterion 5 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) and REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).\n\nThis matches the ticket's assumption on `agent.default`. The file is held by T9.39 and T9.54 now, and the ticket starts once both are merged: start from its version on `develop` and touch no other entry.\n\nIn `tests/core/call/policy/test_file.py`, change only the `agent.default` row of `test_each_shipped_default_retries_exactly_its_errors` to the new sorted list `[\"SEAdapterOutputUnreadable\", \"SEAgentAnswerInvalid\", \"SEAgentNotDone\", \"SEAgentOutputUnreadable\"]`; keep every other test of the file as it is.",
    "done_when": "`uv run pytest tests/core/call tests/model/core/call -n 2` passes. `grep -n 'SEAgentNotDone' src/hscaffold/conf/app.yaml` shows the `agent.default` entry only. Once K16 lands, `tests/engine/orchestrator/run/agent/call/call/test_retry.py` passes.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Engine: CallJournal, the locked journal of the calls",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/journal/call/__init__.py",
      "src/hscaffold/engine/orchestrator/run/journal/call/call.py",
      "src/hscaffold/engine/orchestrator/run/journal/call/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/run/journal/call/exception/call_journal_errors.py"
    ],
    "brief": "Write `CallJournal`, which appends each one-off call's `CallRecord` as one JSON line under a file lock and reads the lines back, as the interface pins it.\n\nThe specifications:\n- REQ-T06-22 criteria 5, 6, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- NFR-REL-07 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n- Security NFR-SEC-02 ([docs/specs/05-non-functional/security.md](docs/specs/05-non-functional/security.md)).\n\nHow to write it:\n- Use the engine's `FileLock` (`hscaffold.core.file.lock.lock`), as the credit and throttle ledgers do.\n- Follow AGENT.md:\n  - The logger is the last constructor argument.\n  - Lazy log arguments: `DEBUG` for the path chosen, `INFO` for a line appended, `ERROR` just before each raise.\n  - `encoding=\"utf-8\"`.\n  - `error` as the caught name, and keep the cause.\n  - Google docstrings with `Attributes:` listing every ClassVar.\n- Log no record content.\n- Leave the existing `journal.py` of the parent folder, held by T9.54, untouched.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.\n- ClassVars:\n  - `FILE_NAME: ClassVar[str] = \"calls.jsonl\"`\n  - `GIT_FOLDER: ClassVar[str] = \".git\"`\n  - `ENGINE_FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `HOME_FOLDER: ClassVar[str] = \".hscaffold\"`\n  - `CALLS_FOLDER: ClassVar[str] = \"calls\"`\n  - `SUFFIX: ClassVar[str] = \".jsonl\"`\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`\n- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.\n- `@property def path(self) -> Path`:\n  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.\n  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode(\"utf-8\")).hexdigest()>.jsonl`.\n- `def append(self, record: CallRecord) -> None`:\n  - Makes the parent folder.\n  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).\n  - Appends `record.line() + \"\\n\"` with `encoding=\"utf-8\"`.\n  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.\n- `def read(self) -> List[CallRecord]`:\n  - Every non-empty line, through `CallRecord.model_validate_json`.\n  - `[]` when there is no file.\n  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.\n- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.\n\nModule `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:\n- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`\n- `class SECallJournalUnreadable(SECallJournalError)`.\n- `class SECallJournalUnwritable(SECallJournalError)`.\n- Each is built as `SEError(cause, action)`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/journal` is clean.",
    "interface": "Module `hscaffold.engine.orchestrator.run.journal.call.call`: `class CallJournal`, the journal of the one-off calls, one JSON line per call.\n- ClassVars:\n  - `FILE_NAME: ClassVar[str] = \"calls.jsonl\"`\n  - `GIT_FOLDER: ClassVar[str] = \".git\"`\n  - `ENGINE_FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `HOME_FOLDER: ClassVar[str] = \".hscaffold\"`\n  - `CALLS_FOLDER: ClassVar[str] = \"calls\"`\n  - `SUFFIX: ClassVar[str] = \".jsonl\"`\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `LOCK_TIMEOUT_S: ClassVar[float] = 30.0`\n- `def __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `home` is the user's home folder, `Path.home()` when `None`.\n- `@property def path(self) -> Path`:\n  - `<project>/.git/hscaffold/calls.jsonl` when `<project>/.git` is a folder.\n  - Otherwise `<home>/.hscaffold/calls/<hashlib.sha256(str(project.resolve()).encode(\"utf-8\")).hexdigest()>.jsonl`.\n- `def append(self, record: CallRecord) -> None`:\n  - Makes the parent folder.\n  - Holds `FileLock(<path with LOCK_SUFFIX added>)` (`hscaffold.core.file.lock.lock.FileLock`, `acquire(LOCK_TIMEOUT_S)`, `release()` in a `finally`).\n  - Appends `record.line() + \"\\n\"` with `encoding=\"utf-8\"`.\n  - An `OSError` or a lock that cannot be taken raises `SECallJournalUnwritable` `from` it, after an `ERROR` log.\n- `def read(self) -> List[CallRecord]`:\n  - Every non-empty line, through `CallRecord.model_validate_json`.\n  - `[]` when there is no file.\n  - A line that is no `CallRecord` raises `SECallJournalUnreadable`.\n- `CallRecord` is `hscaffold.model.engine.orchestrator.run.journal.call.call.CallRecord`, with fields `call`, `kind`, `task`, `ticket`, `command`, `tool`, `provider`, `model`, `reasoning`, `started`, `ended`, `attempts`, `waited_s`, `status` (`CallStatus` of `hscaffold.model.engine.orchestrator.run.journal.call.enums`), `error`, `tokens`, `cost`, and `line() -> str`.\n\nModule `hscaffold.engine.orchestrator.run.journal.call.exception` (re-exports in a sorted `__all__`), file `call_journal_errors.py`:\n- `class SECallJournalError(SEError)`: `Base class for every error raised while writing or reading the journal of the calls.`\n- `class SECallJournalUnreadable(SECallJournalError)`.\n- `class SECallJournalUnwritable(SECallJournalError)`.\n- Each is built as `SEError(cause, action)`.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Engine: CallUsageMeter, the tokens and cost of a call",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/call/__init__.py",
      "src/hscaffold/engine/orchestrator/run/agent/call/usage/__init__.py",
      "src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py"
    ],
    "brief": "Create the package `engine/orchestrator/run/agent/call/` (its `__init__.py`) and write `CallUsageMeter`, as the interface pins it. It sums the tokens of a call's attempts per model and gives the cost: the tool's reported one, else the provider catalogue's prices, else not known. Never an estimate.\n\nThe specifications:\n- REQ-T06-22 criterion 7 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-07 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).\n- REQ-T06-18 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).\n\nAn `AgentOutput` gives one token count per model, with no split between input and output. So a catalogue price applies only when both prices of the model are known and equal.\n\nHow to write it:\n- Follow AGENT.md: the logger last, lazy `DEBUG` logs, Google docstrings.\n- The public method returns the `CallUsage` model, never a dictionary.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.\n- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.\n- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.\n- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):\n  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.\n  - `cost`, in this order:\n    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.\n    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.\n    3. Otherwise `None` (not known), never an estimate.\n- Logs at `DEBUG` what it decided, never a figure of a credential.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent/call/usage -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent/call` is clean.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: `class CallUsageMeter`, the tokens and the cost of one call over its attempts.\n- `def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None`. `ProviderCatalog` is `hscaffold.model.extension.catalog.provider.provider.ProviderCatalog`, whose `models` are `ModelEntry` with `name`, `input_usd_per_token` and `output_usd_per_token`.\n- `def add(self, output: AgentOutput) -> None`: keeps one attempt's output (`hscaffold.model.extension.adapter.ai.run.output.output.AgentOutput`, with `tokens: Optional[Dict[str, int]]` and `cost_usd: Optional[float]`). Each attempt's output is added once.\n- `def usage(self) -> CallUsage` (`hscaffold.model.engine.orchestrator.run.journal.call.usage.usage.CallUsage`):\n  - `tokens` is the sum per model of the tokens of the added outputs that report tokens, `None` when none does.\n  - `cost`, in this order:\n    1. When at least one output was added and every added output reports `cost_usd`, the sum of those costs.\n    2. Otherwise, when `tokens` is known and the catalogue holds, for every model of `tokens`, a `ModelEntry` of that name whose `input_usd_per_token` and `output_usd_per_token` are both known and equal, the sum of each model's tokens × that price.\n    3. Otherwise `None` (not known), never an estimate.\n- Logs at `DEBUG` what it decided, never a figure of a credential.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "READMEs: calls journal models, orchestrator.credit and the agent.default retry entry",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update three READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), as TKT-29 asks.\n\n1. `src/hscaffold/model/engine/orchestrator/run/journal/README.md`:\n   - The new `call/` folder: `CallRecord`, one line of the journal of the one-off calls, with its kebab-case keys and `not-known` for unknown tokens and cost. Also `CallStatus` (`done`, `failed`, `refused`), `CallUsage`, and their exceptions.\n   - Say that this journal is a record and not a point to resume from: the run journal of a ticket stays the one of REQ-T06-05.\n   - Link REQ-T06-22 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n2. `src/hscaffold/model/core/config/README.md`:\n   - The new `orchestrator.credit` key of the `orchestrator` section (Proposed), validated by `CreditPolicy`, and `SEOrchestratorConfigInvalidCredit`.\n   - Link REQ-T06-22 criterion 1 and REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).\n3. `src/hscaffold/conf/README.md`:\n   - `call-retry.agent.default` now retries `SEAgentAnswerInvalid` and `SEAgentNotDone` besides the unreadable answers, two attempts in all.\n   - Link REQ-T06-20 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) and REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).\n\nHow to write them:\n- Prose on how it works and the Mermaid diagrams updated where the change shows.\n- British English, no em dash.\n- Do not touch `.graphify/`.\n- These files are held by T9.54 (and `conf/README.md` also by T9.39) now, and the ticket starts once they are merged: start from their versions on `develop`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Engine: OneShotAgent[AnswerT], the one-off agent call",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/call/call.py"
    ],
    "brief": "Write `OneShotAgent[AnswerT]`, the one engine path for a one-off agent call, as the interface pins it.\n\nThe specifications:\n- REQ-T06-20 criteria 1 to 5 and 9 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).\n- REQ-T06-22 criteria 1 to 7, 9 and 10 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).\n- REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).\n- REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).\n- REQ-T06-21 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).\n- REQ-T06-16 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).\n- REQ-T01-09 ([docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md](docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).\n- REQ-T06-09 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).\n- REQ-T08-03 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).\n- I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).\n- D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n- NFR-REL-07 and NFR-REL-08 ([docs/specs/05-non-functional/reliability-and-repeatability.md](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n\nBuild only on the prerequisites' interfaces. Redefine none of them:\n- `AgentRun` and `AgentRunFactory` (T9.53)\n- `AgentRunRequestBuilder` (T9.17)\n- `AgentRouting`\n- `MachineThrottle` and `CreditCheck` (T9.53)\n- `ScratchChoice` and its spaces (T9.18)\n- `AsyncCallGuard` (T9.16)\n\nCheck whether T9.18's `ScratchChoice` already removes what a killed call left. If it does not, sweep the leftovers through T9.18's `ScratchHome.sweep()` in `initialize`. Do not change `engine/orchestrator/run/agent/request.py`: set `agent_kind` on the built request with `model_copy`.\n\nHow to write it:\n- Follow AGENT.md, Lifecycle: `initialize`, `run` and `close` only, inputs in the constructor, results in attributes. AgentRun is built only through its factory.\n- Follow AGENT.md, Logging: `INFO` for what was done, `ERROR` before each raise, and no brief, prompt, answer or credential in any log or line.\n- File shape: async methods after the sync ones in each banner.\n- Typing: `TypeVar` bound to `BaseModel`, no `Any`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent/call -n 2`, `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent` is clean.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Engine: OneShotAgentFactory",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/call/factory/__init__.py",
      "src/hscaffold/engine/orchestrator/run/agent/call/factory/factory.py"
    ],
    "brief": "Write `OneShotAgentFactory[AnswerT]`, the `RunnableFactory` that builds a one-off call, as the interface pins it. See REQ-T06-20 criterion 1 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)), I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) and D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).\n\nUse `AgentRunFactory` in `engine/orchestrator/run/agent/factory/factory.py` as the model: the constructor stores the arguments, and `create()` builds a new runnable each time. Follow AGENT.md, Lifecycle and factories: a runnable is built only in `factory/`, and the factory subclasses `RunnableFactory[<Runnable>]`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent/call -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run mypy src/hscaffold/engine/orchestrator/run/agent/call` is clean.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.call.call`:\n- `AnswerT = TypeVar(\"AnswerT\", bound=BaseModel)` (module-level type variable).\n- `class OneShotAgent(AsyncRunnable, Generic[AnswerT])` (`AsyncRunnable` of `hscaffold.core.runnable.asynchronous`): one agent of one kind, asked once, with a typed answer.\n\nClassVar:\n- `POLICY: ClassVar[str] = \"agent.default\"`: the key of `call-retry` in `conf/app.yaml`.\n\nConstructor:\n- `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path] = None, ticket: Optional[str] = None, command: Optional[str] = None, routing: Optional[AgentRouting] = None, requests: Optional[AgentRunRequestBuilder] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None`.\n- Imports:\n  - `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums`\n  - `HarnessConfig`: `hscaffold.model.core.config.harness.config.config`\n  - `AgentRouting`: `hscaffold.engine.orchestrator.routing.routing`\n  - `AgentRunRequestBuilder`: `hscaffold.engine.orchestrator.run.agent.request`\n  - `MachineThrottle`: `hscaffold.engine.orchestrator.limit.throttle.throttle`\n  - `CreditCheck`: `hscaffold.engine.orchestrator.limit.credit.check`\n  - `CallJournal`: `hscaffold.engine.orchestrator.run.journal.call.call`\n- Defaults when `None`:\n  - `AgentRouting(config)`\n  - `AgentRunRequestBuilder()`\n  - `CreditCheck(<config.orchestrator.credit>)` when that is set, else `CreditCheck(CreditPolicy())`\n  - `MachineThrottle(<config.orchestrator.throttle, or None>, str(project.resolve()), credit=<the call's credit check>)`\n  - `CallJournal(project)`\n- `project` is the project root (the main checkout).\n- `folder`, for an editing kind, is the folder the agent works in (`project` when `None`). For a read-only kind it is the folder of the project the agent works in, mapped into the throwaway worktree.\n\nAttributes set by `execute()`:\n- `answer: Optional[AnswerT]`: the validated answer, `None` until a done run.\n- `record: Optional[CallRecord]`: the journal line of the call, `None` until `close()`.\n- `attempts: int`: the agent runs started.\n- `waited_s: float`: the seconds waited for the credit share, over all attempts.\n\n`async def initialize(self) -> None`:\n- Finds the adapter with `routing.adapter_for(kind)`, and the kind's `AgentToolSet` with `requests.kind_catalog().kinds[kind].tools`.\n- Picks the folder the agent works in:\n  - `READ_ONLY`: `await ScratchChoice().for_read_only(project, folder)`.\n  - `NONE`: `ScratchChoice().for_no_tools(project)`.\n  - `EDITING`: `folder` (or `project`), with no scratch space.\n- `ScratchChoice` is `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`. A scratch space's `await prepare()` gives a `ScratchArea` whose `workdir` the agent works in.\n\n`async def run(self) -> None`:\n- Makes the attempts through `AsyncCallGuard(SEAgentRunError, policy=POLICY, mapped=(SEAgentRunError,))` of `hscaffold.core.call.guard.coroutine.guard`. An error outside `SEAgentRunError` (`SEAgentWriteRefused`) passes unchanged and is never retried.\n- One attempt:\n  1. Waits in `credit.take(routing.provider_for(kind), task, CreditShare(requests_per_minute=1, tokens_per_minute=0))`, the wait added to `waited_s`.\n  2. Builds `requests.build(task, kind, brief, str(workdir), requests.timeout_for(kind), requests.turn_limit(adapter, requests.tier_for(kind)))`, and sets `agent_kind=kind` on it with `model_copy(update=...)`.\n  3. Runs `AgentRunFactory(adapter, request, throttle).create()` with `await execute()`. `AgentRun` takes the throttle's slot and gives it back.\n  4. Gives the credit grant back in a `finally`, whatever the outcome, cancellation included.\n  5. Adds the run's output to a `CallUsageMeter(adapter.catalog())`.\n- Then, in this order:\n  1. `output.rate_limited` calls `credit.report_rate_limit(provider, task=task)` and raises `SEAgentNotDone`.\n  2. A scratch space is checked with `await space.verify()`, which raises `SEAgentWriteRefused`.\n  3. A status `blocked` or `failed` raises `SEAgentNotDone` with that status.\n  4. `done` with `output.result is None` raises `SEAgentNotDone` with status `done`.\n  5. Otherwise `answer.model_validate(<the result without AgentRun.STATUS_KEY, unless the answer model has a field of that name>)` sets `self.answer`.\n- A refusal (a pydantic `ValidationError` or an `SEInvalidModelException`) raises `SEAgentAnswerInvalid(task, tool, kind.value, <first field refused>, cause, action)`. Its message names the kind, the task and the field, never the answer's text.\n- With the shipped policy there are 2 attempts in all. A second one follows only `SEAgentOutputUnreadable` (or `SEAdapterOutputUnreadable`), `SEAgentAnswerInvalid` or `SEAgentNotDone`, never `SEAgentUnavailable` or `SEAgentTimeout`.\n\n`async def close(self) -> None`:\n- Disposes the scratch space (`await space.dispose()`).\n- Then builds `record` and appends it once with `journal.append(record)`, whatever happened (a failed `initialize` gives `attempts=0`), so the line is written before any error leaves `execute()`.\n- `SECallJournalError` is logged at `WARNING` and changes nothing of the outcome.\n- Safe after a failed or partial `initialize`, and when called twice.\n\nThe record:\n- `call`: a new `uuid4().hex`.\n- `kind`, `task`, `ticket` and `command`: as given.\n- `tool`: `routing.tool_for(kind)`.\n- `provider`: `routing.provider_for(kind)`.\n- `model`: `adapter.model_for_tier(tier)`, `None` when it cannot tell.\n- `reasoning`: the request's.\n- `started` and `ended`: in UTC.\n- `attempts` and `waited_s`: as counted.\n- `status`:\n  - `CallStatus.DONE` when `answer` is set.\n  - `CallStatus.REFUSED` after `SEAgentAnswerInvalid` or `SEAgentWriteRefused`.\n  - Otherwise `CallStatus.FAILED`, a cancellation included, with `error=\"CancelledError\"`.\n- `error`: the type name of the error the call ended on.\n- `tokens` and `cost`: from `CallUsageMeter.usage()`.\n\nErrors raised from `execute()`:\n- `SEAgentUnavailable`, `SEAgentTimeout`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid` and `SEAgentNotDone` (`hscaffold.engine.orchestrator.run.agent.exception`).\n- `SEAgentWriteRefused` (`hscaffold.engine.orchestrator.worktree.scratch.exception`).\n\nLogging: the kind, the task, the tool, the status and the attempts, never the brief, the prompt, the answer or a credential.\n\nModule `hscaffold.engine.orchestrator.run.agent.call.factory.factory`:\n- `class OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])` (`RunnableFactory` of `hscaffold.core.runnable.factory.factory`).\n- Its `__init__` takes exactly the parameters of `OneShotAgent.__init__`, in the same order.\n- `def create(self) -> OneShotAgent[AnswerT]` gives a new call each time.\n\n`conf/app.yaml`, `call-retry.agent.default`: `attempts: 2`, `wait-s: 0.0`, `factor: 1.0`, `wait-s-max: 0.0`, `retried: [SEAdapterOutputUnreadable, SEAgentOutputUnreadable, SEAgentAnswerInvalid, SEAgentNotDone]`.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "README: the one-off agent call in the orchestrator's README",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update `src/hscaffold/engine/orchestrator/README.md`, in the shape of the `readme` skill (`.claude/skills/readme/`), with the one-off agent call. TKT-29 asks for it.\n\nWhat to add:\n- `OneShotAgent[AnswerT]` and `OneShotAgentFactory` in `run/agent/call/`.\n- How a call works: the routed adapter and the kind's catalogue entry, the agent kind on the request, the credit share of `orchestrator.credit` and the throttle slot, the retries of `agent.default`, the typed answer, and `SEAgentAnswerInvalid` and `SEAgentNotDone`.\n- The throwaway worktree, or empty folder, of a read-only or no-tools kind, and `SEAgentWriteRefused`.\n- `CallUsageMeter`, with tokens per model and the cost or not known.\n- `CallJournal` in `run/journal/call/`: `.git/hscaffold/calls.jsonl`, or `~/.hscaffold/calls/<digest>.jsonl` with no Git folder, its keys, and the file lock.\n- The (Proposed) items, marked as such, with their links:\n  - REQ-T06-20 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md))\n  - REQ-T06-22 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md))\n  - REQ-T06-23 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md))\n  - REQ-T06-28 ([docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md))\n  - I-T06-01 ([docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md))\n  - D59 ([docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md](docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md))\n\nHow to write it:\n- Prose on how it works, the folder tree, and the Mermaid diagram updated with the call's path.\n- British English, no em dash.\n- Do not draw or touch `.graphify/`: graphs are drawn when the phase ends.\n- The file is held by T9.54 now, and the ticket starts once T9.54 is merged: start from its version on `develop`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
