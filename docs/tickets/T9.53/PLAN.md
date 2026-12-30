# 🎫 T9.53: The machine throttle and the heavy checks

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-28](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)
- [📌 REQ-T06-31](../../specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)
- [📌 REQ-T06-08: Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)
- [📌 REQ-T06-09: One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📌 REQ-T06-13: The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📏 BR-F5-09: The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📝 UC-F7-04: Format and check edited files through hooks](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
- [📝 UC-F5-05: Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📜 D41: One credit check shared by every session](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [Parity checklist](../../technical/parity.md#the-checklist)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.53 carries the machine throttle of TKT-35 and the heavy-check fixes into the engine. One MachineThrottle (engine/orchestrator/limit/throttle/) caps the agents running and the agents started per window across every session, run and repository of the machine, through a shared lock-file ledger in ~/.hscaffold/throttle, with the stricter settings of every live repository. It honours the credit check's rate-limit hold, which a later answer never lengthens and which records who met it (met-by). A forced start past the wait limit carries a warning, and no running agent is ever stopped. Every AgentRun takes a slot and a start in initialize and gives them back in close, and runs with TEMP, TMP and TMPDIR set to a scratch folder of their own, inside `<worktree>.tmp`, which a run removes only when it made it, so that a person's folder beside a project root is never deleted; an empty shared folder can remain when its creator closes first. The done check passes its heavy slot to its children (HSCAFFOLD_HEAVY_SLOT), takes a repository-wide end-to-end lock only inside a heavy slot, and keeps test tools' temporary files beside its clean tree. The hand-back hook waits for a heavy slot for at most orchestrator.hand-back-wait-s, then leaves the check to the done check with a note. The worker and integrator templates tell agents where scratch files go and never to restart a killed check in the background. The two throttle parity rows become carried. The plan has ten test-writer tasks in wave 1, twelve implementer tasks, each depending on its tests, and four doc-writer tasks after the code for the READMEs and docs/technical/parity.md.

## 🧐 Assumptions

- REQ-T06-28 and REQ-T06-31 are proposed: the `orchestrator.throttle.*` keys and their defaults, and `orchestrator.hand-back-wait-s` with its default 1,200, are Proposed. The ticket takes them as written.
- The roadmap row's paths are `engine/orchestrator/limit/`, `model/engine/orchestrator/limit/` and `tests/engine/orchestrator/limit/`. The agent run factory, the done check and its heavy slot, the check hook, the configuration models, the parity tests and `docs/technical/parity.md` are outside them, though the criteria need them. The plan lists each file it changes there, and checks the start rule against the areas of T9.59 (`module/ticket/done/`) and T9.62 (hooks).
- Criteria 6 and 9 meet T9.54, which builds the record of a hand stop and the progress source. The most conservative option is that this ticket gives the release of a run's slots and the figures of the waiting agents, and builds no report or command of T9.54.
- The parity test `test_the_starts_of_a_minute_are_capped` caps the starts through the credit check's budget of requests, while REQ-T06-28 names the `orchestrator.throttle` keys. The ticket keeps the specified keys, and the plan says how the test proves them.
- The heavy checks have no parity row of their own: the row `TKT-27` is already `carried`, so only the rows of TKT-35 and `throttle.py` turn.
- The orchestrator.throttle keys (max-running 10, max-starts-per-minute 10, start-window-s 60, max-hold-s 7200, wait-limit-s 1500) and orchestrator.hand-back-wait-s (1200) are Proposed in REQ-T06-28 and REQ-T06-31 and are used as written; both are left out of harness.yaml's dump while unset, so today's configuration is unchanged (D47).
- The machine throttle's shared folder is ~/.hscaffold/throttle, beside the credit check's home folder, since the specifications ask for one state shared by every session of the machine without naming the path.
- When several repositories with different settings run on one machine, the stricter applies: the smallest non-zero cap and the longest window, max hold and wait limit.
- A start past the wait limit, or after a failure of the throttle itself, goes ahead as a forced start with a warning, since D41 says a running agent is never stopped and the throttle must never block the work by its own failure.
- The end-to-end step is the pack command named e2e, which the language packs already use for Playwright.
- The heavy slot is passed to child processes through the environment variable HSCAFFOLD_HEAVY_SLOT; the specifications ask that a check never wait on its parent without naming the mechanism.
- ThrottleState.lines() only formats its figures; the progress report that shows them is built by T9.54.
- The two template instructions are checked by a test in tests/module/document/template/, beside the existing plain-template test, so that the template change is tested before it is made.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K12](#k12), [K16](#k16), [K18](#k18), [K21](#k21) | 5 of 5 |
| 3 | [K13](#k13), [K14](#k14), [K19](#k19), [K20](#k20), [K23](#k23) | 5 of 5 |
| 4 | [K15](#k15), [K24](#k24) | 2 of 2 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K22](#k22), [K25](#k25) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the orchestrator.throttle section and orchestrator.hand-back-wait-s | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of the throttle models and of the hold's met-by | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of the credit check's active hold and of a hold never lengthened | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Tests of the throttle ledger and of the settings reader | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of the machine throttle: caps, starts, hold, release and failure | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of the run's scratch folder and of a fixed command's environment | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Tests of the agent run behind the throttle, its scratch folder, and the parity rows | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K08](#k08) Tests of the heavy slot of a parent, the end-to-end lock and the done check's scratch folder | 🧪 test-writer | none | [K18](#k18), [K19](#k19) |
| 1 | [K09](#k09) Tests of the hand-back check that gives up its wait for a heavy slot | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of the scratch-file and no-background-restart instructions of the worker and integrator templates | 🧪 test-writer | none | [K21](#k21) |
| 2 | [K11](#k11) Build the orchestrator.throttle section and orchestrator.hand-back-wait-s | 🐍 implementer | [K01](#k01) | [K14](#k14), [K20](#k20), [K23](#k23) |
| 2 | [K12](#k12) Build the throttle models and the hold's met-by | 🐍 implementer | [K02](#k02) | [K13](#k13), [K14](#k14), [K23](#k23) |
| 2 | [K16](#k16) Build the run's scratch folder and a fixed command's environment | 🐍 implementer | [K06](#k06) | [K19](#k19), [K20](#k20), [K17](#k17), [K22](#k22) |
| 2 | [K18](#k18) Build the heavy slot of a parent, the end-to-end lock and the end-to-end step | 🐍 implementer | [K08](#k08) | [K19](#k19), [K20](#k20), [K24](#k24) |
| 2 | [K21](#k21) Tell workers where scratch files go and never to restart a check in the background | 🐍 implementer | [K10](#k10) | [K25](#k25) |
| 3 | [K13](#k13) Build the credit check's active hold and the hold never lengthened | 🐍 implementer | [K03](#k03), [K12](#k12) | [K15](#k15) |
| 3 | [K14](#k14) Build the throttle ledger, its errors and the settings reader | 🐍 implementer | [K04](#k04), [K11](#k11), [K12](#k12) | [K15](#k15) |
| 3 | [K19](#k19) Run the done check's end-to-end step under its lock, with its temporary files beside the tree | 🐍 implementer | [K08](#k08), [K16](#k16), [K18](#k18) | [K24](#k24) |
| 3 | [K20](#k20) Let the hand-back check wait for a heavy slot and give up its wait | 🐍 implementer | [K09](#k09), [K11](#k11), [K16](#k16), [K18](#k18) | [K24](#k24) |
| 3 | [K23](#k23) Write and update the READMEs of the models and the configuration | 📝 doc-writer | [K11](#k11), [K12](#k12) | none |
| 4 | [K15](#k15) Build the machine throttle | 🐍 implementer | [K05](#k05), [K13](#k13), [K14](#k14) | [K17](#k17), [K22](#k22) |
| 4 | [K24](#k24) Update the READMEs of the ticket and rule modules and of the ticket models for the heavy checks | 📝 doc-writer | [K18](#k18), [K19](#k19), [K20](#k20) | none |
| 5 | [K17](#k17) Put the throttle and the scratch folder in front of every agent run | 🐍 implementer | [K07](#k07), [K15](#k15), [K16](#k16) | [K22](#k22), [K25](#k25) |
| 6 | [K22](#k22) Update the READMEs of the engine for the throttle and the scratch folder | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17) | none |
| 6 | [K25](#k25) Turn the parity rows to carried and update the conf and test READMEs | 📝 doc-writer | [K17](#k17), [K21](#k21) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the orchestrator.throttle section and orchestrator.hand-back-wait-s"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the throttle models and of the hold's met-by"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the credit check's active hold and of a hold never lengthened"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the throttle ledger and of the settings reader"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the machine throttle: caps, starts, hold, release and failure"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the run's scratch folder and of a fixed command's environment"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the agent run behind the throttle, its scratch folder, and the parity rows"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the heavy slot of a parent, the end-to-end lock and the done check's scratch folder"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the hand-back check that gives up its wait for a heavy slot"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the scratch-file and no-background-restart instructions of the worker and integrator templates"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Build the orchestrator.throttle section and orchestrator.hand-back-wait-s"]:::implementer
    K12["K12 · 🐍 implementer<br/>Build the throttle models and the hold's met-by"]:::implementer
    K16["K16 · 🐍 implementer<br/>Build the run's scratch folder and a fixed command's environment"]:::implementer
    K18["K18 · 🐍 implementer<br/>Build the heavy slot of a parent, the end-to-end lock and the end-to-end step"]:::implementer
    K21["K21 · 🐍 implementer<br/>Tell workers where scratch files go and never to restart a check in the background"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Build the credit check's active hold and the hold never lengthened"]:::implementer
    K14["K14 · 🐍 implementer<br/>Build the throttle ledger, its errors and the settings reader"]:::implementer
    K19["K19 · 🐍 implementer<br/>Run the done check's end-to-end step under its lock, with its temporary files beside the tree"]:::implementer
    K20["K20 · 🐍 implementer<br/>Let the hand-back check wait for a heavy slot and give up its wait"]:::implementer
    K23["K23 · 📝 doc-writer<br/>Write and update the READMEs of the models and the configuration"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Build the machine throttle"]:::implementer
    K24["K24 · 📝 doc-writer<br/>Update the READMEs of the ticket and rule modules and of the ticket models for the heavy checks"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Put the throttle and the scratch folder in front of every agent run"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K22["K22 · 📝 doc-writer<br/>Update the READMEs of the engine for the throttle and the scratch folder"]:::doc_writer
    K25["K25 · 📝 doc-writer<br/>Turn the parity rows to carried and update the conf and test READMEs"]:::doc_writer
  end
  K01 --> K11
  K02 --> K12
  K06 --> K16
  K08 --> K18
  K10 --> K21
  K03 --> K13
  K12 --> K13
  K04 --> K14
  K11 --> K14
  K12 --> K14
  K08 --> K19
  K16 --> K19
  K18 --> K19
  K09 --> K20
  K11 --> K20
  K16 --> K20
  K18 --> K20
  K11 --> K23
  K12 --> K23
  K05 --> K15
  K13 --> K15
  K14 --> K15
  K18 --> K24
  K19 --> K24
  K20 --> K24
  K07 --> K17
  K15 --> K17
  K16 --> K17
  K15 --> K22
  K16 --> K22
  K17 --> K22
  K17 --> K25
  K21 --> K25
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the orchestrator.throttle section and orchestrator.hand-back-wait-s

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/throttle/test_config.py`
- `tests/model/core/config/orchestrator/test_config.py`

**Done when:** Both files exist, follow AGENT.md's test rules and `uv run ruff check tests/model/core/config/orchestrator` passes. They fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the new configuration of the machine throttle and of the hand-back wait, before the code.

Specifications: REQ-T06-28 criteria 1, 2, 3, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), the layout in docs/specs/03-technical/repository-layout.md.

What to write:
- tests/model/core/config/orchestrator/throttle/test_config.py: one class TestOrchestratorThrottleConfig with the six model tests of AGENT.md (test_defaults: 10, 10, 60, 7200, 1500; test_full_valid_construction with kebab-case keys; test_none_becomes_the_default; test_rejects_bad_values parametrised on bool, str, float and values below each _MIN, each raising its own exception; test_rejects_unknown_keys; test_round_trip), plus tests of stricter(): the smallest cap that is not 0 (0 and 4 give 4, 0 and 0 give 0, 3 and 5 give 3), the longest start_window_s, max_hold_s and wait_limit_s, and that the operands are unchanged.
- tests/model/core/config/orchestrator/test_config.py (existing, TestOrchestratorConfig): add tests that throttle stays None and is left out of the dump when absent, that a mapping under throttle becomes an OrchestratorThrottleConfig, that a non-mapping raises SEOrchestratorConfigInvalidThrottle, that hand-back-wait-s is read, left out of the dump while None, refused below 1 or as bool with SEOrchestratorConfigInvalidHandBackWait, and that effective_hand_back_wait_s gives 1200 when absent. Keep every existing test unchanged: today's dump is unchanged when the keys are absent (D47).

Rules: AGENT.md Tests (one Test&lt;Subject> class per file, sentence names, pytest.raises of the exact exception, no __init__.py, no mocks). Import exceptions from their package.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.throttle.config
class OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case
    SECTION: ClassVar[str] = "orchestrator.throttle"
    MAX_RUNNING_MIN: ClassVar[int] = 0
    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0
    START_WINDOW_S_MIN: ClassVar[int] = 1
    MAX_HOLD_S_MIN: ClassVar[int] = 1
    WAIT_LIMIT_S_MIN: ClassVar[int] = 1
    max_running: int = 10             # key max-running, 0 means no cap
    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap
    start_window_s: int = 60          # key start-window-s
    max_hold_s: int = 7200            # key max-hold-s
    wait_limit_s: int = 1500          # key wait-limit-s
    validate_&lt;field>(mode="before") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception
    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig
        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.

Module hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:
    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception
    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)

Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:
    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200
    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1
    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None
    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None
    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None
New in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:
    SEOrchestratorConfigInvalidHandBackWait
    SEOrchestratorConfigInvalidThrottle

### <a id="k02"></a>K02: Tests of the throttle models and of the hold's met-by

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py`
- `tests/model/engine/orchestrator/limit/throttle/wait/test_wait.py`
- `tests/model/engine/orchestrator/limit/throttle/wait/test_enums.py`
- `tests/model/engine/orchestrator/limit/throttle/state/test_state.py`
- `tests/model/engine/orchestrator/limit/credit/hold/test_hold.py`

**Done when:** The files exist, follow AGENT.md's test rules and `uv run ruff check tests/model/engine/orchestrator/limit` passes. They fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the models of the machine throttle and of who met a rate limit, before the code.

Specifications: REQ-T06-28 criteria 4, 5, 7 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).

What to write:
- One Test&lt;Model> class per file with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) for ThrottleSlot, ThrottleWait and ThrottleState. Add: a naive datetime is refused; forced=True without a warning is refused with SEThrottleSlotInvalidWarning; ThrottleWait.summary names the task, the time it waits since and why for each reason; ThrottleState.lines() opens with the running and the starts figures ("no cap" for 0), then the hold line with who met it when held, then one line per wait sorted by since, then each warning.
- test_enums.py: one TestEnums class checking the ThrottleWaitReason values are kebab-case and unique.
- tests/model/engine/orchestrator/limit/credit/hold/test_hold.py (existing TestCreditHold): add met_by (key met-by) defaults to None, is stripped, empty is refused with SECreditHoldInvalidMetBy, and round-trips; keep the existing tests.

Rules: AGENT.md Tests and Pydantic models; import exceptions from their package; no __init__.py.

Interface (the tests and the code meet on it): All models: pydantic BaseModel, model_config extra="forbid", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_&lt;field>(mode="before") raising the field's own exception; datetimes must be timezone-aware.

Module hscaffold.model.engine.orchestrator.limit.throttle.slot.slot
class ThrottleSlot(BaseModel)
    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken
    repository: str                 # the key of the repository, stripped, non-empty
    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given
    task: str                       # stripped, non-empty
    taken_at: datetime              # aware
    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle
    warning: Optional[str] = None   # stripped, non-empty when given
    @model_validator(mode="after"): forced=True without a warning raises SEThrottleSlotInvalidWarning
Module hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):
    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.

Module hscaffold.model.engine.orchestrator.limit.throttle.wait.enums
@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = "rate-limited", RUNNING_FULL = "running-full", STARTS_SPENT = "starts-spent"
Module hscaffold.model.engine.orchestrator.limit.throttle.wait.wait
class ThrottleWait(BaseModel)
    task: str                         # stripped, non-empty
    reason: ThrottleWaitReason
    since: datetime                   # aware, when the task first waited
    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED
    @property summary -> str          # "&lt;task> waits since &lt;HH:MM:SS>: &lt;why>.", why = "the agents running are at their cap" | "the starts of the window are spent" | "rate limited until &lt;HH:MM:SS>"
Module hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):
    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.

Module hscaffold.model.engine.orchestrator.limit.throttle.state.state
class ThrottleState(BaseModel)
    running: int                       # >= 0, the agents holding a slot on the machine
    max_running: int                   # >= 0, 0 means no cap
    starts: int                        # >= 0, the starts in the window
    max_starts: int                    # >= 0, 0 means no cap
    window_s: int                      # >= 1
    hold_until: Optional[datetime] = None   # aware
    hold_met_by: Optional[str] = None       # the task that met the rate limit
    waits: List[ThrottleWait] = []
    warnings: List[str] = []
    def lines(self) -> List[str]
        # ["Agents running: &lt;running> of &lt;max_running or 'no cap'>. Starts in the last &lt;window_s> s: &lt;starts> of &lt;max_starts or 'no cap'>.", then when hold_until: "Held until &lt;HH:MM:SS> UTC after a rate limit met by &lt;hold_met_by or 'an agent'>.", then each wait.summary sorted by since, then each warning]
Module hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):
    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.

Module hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:
    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy
New SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.

### <a id="k03"></a>K03: Tests of the credit check's active hold and of a hold never lengthened

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/limit/credit/check/test_active.py`
- `tests/engine/orchestrator/limit/credit/check/test_check.py`

**Done when:** Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/credit/check` passes. The new tests fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the credit check's changes before the code.

Specifications: REQ-T06-28 criterion 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).

What to write:
- tests/engine/orchestrator/limit/credit/check/test_active.py: one class TestCreditCheckActiveHold, with real CreditCheck instances on tmp_path and a fixed clock (a list holding the moment, as test_check.py does). Cover: no hold gives None and creates no folder; a reported hold is active for another check of the same folder until its end and None after; a report during an active hold, with or without a longer delay, changes neither until nor backoff_step and returns the current hold; the task given to report_rate_limit is kept as met_by and read back by another check; a bad provider raises SECreditGrantInvalidProvider.
- tests/engine/orchestrator/limit/credit/check/test_check.py: rewrite only test_successive_reports_without_a_delay_back_off_up_to_the_cap so that the clock moves past each hold's end before the next report, so the back-off still doubles from 30 up to 600 s. Leave the other tests as they are.

The folder holds 4 Python files; this adds the fifth, the limit. Rules: AGENT.md Tests, no mocks, no async test (asyncio.run where needed).

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:
    def active_hold(self, provider: str) -> Optional[CreditHold]
        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold
    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold
        # outside an active hold: as today, the new hold's met_by = task
        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)
        # raises SECreditDelayError for a bad delay, as today
Model hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).

### <a id="k04"></a>K04: Tests of the throttle ledger and of the settings reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/limit/throttle/ledger/test_ledger.py`
- `tests/engine/orchestrator/limit/throttle/setting/test_setting.py`

**Done when:** Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/throttle` passes. They fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the disk state of the machine throttle and of how it reads a repository's settings, before the code.

Specifications: REQ-T06-28 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

What to write:
- test_ledger.py, class TestThrottleLedger, on tmp_path: nothing is created on construction; lock()/unlock(); a slot added is live for this ledger and for another ledger of the folder; remove_slot returns True then False; the slot of a killed child process (subprocess that adds a slot then is killed with SIGKILL on POSIX, terminate on Windows) is dropped from live_slots within one second; starts(since) keeps only the starts after since and prunes older ones; register() then live_settings() of another ledger gives the settings; the settings of an ended child process are dropped; a corrupt slot file raises SEThrottleFolderError. The child scripts load the classes by import, as tests/e2e/parity/progress/test_throttle.py does.
- test_setting.py, class TestThrottleSettingsReader: a folder with no harness.yaml gives None; a harness.yaml without orchestrator.throttle gives None; one with it gives the section; a sub-folder finds the nearest parent's harness.yaml; an unusable harness.yaml gives None and logs a WARNING (caplog).

Rules: AGENT.md Tests; tests must pass on Windows, macOS and Linux (no os.geteuid, no fork-only code).

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:
    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)
    SEThrottleFolderError(SEThrottleError)

Module hscaffold.engine.orchestrator.limit.throttle.ledger.ledger
class ThrottleLedger
    LOCK_TIMEOUT_S: ClassVar[float] = 10.0
    LEDGER_LOCK_NAME: ClassVar[str] = "throttle.lock"
    SLOTS_NAME: ClassVar[str] = "slots"
    SETTINGS_NAME: ClassVar[str] = "settings"
    STARTS_NAME: ClassVar[str] = "starts.json"
    JSON_SUFFIX: ClassVar[str] = ".json"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk
    @property folder -> Path
    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError
    def unlock(self) -> None      # no-op when not held
    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/&lt;id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file
    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/&lt;id>.lock held by this process, then writes slots/&lt;id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails
    def remove_slot(self, slot_id: str) -> bool      # removes slots/&lt;id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent
    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json
    def add_start(self, moment: datetime) -> None
    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/&lt;first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life
    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped
    Notes: the caller holds lock() around a read and the writes that follow it.

Module hscaffold.engine.orchestrator.limit.throttle.setting.setting
class ThrottleSettingsReader
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]
        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises

Models used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).

### <a id="k05"></a>K05: Tests of the machine throttle: caps, starts, hold, release and failure

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/limit/throttle/test_cap.py`
- `tests/engine/orchestrator/limit/throttle/test_start.py`
- `tests/engine/orchestrator/limit/throttle/test_hold.py`
- `tests/engine/orchestrator/limit/throttle/test_release.py`
- `tests/engine/orchestrator/limit/throttle/test_failure.py`

**Done when:** The five files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/throttle` passes. They fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of MachineThrottle before the code, one class per file. Use real throttles on tmp_path folders (throttle folder and credit folder), a fixed clock held in a list, no mocks.

Specifications: REQ-T06-28 criteria 1 to 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).

What to write:
- test_cap.py (TestMachineThrottleCap): with max-running 2, two throttles of two repositories on one folder: the third try waits RUNNING_FULL and passes once one gives back. Two stand-in sessions as child processes of two sample repositories each take slots and hold them: never more than the cap are live at once. Killing a holder (SIGKILL on POSIX, terminate on Windows) frees its slot within one second. A slot older than max-hold-s is not counted.
- test_start.py (TestMachineThrottleStart): max-starts-per-minute 2 and start-window-s 60: two starts given back, the third waits STARTS_SPENT, and passes once the clock moves past the window; the window and cap are shared by two repositories.
- test_hold.py (TestMachineThrottleHold): two repositories with different settings (3/60 and 0/120 and 5/30) get settings() equal to the stricter (smallest cap that is not 0, longest window, max hold and wait limit); a rate limit reported through one repository's CreditCheck holds the other repository's try_take with RATE_LIMITED until hold.until; a report during the hold does not lengthen it; with config None the hold still applies, and no slot or start is written (the throttle folder is not created); state() gives running, starts, the hold with met_by, then the waits, and lines() starts with the running figures.
- test_release.py (TestMachineThrottleRelease): give_back is a no-op the second time; give_back_run with a RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal) whose ticket is the throttle's run gives back exactly the slots of its RUNNING tasks and returns their ids, leaves the slots of another run and of another repository, and a second call returns [].
- test_failure.py (TestMachineThrottleFailure): take() past wait-limit-s (a 1 s limit, a 0.05 s poll, run with asyncio.run) returns a forced slot with a warning, logged at WARNING and listed in state().warnings; a throttle folder that is a file (so the throttle fails) makes take() return a forced slot at once and raise nothing; the throttle has no method that stops a running agent (no stop, kill, cancel).

The child scripts of a stand-in session are ClassVar strings run with sys.executable, as tests/e2e/parity/progress/test_throttle.py does. A shared fixture, if any, goes in tests/engine/orchestrator/limit/throttle/conftest.py (not in this task's files: keep fixtures inside each class instead). Tests run on Windows, macOS and Linux and leave nothing in the system's temporary folder.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.throttle
class MachineThrottle
    POLL_INTERVAL_S: ClassVar[float] = 1.0
    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / ".hscaffold" / "throttle"; clock gives aware UTC time
        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)
    @property folder -> Path
    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited
    def settings(self) -> Optional[OrchestratorThrottleConfig]
        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock
    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]
        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)
        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder
        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot
        # a wait keeps the task's first since; a slot removes the task from waits
        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)
    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone
    def give_back_run(self, journal: RunJournal) -> List[str]
        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []
    def state(self) -> ThrottleState
        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings
    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot
        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=&lt;one sentence naming the task and why>) logged at WARNING and appended to warnings
    Notes: it is no runnable and never stops a running agent.

Types: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).

### <a id="k06"></a>K06: Tests of the run's scratch folder and of a fixed command's environment

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/scratch/test_scratch.py`
- `tests/engine/orchestrator/run/command/test_environment.py`

**Done when:** Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/run/scratch tests/engine/orchestrator/run/command` passes. They fail only because the pinned interface is not built yet.

**Brief:**

Write the tests that keep temporary files with their run, before the code.

Specifications: REQ-T06-31 criteria 4, 5 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).

What to write:
- test_scratch.py, class TestScratchFolder: path is the sibling &lt;name>.tmp of the folder it is beside, and with run given the child of it named run; nothing is created on construction; create() makes it and returns it, and an existing folder is no error; apply() sets TEMP, TMP and TMPDIR to it, overriding a session folder already in the mapping; remove() deletes the folder with its content only when this instance's create() made it, and is a no-op when missing; an instance that did not create the folder leaves it and its content in place; with run given, remove() also removes the shared &lt;name>.tmp only when create() made it and it is empty, and never one that existed before or holds content; with run given, two instances on one shared folder: the first remove() leaves the second's folder and its content in place; create() under a path that is a file raises SEScratchFolderError.
- test_environment.py, class TestFixedCommandEnvironment: a FixedCommand built through FixedCommandFactory with an environment runs sys.executable printing a variable and its output holds the given value; an inherited variable is still seen; with environment None the behaviour is today's. A child Python process that writes a tempfile.mkstemp file under the given TMPDIR leaves it in the scratch folder and nothing new in tempfile.gettempdir() of the test process (list it before and after).

Rules: AGENT.md Tests; asyncio.run for the command; Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.scratch.scratch
class ScratchFolder
    SUFFIX: ClassVar[str] = ".tmp"
    VARIABLES: ClassVar[Tuple[str, ...]] = ("TEMP", "TMP", "TMPDIR")
    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f"{beside.name}{SUFFIX}"; path = shared when run is None, else shared / run; touches no disk; made nothing yet
    @property path -> Path
    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError
    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values
    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)
Module hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:
    SEScratchError(SEError)
    SEScratchFolderError(SEScratchError)

Module hscaffold.engine.orchestrator.run.command.command
class FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
    # the process runs with os.environ updated with environment; None keeps today's behaviour
Module hscaffold.engine.orchestrator.run.command.factory.factory
class FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.

### <a id="k07"></a>K07: Tests of the agent run behind the throttle, its scratch folder, and the parity rows

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/agent/test_throttle.py`
- `tests/engine/orchestrator/run/agent/agent/test_scratch.py`
- `tests/engine/orchestrator/run/agent/factory/test_factory.py`
- `tests/e2e/parity/progress/test_throttle.py`

**Done when:** The files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/run/agent tests/e2e/parity/progress/test_throttle.py` passes. The new tests fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the throttle in front of every agent the engine starts, before the code, and turn the parity tests of TKT-35 and .claude/hooks/throttle.py into passing ones.

Specifications: REQ-T06-28 criteria 1, 2, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), docs/technical/parity.md.

tests/engine/orchestrator/run/agent/ already holds 5 Python files, so the new classes of agent.py go in its sub-folder agent/ (several test classes of one source file share a folder of its name). Reuse StandInAiToolAdapter of tests.engine.orchestrator.run.agent.stand_in_ai_tool and the conftest of that folder.

What to write:
- agent/test_throttle.py, TestAgentRunThrottle: with a MachineThrottle of max-running 1 on tmp_path, a run holds its slot while the agent runs and gives it back after execute(); a second run waits until the first ends; the slot is given back when the agent ends on an error (a stand-in that exits non-zero or times out) and when initialize fails; a forced slot (wait limit 1 s while another holder keeps the only slot) starts the agent with a WARNING; with no throttle settings no slot is written.
- agent/test_scratch.py, TestAgentRunScratch: the agent sees TMPDIR, TEMP and TMP set to its own folder &lt;worktree>.tmp/&lt;task id>-&lt;uuid hex>, a child of &lt;worktree>.tmp, even when the parent environment sets TMPDIR to a session folder (monkeypatch.setenv); a file it writes there is gone after close, and &lt;worktree>.tmp is removed too when this run made it and it is empty; nothing new is left in the session folder; two runs of one worktree, both initialised, keep their own folders: the first close() leaves the second's folder and its content in place, and the second run's close() removes its own folder; close() before initialize() removes nothing that already existed, including a &lt;worktree>.tmp holding the person's own content; a &lt;worktree>.tmp that existed before the run is left in place when the run removes its own child.
- factory/test_factory.py (existing): add that a throttle given is used by the run, and that without one create() builds a MachineThrottle reading the worktree's harness.yaml (ThrottleSettingsReader) with the home's credit folder.
- tests/e2e/parity/progress/test_throttle.py: remove both xfail marks. Rewrite test_the_starts_of_a_minute_are_capped to prove the specified key: a MachineThrottle with OrchestratorThrottleConfig.model_validate({"max-starts-per-minute": 2}), a fixed clock, folder tmp_path/"throttle" and credit CreditCheck(CreditPolicy(), folder=tmp_path/"credits"): take a and give back, take b and give back, then c is a ThrottleWait with reason STARTS_SPENT. Keep test_an_agent_is_not_started_while_the_provider_is_held as written: AgentRunFactory(adapter, request).create().execute() must wait for the hold of the home's credit folder. Keep every docstring that names its parity row and the test names.

Rules: AGENT.md Tests; asyncio.run, no async test; Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.agent
class AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None
    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f"{request.task_id}-{uuid4().hex}"), built in __init__; the run's own folder is &lt;worktree>.tmp/&lt;task id>-&lt;uuid hex>)
    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported
    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder
    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize
Module hscaffold.engine.orchestrator.run.agent.factory.factory
class AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used

Types used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.

### <a id="k08"></a>K08: Tests of the heavy slot of a parent, the end-to-end lock and the done check's scratch folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/slot/test_parent.py`
- `tests/module/ticket/done/check/lock/test_lock.py`
- `tests/module/ticket/done/check/gate/test_end.py`
- `tests/module/ticket/done/check/gate/test_temporary.py`
- `tests/module/ticket/done/check/tree/test_scratch.py`
- `tests/module/ticket/done/check/gate/factory/test_factory.py`
- `tests/model/module/ticket/done/step/test_step.py`

**Done when:** The files follow AGENT.md's test rules and `uv run ruff check tests/module/ticket/done/check tests/model/module/ticket/done/step` passes. The new tests fail only because the pinned interface is not built yet.

**Brief:**

Write the tests of the heavy checks of the done check before the code.

Specifications: REQ-T06-31 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

tests/module/ticket/done/check/ already holds 5 Python files: put nothing new there, only in its sub-folders as listed. Reuse tests/module/ticket/done/check/gate/helpers.py by its full path, without changing it.

What to write:
- slot/test_parent.py, TestHeavySlotParent: with environment {HSCAFFOLD_HEAVY_SLOT: &lt;path>} the slot is held at once, takes no lock file and release() leaves the parent's lock; a child Python process started with the environment apply() gives, while the parent holds every slot, takes its slot at once instead of waiting; take_within(0.2) returns False when every slot is held by another instance and True when one is free.
- lock/test_lock.py, TestEndToEndLock: try_take/release; a second lock of the folder cannot take it while the first holds it; take(slot) takes the heavy slot first when it is not held, so the lock is never held without the slot; the lock of a killed holder is free again.
- gate/test_end.py, TestDoneGateEndToEnd: two gates on one slot folder with 2 slots, each with an e2e step (a Python command that records its start and end times in a file), run at once with asyncio.gather: both hold a heavy slot, their e2e steps never overlap; a gate with no e2e step takes no end-to-end lock; after close neither lock is held.
- gate/test_temporary.py, TestDoneGateTemporary: the commands of a gate built with a ScratchFolder see TEMP, TMP and TMPDIR set to it and HSCAFFOLD_HEAVY_SLOT set while a heavy step runs; a pytest run of a tiny suite started as a step writes its base temporary folder under the scratch folder; killing that run half-way, then running the gate again, leaves nothing in tempfile.gettempdir() (list it before and after); a gate with no e2e step and no scratch gives the same verdicts as today.
- tree/test_scratch.py, TestDoneTreeScratch: the scratch folder is beside the tree, created by build and removed by remove, even when build fails half-way.
- gate/factory/test_factory.py (existing): add that lock and scratch are passed on.
- tests/model/module/ticket/done/step/test_step.py (existing): add that end_to_end is True for a command named e2e and False otherwise.

Rules: AGENT.md Tests; asyncio.run; Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot
class HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
    ENVIRONMENT_KEY: ClassVar[str] = "HSCAFFOLD_HEAVY_SLOT"
    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)
    @property held -> bool                   # True when this instance took a slot or parent_held
    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today
    def release(self) -> None                 # no-op when parent_held or nothing taken
    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise
    async def take(self) -> None              # as today
    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)

Module hscaffold.module.ticket.done.check.lock.lock
class EndToEndLock
    FILE_NAME: ClassVar[str] = "end-to-end.lock"
    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing
    @property held -> bool
    def try_take(self) -> bool
    def release(self) -> None                         # no-op unless held
    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot

Module hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:
    END_TO_END_NAME: ClassVar[str] = "e2e"
    @property end_to_end -> bool    # command.name == END_TO_END_NAME

Module hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:
    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens

Module hscaffold.module.ticket.done.check.gate.gate
class DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None
    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply
    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot
Module hscaffold.module.ticket.done.check.gate.factory.factory
class DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.
Module hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.

Types used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.

### <a id="k09"></a>K09: Tests of the hand-back check that gives up its wait for a heavy slot

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/check/test_slot.py`

**Done when:** The file follows AGENT.md's test rules and `uv run ruff check tests/module/rule/hook/check` passes. It fails only because the pinned interface is not built yet.

**Brief:**

Write the tests of the hand-back hook's heavy checks before the code.

Specifications: REQ-T06-31 criteria 1, 3 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

What to write: tests/module/rule/hook/check/test_slot.py, one class TestCheckTouchedHookSlot, built like test_touched.py (reuse tests/module/rule/hook/check/helpers.py by its full path, without changing it): a real Git repository with a linked worktree, a HookSet with one heavy check (a Python command that writes a marker file). Cover: with a free slot the heavy check runs and the slot is free again after the decision; with every slot held by another HeavySlot and hand_back_wait_s=1, the decision allows, runs no command (no marker), and holds the note "&lt;name> left to the done check: no heavy-work slot within 1 s."; with orchestrator.hand-back-wait-s written in the worktree's harness.yaml that value is used when the hook is given none; with HSCAFFOLD_HEAVY_SLOT in the environment (a parent holds a slot) the heavy check runs at once without waiting; light checks behave as today. Use asyncio.run, no mocks.

The folder holds 4 Python files; this adds the fifth, the limit.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.check.check
class CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None
    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(&lt;common Git directory of the worktree> / "hscaffold" / "slot"), with await slot.take_within(wait)
    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)
    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end
    # not taken in time: no command runs for it, the note f"{check.name} left to the done check: no heavy-work slot within {wait} s." is added and the decision allows
    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait

Types used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = "HSCAFFOLD_HEAVY_SLOT", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).

### <a id="k10"></a>K10: Tests of the scratch-file and no-background-restart instructions of the worker and integrator templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/document/template/test_instruction.py`

**Done when:** The file follows AGENT.md's test rules and `uv run ruff check tests/module/document/template` passes. The sentence checks fail only because the templates do not hold the instructions yet.

**Brief:**

Write the test that the prompt templates of the worker and of the integrator hold the two new instructions, before the templates change.

Specifications: REQ-T06-31 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

What to write: tests/module/document/template/test_instruction.py, one class TestRunTemplateInstructions. Find the templates as tests/module/document/template/test_plain.py does (Path(hscaffold.__file__).parent / "conf" / "templates"). Parametrise on ticket/run/worker.md and ticket/run/integrator.md and check that each file's text holds each of the two sentences of the interface, each on one line. Also check that every {{placeholder}} each template holds today (read both templates now and list them in the test as a ClassVar or a parametrisation) is still there. Do not change test_plain.py.

The folder holds 4 Python files; this adds the fifth, the limit. Rules: AGENT.md Tests (one Test&lt;Subject> class, sentence names, no __init__.py).

Interface (the tests and the code meet on it): No Python module is created: the contract is the text of two Markdown templates.
Files: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.
Each holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:
    1. "Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you."
    2. "When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again."
Every {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.

### <a id="k11"></a>K11: Build the orchestrator.throttle section and orchestrator.hand-back-wait-s

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K14](#k14), [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/throttle/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/throttle/config.py`
- `src/hscaffold/model/core/config/orchestrator/throttle/exception/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/throttle/exception/orchestrator_throttle_config_exceptions.py`
- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the configuration the throttle and the hand-back check read, so that the tests of K01 pass.

Specifications: REQ-T06-28 criteria 1, 2, 3, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), layout docs/specs/03-technical/repository-layout.md.

Write OrchestratorThrottleConfig as the other sub-sections of model/core/config are written (RuleHooksConfig of rule/hook/config.py is a model): HarnessSection, Field(description=...), a validator per field raising its own exception with the message shape of AGENT.md ("Invalid orchestrator.throttle.max-running: {value!r}." then "Must be ..."). Add throttle and hand_back_wait_s to OrchestratorConfig, and leave both out of its dump while None so that today's harness.yaml and its tests are unchanged (D47). The keys and defaults are Proposed in REQ-T06-28 and REQ-T06-31, and are used as written. Models never log and import only hscaffold.model and hscaffold.core.exception.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.throttle.config
class OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case
    SECTION: ClassVar[str] = "orchestrator.throttle"
    MAX_RUNNING_MIN: ClassVar[int] = 0
    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0
    START_WINDOW_S_MIN: ClassVar[int] = 1
    MAX_HOLD_S_MIN: ClassVar[int] = 1
    WAIT_LIMIT_S_MIN: ClassVar[int] = 1
    max_running: int = 10             # key max-running, 0 means no cap
    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap
    start_window_s: int = 60          # key start-window-s
    max_hold_s: int = 7200            # key max-hold-s
    wait_limit_s: int = 1500          # key wait-limit-s
    validate_&lt;field>(mode="before") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception
    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig
        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.

Module hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:
    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception
    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)
    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)

Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:
    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200
    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1
    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None
    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None
    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None
New in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:
    SEOrchestratorConfigInvalidHandBackWait
    SEOrchestratorConfigInvalidThrottle

### <a id="k12"></a>K12: Build the throttle models and the hold's met-by

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K14](#k14), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/limit/throttle/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/slot.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/throttle_slot_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/wait/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/wait/enums.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/wait/wait.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/wait/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/wait/exception/throttle_wait_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/state/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/state/state.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/state/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/state/exception/throttle_state_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/limit/credit/hold/hold.py`
- `src/hscaffold/model/engine/orchestrator/limit/credit/hold/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/limit/credit/hold/exception/credit_hold_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/limit -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the models of the machine throttle, one folder per entity, and add who met a rate limit to CreditHold, so that the tests of K02 pass.

Specifications: REQ-T06-28 criteria 4, 5, 7 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), layout docs/specs/03-technical/repository-layout.md (model/ mirrors engine/orchestrator/limit/).

Write them as the credit models beside them are written (model/engine/orchestrator/limit/credit/grant, hold, wait): Pydantic, extra=forbid, frozen, kebab-case aliases, a validator per field raising its own exception, enums in enums.py with @unique and Attributes:, exceptions grouped with their base first and re-exported. Models never log. ThrottleState.lines() only formats its figures: no report or command is built here (T9.54 builds the report).

Interface (the tests and the code meet on it): All models: pydantic BaseModel, model_config extra="forbid", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_&lt;field>(mode="before") raising the field's own exception; datetimes must be timezone-aware.

Module hscaffold.model.engine.orchestrator.limit.throttle.slot.slot
class ThrottleSlot(BaseModel)
    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken
    repository: str                 # the key of the repository, stripped, non-empty
    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given
    task: str                       # stripped, non-empty
    taken_at: datetime              # aware
    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle
    warning: Optional[str] = None   # stripped, non-empty when given
    @model_validator(mode="after"): forced=True without a warning raises SEThrottleSlotInvalidWarning
Module hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):
    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.

Module hscaffold.model.engine.orchestrator.limit.throttle.wait.enums
@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = "rate-limited", RUNNING_FULL = "running-full", STARTS_SPENT = "starts-spent"
Module hscaffold.model.engine.orchestrator.limit.throttle.wait.wait
class ThrottleWait(BaseModel)
    task: str                         # stripped, non-empty
    reason: ThrottleWaitReason
    since: datetime                   # aware, when the task first waited
    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED
    @property summary -> str          # "&lt;task> waits since &lt;HH:MM:SS>: &lt;why>.", why = "the agents running are at their cap" | "the starts of the window are spent" | "rate limited until &lt;HH:MM:SS>"
Module hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):
    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.

Module hscaffold.model.engine.orchestrator.limit.throttle.state.state
class ThrottleState(BaseModel)
    running: int                       # >= 0, the agents holding a slot on the machine
    max_running: int                   # >= 0, 0 means no cap
    starts: int                        # >= 0, the starts in the window
    max_starts: int                    # >= 0, 0 means no cap
    window_s: int                      # >= 1
    hold_until: Optional[datetime] = None   # aware
    hold_met_by: Optional[str] = None       # the task that met the rate limit
    waits: List[ThrottleWait] = []
    warnings: List[str] = []
    def lines(self) -> List[str]
        # ["Agents running: &lt;running> of &lt;max_running or 'no cap'>. Starts in the last &lt;window_s> s: &lt;starts> of &lt;max_starts or 'no cap'>.", then when hold_until: "Held until &lt;HH:MM:SS> UTC after a rate limit met by &lt;hold_met_by or 'an agent'>.", then each wait.summary sorted by since, then each warning]
Module hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):
    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.

Module hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:
    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy
New SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.

### <a id="k16"></a>K16: Build the run's scratch folder and a fixed command's environment

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K19](#k19), [K20](#k20), [K17](#k17), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/scratch/__init__.py`
- `src/hscaffold/engine/orchestrator/run/scratch/scratch.py`
- `src/hscaffold/engine/orchestrator/run/scratch/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/run/scratch/exception/scratch_errors.py`
- `src/hscaffold/engine/orchestrator/run/command/command.py`
- `src/hscaffold/engine/orchestrator/run/command/factory/factory.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/scratch tests/engine/orchestrator/run/command -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the folder that keeps a run's temporary files beside its tree or worktree, and let a fixed command take extra environment variables, so that the tests of K06 pass and the existing command tests still pass.

Specifications: REQ-T06-31 criteria 4, 5 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).

ScratchFolder is a plain class (no runnable), its logger last and stored. remove() logs at WARNING and never raises. FixedCommand passes os.environ updated with the given variables to its process, and does exactly today's with None (D47). The factory still builds the command, and no command is built outside it.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.scratch.scratch
class ScratchFolder
    SUFFIX: ClassVar[str] = ".tmp"
    VARIABLES: ClassVar[Tuple[str, ...]] = ("TEMP", "TMP", "TMPDIR")
    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f"{beside.name}{SUFFIX}"; path = shared when run is None, else shared / run; touches no disk; made nothing yet
    @property path -> Path
    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError
    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values
    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)
Module hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:
    SEScratchError(SEError)
    SEScratchFolderError(SEScratchError)

Module hscaffold.engine.orchestrator.run.command.command
class FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
    # the process runs with os.environ updated with environment; None keeps today's behaviour
Module hscaffold.engine.orchestrator.run.command.factory.factory
class FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.

The folder of one run: when run is given, the run's folder is shared/&lt;run>, where shared is &lt;beside>.tmp, and the runs of one worktree share shared. remove() of one instance never deletes another run's folder, never deletes a folder it did not make, and removes shared only when it made it and it is empty, so a person's own folder beside a project root is never deleted. A folder that already existed before create() is never removed by remove(). create() retries once because a sibling run may remove shared at the same moment.

### <a id="k18"></a>K18: Build the heavy slot of a parent, the end-to-end lock and the end-to-end step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K19](#k19), [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/slot/slot.py`
- `src/hscaffold/module/ticket/done/check/lock/__init__.py`
- `src/hscaffold/module/ticket/done/check/lock/lock.py`
- `src/hscaffold/model/module/ticket/done/step/step.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/slot tests/module/ticket/done/check/lock tests/model/module/ticket/done/step -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make a heavy check never wait for a slot its own parent holds, build the repository's one end-to-end lock, and tell an end-to-end step apart, so that the slot, lock and step tests of K08 pass (tests/module/ticket/done/check/slot, tests/module/ticket/done/check/lock, tests/model/module/ticket/done/step).

Specifications: REQ-T06-31 criteria 1 and 2 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): the slots are lock files of the Git directory that the system releases when a process dies, UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

The slot passes itself to the children through HSCAFFOLD_HEAVY_SLOT (apply). A slot built where that variable is set counts as held and takes and releases nothing. EndToEndLock is a FileLock of the slot folder and is always taken after a heavy slot. The end-to-end step is the pack command named e2e, which the language packs already use for Playwright. Keep the file shape of AGENT.md (banners, sync before async, docstrings, lazy logs). Models never log.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot
class HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
    ENVIRONMENT_KEY: ClassVar[str] = "HSCAFFOLD_HEAVY_SLOT"
    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)
    @property held -> bool                   # True when this instance took a slot or parent_held
    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today
    def release(self) -> None                 # no-op when parent_held or nothing taken
    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise
    async def take(self) -> None              # as today
    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)

Module hscaffold.module.ticket.done.check.lock.lock
class EndToEndLock
    FILE_NAME: ClassVar[str] = "end-to-end.lock"
    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing
    @property held -> bool
    def try_take(self) -> bool
    def release(self) -> None                         # no-op unless held
    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot

Module hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:
    END_TO_END_NAME: ClassVar[str] = "e2e"
    @property end_to_end -> bool    # command.name == END_TO_END_NAME

Module hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:
    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens

Module hscaffold.module.ticket.done.check.gate.gate
class DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None
    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply
    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot
Module hscaffold.module.ticket.done.check.gate.factory.factory
class DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.
Module hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.

Types used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.

### <a id="k21"></a>K21: Tell workers where scratch files go and never to restart a check in the background

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K10](#k10) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/ticket/run/worker.md`
- `src/hscaffold/conf/templates/ticket/run/integrator.md`

**Done when:** Both templates hold the two instructions, and `uv run pytest tests/module/document/template -n 2`, `uv run pytest tests/convention -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass.

**Brief:**

Add two short instructions to the prompt templates of the worker and of the integrator (the agents that write and fix a ticket's code), so that the test of K10 (tests/module/document/template/test_instruction.py) passes:
1. Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.
2. When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.

Specifications: REQ-T06-31 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Keep every {{placeholder}} as it is, write in plain British English with no em dash, and change nothing else. These are Markdown templates in conf/templates/&lt;owner>/ (AGENT.md, Data names). No Python changes.

Interface (the tests and the code meet on it): No Python module is created: the contract is the text of two Markdown templates.
Files: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.
Each holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:
    1. "Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you."
    2. "When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again."
Every {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.

### <a id="k13"></a>K13: Build the credit check's active hold and the hold never lengthened

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K12](#k12) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/limit/credit/check.py`

**Done when:** `uv run pytest tests/engine/orchestrator/limit/credit -n 2`, `uv run pytest tests/e2e/parity/progress/test_throttle.py -k rate_limit -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Change CreditCheck so that the throttle can read the hold of a provider, and so that an answer met during a hold does not lengthen it, so that the tests of K03 pass and the existing credit tests still pass.

Specifications: REQ-T06-28 criterion 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md): a running agent is never stopped.

Keep the class's shape (banners, sync before async, docstrings with Args/Returns/Raises, lazy logs, ERROR before each raise). active_hold works under the ledger lock only when hold.json exists. report_rate_limit keeps met_by = task in the hold it writes.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:
    def active_hold(self, provider: str) -> Optional[CreditHold]
        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold
    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold
        # outside an active hold: as today, the new hold's met_by = task
        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)
        # raises SECreditDelayError for a bad delay, as today
Model hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).

### <a id="k14"></a>K14: Build the throttle ledger, its errors and the settings reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K11](#k11), [K12](#k12) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/limit/throttle/__init__.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/exception/throttle_errors.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/ledger/__init__.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/ledger/ledger.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/setting/__init__.py`
- `src/hscaffold/engine/orchestrator/limit/throttle/setting/setting.py`

**Done when:** `uv run pytest tests/engine/orchestrator/limit/throttle/ledger tests/engine/orchestrator/limit/throttle/setting -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the shared disk state of the machine throttle and the reader of a repository's settings, so that the tests of K04 pass.

Specifications: REQ-T06-28 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): a slot is a lock the system releases when its process dies, BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), layout docs/specs/03-technical/repository-layout.md (the limits are in engine/orchestrator/limit/).

Write ThrottleLedger the way CreditLedger (engine/orchestrator/limit/credit/ledger/ledger.py) is written: FileLock of hscaffold.core.file.lock.lock for the ledger lock, one lock per slot held by its holder and probed to tell a dead holder, atomic writes through a temporary file of the same folder and os.replace, files opened with encoding="utf-8". A release from another process (a hand stop) removes only the slot's json, never a lock file held open by another process, so that it works on Windows. ThrottleSettingsReader uses HarnessConfigFile of hscaffold.core.config.file and never raises. Errors subclass SEError and are logged at ERROR before each raise.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:
    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)
    SEThrottleFolderError(SEThrottleError)

Module hscaffold.engine.orchestrator.limit.throttle.ledger.ledger
class ThrottleLedger
    LOCK_TIMEOUT_S: ClassVar[float] = 10.0
    LEDGER_LOCK_NAME: ClassVar[str] = "throttle.lock"
    SLOTS_NAME: ClassVar[str] = "slots"
    SETTINGS_NAME: ClassVar[str] = "settings"
    STARTS_NAME: ClassVar[str] = "starts.json"
    JSON_SUFFIX: ClassVar[str] = ".json"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk
    @property folder -> Path
    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError
    def unlock(self) -> None      # no-op when not held
    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/&lt;id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file
    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/&lt;id>.lock held by this process, then writes slots/&lt;id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails
    def remove_slot(self, slot_id: str) -> bool      # removes slots/&lt;id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent
    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json
    def add_start(self, moment: datetime) -> None
    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/&lt;first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life
    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped
    Notes: the caller holds lock() around a read and the writes that follow it.

Module hscaffold.engine.orchestrator.limit.throttle.setting.setting
class ThrottleSettingsReader
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]
        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises

Models used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).

### <a id="k19"></a>K19: Run the done check's end-to-end step under its lock, with its temporary files beside the tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K16](#k16), [K18](#k18) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/gate/gate.py`
- `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`
- `src/hscaffold/module/ticket/done/check/tree/tree.py`
- `src/hscaffold/module/ticket/done/check/check.py`

**Done when:** `uv run pytest tests/module/ticket/done -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make the done check take the end-to-end lock only inside its heavy slot, give its commands the slot's and the scratch folder's environment, and keep the scratch folder beside the clean tree and remove it with the tree, so that the gate, factory and tree tests of K08 pass and every existing done-check test still passes.

Specifications: REQ-T06-31 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

A project whose checks hold no e2e step, run on a machine with room, keeps today's steps and verdicts (D47). Keep DoneGate an AsyncRunnable built only by DoneGateFactory. close() releases the lock, then the slot, and is safe after a failed initialize. The tree's scratch folder is removed in remove() whatever happens, as the tree is.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot
class HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
    ENVIRONMENT_KEY: ClassVar[str] = "HSCAFFOLD_HEAVY_SLOT"
    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)
    @property held -> bool                   # True when this instance took a slot or parent_held
    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today
    def release(self) -> None                 # no-op when parent_held or nothing taken
    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise
    async def take(self) -> None              # as today
    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)

Module hscaffold.module.ticket.done.check.lock.lock
class EndToEndLock
    FILE_NAME: ClassVar[str] = "end-to-end.lock"
    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing
    @property held -> bool
    def try_take(self) -> bool
    def release(self) -> None                         # no-op unless held
    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot

Module hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:
    END_TO_END_NAME: ClassVar[str] = "e2e"
    @property end_to_end -> bool    # command.name == END_TO_END_NAME

Module hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:
    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens

Module hscaffold.module.ticket.done.check.gate.gate
class DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None
    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply
    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot
Module hscaffold.module.ticket.done.check.gate.factory.factory
class DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.
Module hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.

Types used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.

### <a id="k20"></a>K20: Let the hand-back check wait for a heavy slot and give up its wait

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K11](#k11), [K16](#k16), [K18](#k18) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/check/check.py`
- `tests/module/rule/hook/check/test_touched.py`

**Done when:** `uv run pytest tests/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make the check-touched hook run a heavy check inside a heavy slot it waits for at most orchestrator.hand-back-wait-s, and otherwise run no command, let the worker go with a note and leave the check to the done check, so that the tests of K09 pass and the existing hook tests still pass.

Specifications: REQ-T06-31 criteria 1, 3 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

The common Git directory of a linked worktree is found with Git (rev-parse --git-common-dir, which the hook already asks for in worktree()). The hand-back wait is read from the worktree top's harness.yaml with HarnessConfigFile of hscaffold.core.config.file, falling back to the default on a missing or unusable file, never failing. Light checks and their messages stay as they are (D47). Update the class's Notes: the bullet that says hooks have no heavy-work slot no longer holds. Never log a command's output or a changed path.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.check.check
class CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None
    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(&lt;common Git directory of the worktree> / "hscaffold" / "slot"), with await slot.take_within(wait)
    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)
    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end
    # not taken in time: no command runs for it, the note f"{check.name} left to the done check: no heavy-work slot within {wait} s." is added and the decision allows
    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait

Types used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = "HSCAFFOLD_HEAVY_SLOT", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).

### <a id="k23"></a>K23: Write and update the READMEs of the models and the configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/limit/throttle/README.md`
- `src/hscaffold/model/engine/orchestrator/limit/credit/README.md`
- `src/hscaffold/model/engine/orchestrator/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/README.md`
- `src/hscaffold/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/limit/throttle`, `--folder src/hscaffold/model/engine/orchestrator/limit/credit`, `--folder src/hscaffold/model/engine/orchestrator` and `--folder src/hscaffold/model/core/config` each print nothing (and model and src/hscaffold too, unless they are containers).

**Brief:**

Write the README of the new model package and update those above it, in the shape of the readme skill (.claude/skills/readme/), using model/engine/orchestrator/limit/credit/README.md as the model.

- src/hscaffold/model/engine/orchestrator/limit/throttle/README.md (new): the models ThrottleSlot, ThrottleWait with ThrottleWaitReason, and ThrottleState with lines(), and their exceptions. Give a table of folders and entities, the specifications they deliver, how they work, a Mermaid diagram, the structure tree, testing and related documentation. Note that the orchestrator.throttle keys are Proposed in REQ-T06-28.
- src/hscaffold/model/engine/orchestrator/limit/credit/README.md: CreditHold's new met_by.
- src/hscaffold/model/engine/orchestrator/README.md: list limit/throttle/.
- src/hscaffold/model/core/config/README.md: the orchestrator.throttle section (OrchestratorThrottleConfig, its keys, defaults and stricter()) and orchestrator.hand-back-wait-s, both Proposed and left out of harness.yaml while unset.
- src/hscaffold/model/README.md and src/hscaffold/README.md: add a line for the new package only where they list such packages. Leave a container README as it is.

No .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, working relative links.

### <a id="k15"></a>K15: Build the machine throttle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K13](#k13), [K14](#k14) | [K17](#k17), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/limit/throttle/throttle.py`

**Done when:** `uv run pytest tests/engine/orchestrator/limit -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build MachineThrottle, the one cap on the agents running and on the agents started per window, shared by every session, run and repository of the machine, so that the tests of K05 pass.

Specifications: REQ-T06-28 criteria 1 to 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md): a running agent is never stopped, D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).

Write it the way CreditCheck is written (a plain class, no runnable, ClassVar constants, logger last and stored, sync public methods before the async take, Google docstrings, lazy logs, no print). The decision of try_take works under the ledger lock. take() never raises and never blocks the work by the throttle's own failure. With config None it writes nothing in the throttle folder, and the credit hold still applies. The forced start's warning is kept on the slot and in warnings, and logged at WARNING.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.throttle
class MachineThrottle
    POLL_INTERVAL_S: ClassVar[float] = 1.0
    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / ".hscaffold" / "throttle"; clock gives aware UTC time
        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)
    @property folder -> Path
    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited
    def settings(self) -> Optional[OrchestratorThrottleConfig]
        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock
    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]
        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)
        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder
        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot
        # a wait keeps the task's first since; a slot removes the task from waits
        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)
    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone
    def give_back_run(self, journal: RunJournal) -> List[str]
        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []
    def state(self) -> ThrottleState
        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings
    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot
        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=&lt;one sentence naming the task and why>) logged at WARNING and appended to warnings
    Notes: it is no runnable and never stops a running agent.

Types: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).

### <a id="k24"></a>K24: Update the READMEs of the ticket and rule modules and of the ticket models for the heavy checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K18](#k18), [K19](#k19), [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing (and module too, unless it is a container).

**Brief:**

Update the READMEs of the modules and models whose code changed, in the shape of the readme skill (.claude/skills/readme/).

- src/hscaffold/module/ticket/README.md: the done check's heavy slot is passed to its children through HSCAFFOLD_HEAVY_SLOT, so a check started by a check never waits on its parent. The one end-to-end lock (done/check/lock/, EndToEndLock) is taken only inside a heavy slot, always after it, around a step named e2e. The tree's scratch folder holds the test tools' temporary files (TEMP, TMP, TMPDIR, so pytest's base temporary folder too) and is removed with the tree. Add the new folder to the structure tree.
- src/hscaffold/module/rule/README.md: the check-touched hook now runs a heavy check inside a heavy slot it waits for at most orchestrator.hand-back-wait-s (1,200 s by default, Proposed), then leaves it to the done check with a note.
- src/hscaffold/model/module/ticket/README.md: DoneStep (done/step/step.py) gains END_TO_END_NAME ("e2e") and the end_to_end property, which tells the done check's end-to-end step apart.
- src/hscaffold/module/README.md: only where it describes these behaviours. Leave a container README as it is.

No .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, working relative links.

### <a id="k17"></a>K17: Put the throttle and the scratch folder in front of every agent run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K15](#k15), [K16](#k16) | [K22](#k22), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/agent.py`
- `src/hscaffold/engine/orchestrator/run/agent/factory/factory.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent -n 2`, `uv run pytest tests/e2e/parity/progress/test_throttle.py -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make every agent the engine starts take a throttle slot and a start before it runs, give the slot back however it ends, and work with TEMP, TMP and TMPDIR set to a scratch folder of its own run, &lt;worktree>.tmp/&lt;task id>-&lt;uuid hex>, the uuid made in __init__, so that the tests of K07 pass, including the two parity tests of tests/e2e/parity/progress/test_throttle.py, and every existing agent test still passes.

Specifications: REQ-T06-28 criteria 1, 2, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

Keep AgentRun an AsyncRunnable with only initialize, run and close. close must be safe after a failed or partial initialize. The throttle is built in the factory's create(), never in src/ outside a factory. src/ never passes a logger when it builds a class. The prompt and the output are never logged.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.agent
class AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None
    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f"{request.task_id}-{uuid4().hex}"), built in __init__; the run's own folder is &lt;worktree>.tmp/&lt;task id>-&lt;uuid hex>)
    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported
    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder
    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize
Module hscaffold.engine.orchestrator.run.agent.factory.factory
class AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used

Types used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.

### <a id="k22"></a>K22: Update the READMEs of the engine for the throttle and the scratch folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/engine/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` prints nothing unless engine is a container.

**Brief:**

Update the READMEs of the code the ticket changed in engine/, in the shape of the readme skill (.claude/skills/readme/): status, prose of how it works, Mermaid diagram, structure tree, testing, related documentation.

- src/hscaffold/engine/orchestrator/README.md: describe the machine throttle of engine/orchestrator/limit/throttle/ (MachineThrottle, ThrottleLedger, ThrottleSettingsReader and their errors): the shared folder ~/.hscaffold/throttle, the slot and start caps, the stricter settings of every live repository, the release however an agent ends (holder death, max hold, give_back_run from a run's journal), the hold of the credit check (active_hold, a hold never lengthened, met_by), the forced start past the wait limit. Also cover AgentRun taking its slot in initialize and giving it back in close, AgentRunFactory's throttle argument, ScratchFolder of run/scratch/ (a run's own folder inside &lt;worktree>.tmp, what each run removes, and the empty shared folder that may remain when its creator closes first), and FixedCommand's environment. Add the new folders to the structure tree, and add a short usage example.
- src/hscaffold/engine/README.md: add the new classes to its class tables, unless the file is a container README (one with no project of its own above other READMEs), in which case leave it.

No .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, every link relative and working. In src/hscaffold/engine/orchestrator/README.md, the section on the scratch folder (around lines 581 to 596) describes ScratchFolder as K16 now builds it: ScratchFolder(beside, run=None, logger=None) makes a folder of its own for each run beside the worktree, create() records what it made, remove() deletes only what this instance made and never a folder it did not make, and AgentRun builds one per run with run=f"{task_id}-{uuid4().hex}", while DoneTree keeps ScratchFolder(self.path) with no run and removes it with the tree.

### <a id="k25"></a>K25: Turn the parity rows to carried and update the conf and test READMEs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K17](#k17), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`
- `src/hscaffold/conf/README.md`
- `tests/e2e/README.md`
- `tests/README.md`

**Done when:** `uv run pytest tests/e2e/parity -n 2` passes with no xfail left in tests/e2e/parity/progress/test_throttle.py, the two rows read `carried`, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.

**Brief:**

Record what the ticket carries over from the bootstrap harness.

- docs/technical/parity.md: turn the rows `TKT-35` (test TestThrottleParity.test_the_starts_of_a_minute_are_capped) and `.claude/hooks/throttle.py` (test TestThrottleParity.test_an_agent_is_not_started_while_the_provider_is_held) of the checklist from `failing` to `carried`, fill their other columns as the carried rows beside them are filled, and remove their two lines from the list of what the engine lacks. Leave the row `TKT-27`, which is already carried, and every other row as they are. Say in the TKT-35 row that the starts are capped by orchestrator.throttle.max-starts-per-minute (REQ-T06-28), not by the credit budget.
- src/hscaffold/conf/README.md: mention the two new instructions of the worker and integrator templates (scratch files and checks never restarted in the background), only where it describes the templates.
- tests/e2e/README.md and tests/README.md: update the lines on the parity rows of the throttle and on the new test folders (tests/engine/orchestrator/limit/throttle/, tests/module/ticket/done/check/lock/, tests/engine/orchestrator/run/agent/agent/, tests/engine/orchestrator/run/scratch/) only where they list such folders. Leave a container README as it is.

Specifications to link: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). No .graphify/ folder is changed. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the orchestrator.throttle section and orchestrator.hand-back-wait-s",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/throttle/test_config.py",
      "tests/model/core/config/orchestrator/test_config.py"
    ],
    "brief": "Write the tests of the new configuration of the machine throttle and of the hand-back wait, before the code.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 3, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), the layout in docs/specs/03-technical/repository-layout.md.\n\nWhat to write:\n- tests/model/core/config/orchestrator/throttle/test_config.py: one class TestOrchestratorThrottleConfig with the six model tests of AGENT.md (test_defaults: 10, 10, 60, 7200, 1500; test_full_valid_construction with kebab-case keys; test_none_becomes_the_default; test_rejects_bad_values parametrised on bool, str, float and values below each _MIN, each raising its own exception; test_rejects_unknown_keys; test_round_trip), plus tests of stricter(): the smallest cap that is not 0 (0 and 4 give 4, 0 and 0 give 0, 3 and 5 give 3), the longest start_window_s, max_hold_s and wait_limit_s, and that the operands are unchanged.\n- tests/model/core/config/orchestrator/test_config.py (existing, TestOrchestratorConfig): add tests that throttle stays None and is left out of the dump when absent, that a mapping under throttle becomes an OrchestratorThrottleConfig, that a non-mapping raises SEOrchestratorConfigInvalidThrottle, that hand-back-wait-s is read, left out of the dump while None, refused below 1 or as bool with SEOrchestratorConfigInvalidHandBackWait, and that effective_hand_back_wait_s gives 1200 when absent. Keep every existing test unchanged: today's dump is unchanged when the keys are absent (D47).\n\nRules: AGENT.md Tests (one Test<Subject> class per file, sentence names, pytest.raises of the exact exception, no __init__.py, no mocks). Import exceptions from their package.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.throttle.config\nclass OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case\n    SECTION: ClassVar[str] = \"orchestrator.throttle\"\n    MAX_RUNNING_MIN: ClassVar[int] = 0\n    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0\n    START_WINDOW_S_MIN: ClassVar[int] = 1\n    MAX_HOLD_S_MIN: ClassVar[int] = 1\n    WAIT_LIMIT_S_MIN: ClassVar[int] = 1\n    max_running: int = 10             # key max-running, 0 means no cap\n    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap\n    start_window_s: int = 60          # key start-window-s\n    max_hold_s: int = 7200            # key max-hold-s\n    wait_limit_s: int = 1500          # key wait-limit-s\n    validate_<field>(mode=\"before\") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception\n    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig\n        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.\n\nModule hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:\n    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception\n    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)\n\nModule hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:\n    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200\n    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1\n    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None\n    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None\n    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None\nNew in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:\n    SEOrchestratorConfigInvalidHandBackWait\n    SEOrchestratorConfigInvalidThrottle",
    "done_when": "Both files exist, follow AGENT.md's test rules and `uv run ruff check tests/model/core/config/orchestrator` passes. They fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.model.core.config.orchestrator.throttle.config\nclass OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case\n    SECTION: ClassVar[str] = \"orchestrator.throttle\"\n    MAX_RUNNING_MIN: ClassVar[int] = 0\n    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0\n    START_WINDOW_S_MIN: ClassVar[int] = 1\n    MAX_HOLD_S_MIN: ClassVar[int] = 1\n    WAIT_LIMIT_S_MIN: ClassVar[int] = 1\n    max_running: int = 10             # key max-running, 0 means no cap\n    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap\n    start_window_s: int = 60          # key start-window-s\n    max_hold_s: int = 7200            # key max-hold-s\n    wait_limit_s: int = 1500          # key wait-limit-s\n    validate_<field>(mode=\"before\") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception\n    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig\n        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.\n\nModule hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:\n    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception\n    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)\n\nModule hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:\n    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200\n    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1\n    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None\n    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None\n    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None\nNew in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:\n    SEOrchestratorConfigInvalidHandBackWait\n    SEOrchestratorConfigInvalidThrottle",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the throttle models and of the hold's met-by",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py",
      "tests/model/engine/orchestrator/limit/throttle/wait/test_wait.py",
      "tests/model/engine/orchestrator/limit/throttle/wait/test_enums.py",
      "tests/model/engine/orchestrator/limit/throttle/state/test_state.py",
      "tests/model/engine/orchestrator/limit/credit/hold/test_hold.py"
    ],
    "brief": "Write the tests of the models of the machine throttle and of who met a rate limit, before the code.\n\nSpecifications: REQ-T06-28 criteria 4, 5, 7 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).\n\nWhat to write:\n- One Test<Model> class per file with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) for ThrottleSlot, ThrottleWait and ThrottleState. Add: a naive datetime is refused; forced=True without a warning is refused with SEThrottleSlotInvalidWarning; ThrottleWait.summary names the task, the time it waits since and why for each reason; ThrottleState.lines() opens with the running and the starts figures (\"no cap\" for 0), then the hold line with who met it when held, then one line per wait sorted by since, then each warning.\n- test_enums.py: one TestEnums class checking the ThrottleWaitReason values are kebab-case and unique.\n- tests/model/engine/orchestrator/limit/credit/hold/test_hold.py (existing TestCreditHold): add met_by (key met-by) defaults to None, is stripped, empty is refused with SECreditHoldInvalidMetBy, and round-trips; keep the existing tests.\n\nRules: AGENT.md Tests and Pydantic models; import exceptions from their package; no __init__.py.\n\nInterface (the tests and the code meet on it): All models: pydantic BaseModel, model_config extra=\"forbid\", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_<field>(mode=\"before\") raising the field's own exception; datetimes must be timezone-aware.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel)\n    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken\n    repository: str                 # the key of the repository, stripped, non-empty\n    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given\n    task: str                       # stripped, non-empty\n    taken_at: datetime              # aware\n    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle\n    warning: Optional[str] = None   # stripped, non-empty when given\n    @model_validator(mode=\"after\"): forced=True without a warning raises SEThrottleSlotInvalidWarning\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):\n    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.enums\n@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = \"rate-limited\", RUNNING_FULL = \"running-full\", STARTS_SPENT = \"starts-spent\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.wait\nclass ThrottleWait(BaseModel)\n    task: str                         # stripped, non-empty\n    reason: ThrottleWaitReason\n    since: datetime                   # aware, when the task first waited\n    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED\n    @property summary -> str          # \"<task> waits since <HH:MM:SS>: <why>.\", why = \"the agents running are at their cap\" | \"the starts of the window are spent\" | \"rate limited until <HH:MM:SS>\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):\n    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.state\nclass ThrottleState(BaseModel)\n    running: int                       # >= 0, the agents holding a slot on the machine\n    max_running: int                   # >= 0, 0 means no cap\n    starts: int                        # >= 0, the starts in the window\n    max_starts: int                    # >= 0, 0 means no cap\n    window_s: int                      # >= 1\n    hold_until: Optional[datetime] = None   # aware\n    hold_met_by: Optional[str] = None       # the task that met the rate limit\n    waits: List[ThrottleWait] = []\n    warnings: List[str] = []\n    def lines(self) -> List[str]\n        # [\"Agents running: <running> of <max_running or 'no cap'>. Starts in the last <window_s> s: <starts> of <max_starts or 'no cap'>.\", then when hold_until: \"Held until <HH:MM:SS> UTC after a rate limit met by <hold_met_by or 'an agent'>.\", then each wait.summary sorted by since, then each warning]\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):\n    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.\n\nModule hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:\n    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy\nNew SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.",
    "done_when": "The files exist, follow AGENT.md's test rules and `uv run ruff check tests/model/engine/orchestrator/limit` passes. They fail only because the pinned interface is not built yet.",
    "interface": "All models: pydantic BaseModel, model_config extra=\"forbid\", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_<field>(mode=\"before\") raising the field's own exception; datetimes must be timezone-aware.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel)\n    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken\n    repository: str                 # the key of the repository, stripped, non-empty\n    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given\n    task: str                       # stripped, non-empty\n    taken_at: datetime              # aware\n    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle\n    warning: Optional[str] = None   # stripped, non-empty when given\n    @model_validator(mode=\"after\"): forced=True without a warning raises SEThrottleSlotInvalidWarning\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):\n    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.enums\n@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = \"rate-limited\", RUNNING_FULL = \"running-full\", STARTS_SPENT = \"starts-spent\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.wait\nclass ThrottleWait(BaseModel)\n    task: str                         # stripped, non-empty\n    reason: ThrottleWaitReason\n    since: datetime                   # aware, when the task first waited\n    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED\n    @property summary -> str          # \"<task> waits since <HH:MM:SS>: <why>.\", why = \"the agents running are at their cap\" | \"the starts of the window are spent\" | \"rate limited until <HH:MM:SS>\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):\n    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.state\nclass ThrottleState(BaseModel)\n    running: int                       # >= 0, the agents holding a slot on the machine\n    max_running: int                   # >= 0, 0 means no cap\n    starts: int                        # >= 0, the starts in the window\n    max_starts: int                    # >= 0, 0 means no cap\n    window_s: int                      # >= 1\n    hold_until: Optional[datetime] = None   # aware\n    hold_met_by: Optional[str] = None       # the task that met the rate limit\n    waits: List[ThrottleWait] = []\n    warnings: List[str] = []\n    def lines(self) -> List[str]\n        # [\"Agents running: <running> of <max_running or 'no cap'>. Starts in the last <window_s> s: <starts> of <max_starts or 'no cap'>.\", then when hold_until: \"Held until <HH:MM:SS> UTC after a rate limit met by <hold_met_by or 'an agent'>.\", then each wait.summary sorted by since, then each warning]\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):\n    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.\n\nModule hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:\n    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy\nNew SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the credit check's active hold and of a hold never lengthened",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/limit/credit/check/test_active.py",
      "tests/engine/orchestrator/limit/credit/check/test_check.py"
    ],
    "brief": "Write the tests of the credit check's changes before the code.\n\nSpecifications: REQ-T06-28 criterion 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).\n\nWhat to write:\n- tests/engine/orchestrator/limit/credit/check/test_active.py: one class TestCreditCheckActiveHold, with real CreditCheck instances on tmp_path and a fixed clock (a list holding the moment, as test_check.py does). Cover: no hold gives None and creates no folder; a reported hold is active for another check of the same folder until its end and None after; a report during an active hold, with or without a longer delay, changes neither until nor backoff_step and returns the current hold; the task given to report_rate_limit is kept as met_by and read back by another check; a bad provider raises SECreditGrantInvalidProvider.\n- tests/engine/orchestrator/limit/credit/check/test_check.py: rewrite only test_successive_reports_without_a_delay_back_off_up_to_the_cap so that the clock moves past each hold's end before the next report, so the back-off still doubles from 30 up to 600 s. Leave the other tests as they are.\n\nThe folder holds 4 Python files; this adds the fifth, the limit. Rules: AGENT.md Tests, no mocks, no async test (asyncio.run where needed).\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:\n    def active_hold(self, provider: str) -> Optional[CreditHold]\n        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold\n    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold\n        # outside an active hold: as today, the new hold's met_by = task\n        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)\n        # raises SECreditDelayError for a bad delay, as today\nModel hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).",
    "done_when": "Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/credit/check` passes. The new tests fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:\n    def active_hold(self, provider: str) -> Optional[CreditHold]\n        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold\n    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold\n        # outside an active hold: as today, the new hold's met_by = task\n        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)\n        # raises SECreditDelayError for a bad delay, as today\nModel hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the throttle ledger and of the settings reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/limit/throttle/ledger/test_ledger.py",
      "tests/engine/orchestrator/limit/throttle/setting/test_setting.py"
    ],
    "brief": "Write the tests of the disk state of the machine throttle and of how it reads a repository's settings, before the code.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nWhat to write:\n- test_ledger.py, class TestThrottleLedger, on tmp_path: nothing is created on construction; lock()/unlock(); a slot added is live for this ledger and for another ledger of the folder; remove_slot returns True then False; the slot of a killed child process (subprocess that adds a slot then is killed with SIGKILL on POSIX, terminate on Windows) is dropped from live_slots within one second; starts(since) keeps only the starts after since and prunes older ones; register() then live_settings() of another ledger gives the settings; the settings of an ended child process are dropped; a corrupt slot file raises SEThrottleFolderError. The child scripts load the classes by import, as tests/e2e/parity/progress/test_throttle.py does.\n- test_setting.py, class TestThrottleSettingsReader: a folder with no harness.yaml gives None; a harness.yaml without orchestrator.throttle gives None; one with it gives the section; a sub-folder finds the nearest parent's harness.yaml; an unusable harness.yaml gives None and logs a WARNING (caplog).\n\nRules: AGENT.md Tests; tests must pass on Windows, macOS and Linux (no os.geteuid, no fork-only code).\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:\n    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)\n    SEThrottleFolderError(SEThrottleError)\n\nModule hscaffold.engine.orchestrator.limit.throttle.ledger.ledger\nclass ThrottleLedger\n    LOCK_TIMEOUT_S: ClassVar[float] = 10.0\n    LEDGER_LOCK_NAME: ClassVar[str] = \"throttle.lock\"\n    SLOTS_NAME: ClassVar[str] = \"slots\"\n    SETTINGS_NAME: ClassVar[str] = \"settings\"\n    STARTS_NAME: ClassVar[str] = \"starts.json\"\n    JSON_SUFFIX: ClassVar[str] = \".json\"\n    LOCK_SUFFIX: ClassVar[str] = \".lock\"\n    TEMPORARY_SUFFIX: ClassVar[str] = \".tmp\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk\n    @property folder -> Path\n    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError\n    def unlock(self) -> None      # no-op when not held\n    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/<id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file\n    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/<id>.lock held by this process, then writes slots/<id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails\n    def remove_slot(self, slot_id: str) -> bool      # removes slots/<id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent\n    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json\n    def add_start(self, moment: datetime) -> None\n    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/<first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life\n    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped\n    Notes: the caller holds lock() around a read and the writes that follow it.\n\nModule hscaffold.engine.orchestrator.limit.throttle.setting.setting\nclass ThrottleSettingsReader\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]\n        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises\n\nModels used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).",
    "done_when": "Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/throttle` passes. They fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:\n    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)\n    SEThrottleFolderError(SEThrottleError)\n\nModule hscaffold.engine.orchestrator.limit.throttle.ledger.ledger\nclass ThrottleLedger\n    LOCK_TIMEOUT_S: ClassVar[float] = 10.0\n    LEDGER_LOCK_NAME: ClassVar[str] = \"throttle.lock\"\n    SLOTS_NAME: ClassVar[str] = \"slots\"\n    SETTINGS_NAME: ClassVar[str] = \"settings\"\n    STARTS_NAME: ClassVar[str] = \"starts.json\"\n    JSON_SUFFIX: ClassVar[str] = \".json\"\n    LOCK_SUFFIX: ClassVar[str] = \".lock\"\n    TEMPORARY_SUFFIX: ClassVar[str] = \".tmp\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk\n    @property folder -> Path\n    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError\n    def unlock(self) -> None      # no-op when not held\n    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/<id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file\n    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/<id>.lock held by this process, then writes slots/<id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails\n    def remove_slot(self, slot_id: str) -> bool      # removes slots/<id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent\n    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json\n    def add_start(self, moment: datetime) -> None\n    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/<first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life\n    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped\n    Notes: the caller holds lock() around a read and the writes that follow it.\n\nModule hscaffold.engine.orchestrator.limit.throttle.setting.setting\nclass ThrottleSettingsReader\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]\n        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises\n\nModels used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the machine throttle: caps, starts, hold, release and failure",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/limit/throttle/test_cap.py",
      "tests/engine/orchestrator/limit/throttle/test_start.py",
      "tests/engine/orchestrator/limit/throttle/test_hold.py",
      "tests/engine/orchestrator/limit/throttle/test_release.py",
      "tests/engine/orchestrator/limit/throttle/test_failure.py"
    ],
    "brief": "Write the tests of MachineThrottle before the code, one class per file. Use real throttles on tmp_path folders (throttle folder and credit folder), a fixed clock held in a list, no mocks.\n\nSpecifications: REQ-T06-28 criteria 1 to 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).\n\nWhat to write:\n- test_cap.py (TestMachineThrottleCap): with max-running 2, two throttles of two repositories on one folder: the third try waits RUNNING_FULL and passes once one gives back. Two stand-in sessions as child processes of two sample repositories each take slots and hold them: never more than the cap are live at once. Killing a holder (SIGKILL on POSIX, terminate on Windows) frees its slot within one second. A slot older than max-hold-s is not counted.\n- test_start.py (TestMachineThrottleStart): max-starts-per-minute 2 and start-window-s 60: two starts given back, the third waits STARTS_SPENT, and passes once the clock moves past the window; the window and cap are shared by two repositories.\n- test_hold.py (TestMachineThrottleHold): two repositories with different settings (3/60 and 0/120 and 5/30) get settings() equal to the stricter (smallest cap that is not 0, longest window, max hold and wait limit); a rate limit reported through one repository's CreditCheck holds the other repository's try_take with RATE_LIMITED until hold.until; a report during the hold does not lengthen it; with config None the hold still applies, and no slot or start is written (the throttle folder is not created); state() gives running, starts, the hold with met_by, then the waits, and lines() starts with the running figures.\n- test_release.py (TestMachineThrottleRelease): give_back is a no-op the second time; give_back_run with a RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal) whose ticket is the throttle's run gives back exactly the slots of its RUNNING tasks and returns their ids, leaves the slots of another run and of another repository, and a second call returns [].\n- test_failure.py (TestMachineThrottleFailure): take() past wait-limit-s (a 1 s limit, a 0.05 s poll, run with asyncio.run) returns a forced slot with a warning, logged at WARNING and listed in state().warnings; a throttle folder that is a file (so the throttle fails) makes take() return a forced slot at once and raise nothing; the throttle has no method that stops a running agent (no stop, kill, cancel).\n\nThe child scripts of a stand-in session are ClassVar strings run with sys.executable, as tests/e2e/parity/progress/test_throttle.py does. A shared fixture, if any, goes in tests/engine/orchestrator/limit/throttle/conftest.py (not in this task's files: keep fixtures inside each class instead). Tests run on Windows, macOS and Linux and leave nothing in the system's temporary folder.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n    POLL_INTERVAL_S: ClassVar[float] = 1.0\n    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / \".hscaffold\" / \"throttle\"; clock gives aware UTC time\n        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)\n    @property folder -> Path\n    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited\n    def settings(self) -> Optional[OrchestratorThrottleConfig]\n        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock\n    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]\n        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)\n        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder\n        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot\n        # a wait keeps the task's first since; a slot removes the task from waits\n        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)\n    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone\n    def give_back_run(self, journal: RunJournal) -> List[str]\n        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []\n    def state(self) -> ThrottleState\n        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings\n    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot\n        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=<one sentence naming the task and why>) logged at WARNING and appended to warnings\n    Notes: it is no runnable and never stops a running agent.\n\nTypes: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).",
    "done_when": "The five files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/limit/throttle` passes. They fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n    POLL_INTERVAL_S: ClassVar[float] = 1.0\n    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / \".hscaffold\" / \"throttle\"; clock gives aware UTC time\n        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)\n    @property folder -> Path\n    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited\n    def settings(self) -> Optional[OrchestratorThrottleConfig]\n        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock\n    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]\n        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)\n        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder\n        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot\n        # a wait keeps the task's first since; a slot removes the task from waits\n        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)\n    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone\n    def give_back_run(self, journal: RunJournal) -> List[str]\n        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []\n    def state(self) -> ThrottleState\n        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings\n    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot\n        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=<one sentence naming the task and why>) logged at WARNING and appended to warnings\n    Notes: it is no runnable and never stops a running agent.\n\nTypes: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the run's scratch folder and of a fixed command's environment",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/scratch/test_scratch.py",
      "tests/engine/orchestrator/run/command/test_environment.py"
    ],
    "brief": "Write the tests that keep temporary files with their run, before the code.\n\nSpecifications: REQ-T06-31 criteria 4, 5 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).\n\nWhat to write:\n- test_scratch.py, class TestScratchFolder: path is the sibling <name>.tmp of the folder it is beside, and with run given the child of it named run; nothing is created on construction; create() makes it and returns it, and an existing folder is no error; apply() sets TEMP, TMP and TMPDIR to it, overriding a session folder already in the mapping; remove() deletes the folder with its content only when this instance's create() made it, and is a no-op when missing; an instance that did not create the folder leaves it and its content in place; with run given, remove() also removes the shared <name>.tmp only when create() made it and it is empty, and never one that existed before or holds content; with run given, two instances on one shared folder: the first remove() leaves the second's folder and its content in place; create() under a path that is a file raises SEScratchFolderError.\n- test_environment.py, class TestFixedCommandEnvironment: a FixedCommand built through FixedCommandFactory with an environment runs sys.executable printing a variable and its output holds the given value; an inherited variable is still seen; with environment None the behaviour is today's. A child Python process that writes a tempfile.mkstemp file under the given TMPDIR leaves it in the scratch folder and nothing new in tempfile.gettempdir() of the test process (list it before and after).\n\nRules: AGENT.md Tests; asyncio.run for the command; Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.scratch.scratch\nclass ScratchFolder\n    SUFFIX: ClassVar[str] = \".tmp\"\n    VARIABLES: ClassVar[Tuple[str, ...]] = (\"TEMP\", \"TMP\", \"TMPDIR\")\n    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f\"{beside.name}{SUFFIX}\"; path = shared when run is None, else shared / run; touches no disk; made nothing yet\n    @property path -> Path\n    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError\n    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values\n    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)\nModule hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:\n    SEScratchError(SEError)\n    SEScratchFolderError(SEScratchError)\n\nModule hscaffold.engine.orchestrator.run.command.command\nclass FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    # the process runs with os.environ updated with environment; None keeps today's behaviour\nModule hscaffold.engine.orchestrator.run.command.factory.factory\nclass FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.",
    "done_when": "Both files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/run/scratch tests/engine/orchestrator/run/command` passes. They fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.engine.orchestrator.run.scratch.scratch\nclass ScratchFolder\n    SUFFIX: ClassVar[str] = \".tmp\"\n    VARIABLES: ClassVar[Tuple[str, ...]] = (\"TEMP\", \"TMP\", \"TMPDIR\")\n    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f\"{beside.name}{SUFFIX}\"; path = shared when run is None, else shared / run; touches no disk; made nothing yet\n    @property path -> Path\n    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError\n    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values\n    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)\nModule hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:\n    SEScratchError(SEError)\n    SEScratchFolderError(SEScratchError)\n\nModule hscaffold.engine.orchestrator.run.command.command\nclass FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    # the process runs with os.environ updated with environment; None keeps today's behaviour\nModule hscaffold.engine.orchestrator.run.command.factory.factory\nclass FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the agent run behind the throttle, its scratch folder, and the parity rows",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/agent/test_throttle.py",
      "tests/engine/orchestrator/run/agent/agent/test_scratch.py",
      "tests/engine/orchestrator/run/agent/factory/test_factory.py",
      "tests/e2e/parity/progress/test_throttle.py"
    ],
    "brief": "Write the tests of the throttle in front of every agent the engine starts, before the code, and turn the parity tests of TKT-35 and .claude/hooks/throttle.py into passing ones.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), docs/technical/parity.md.\n\ntests/engine/orchestrator/run/agent/ already holds 5 Python files, so the new classes of agent.py go in its sub-folder agent/ (several test classes of one source file share a folder of its name). Reuse StandInAiToolAdapter of tests.engine.orchestrator.run.agent.stand_in_ai_tool and the conftest of that folder.\n\nWhat to write:\n- agent/test_throttle.py, TestAgentRunThrottle: with a MachineThrottle of max-running 1 on tmp_path, a run holds its slot while the agent runs and gives it back after execute(); a second run waits until the first ends; the slot is given back when the agent ends on an error (a stand-in that exits non-zero or times out) and when initialize fails; a forced slot (wait limit 1 s while another holder keeps the only slot) starts the agent with a WARNING; with no throttle settings no slot is written.\n- agent/test_scratch.py, TestAgentRunScratch: the agent sees TMPDIR, TEMP and TMP set to its own folder <worktree>.tmp/<task id>-<uuid hex>, a child of <worktree>.tmp, even when the parent environment sets TMPDIR to a session folder (monkeypatch.setenv); a file it writes there is gone after close, and <worktree>.tmp is removed too when this run made it and it is empty; nothing new is left in the session folder; two runs of one worktree, both initialised, keep their own folders: the first close() leaves the second's folder and its content in place, and the second run's close() removes its own folder; close() before initialize() removes nothing that already existed, including a <worktree>.tmp holding the person's own content; a <worktree>.tmp that existed before the run is left in place when the run removes its own child.\n- factory/test_factory.py (existing): add that a throttle given is used by the run, and that without one create() builds a MachineThrottle reading the worktree's harness.yaml (ThrottleSettingsReader) with the home's credit folder.\n- tests/e2e/parity/progress/test_throttle.py: remove both xfail marks. Rewrite test_the_starts_of_a_minute_are_capped to prove the specified key: a MachineThrottle with OrchestratorThrottleConfig.model_validate({\"max-starts-per-minute\": 2}), a fixed clock, folder tmp_path/\"throttle\" and credit CreditCheck(CreditPolicy(), folder=tmp_path/\"credits\"): take a and give back, take b and give back, then c is a ThrottleWait with reason STARTS_SPENT. Keep test_an_agent_is_not_started_while_the_provider_is_held as written: AgentRunFactory(adapter, request).create().execute() must wait for the hold of the home's credit folder. Keep every docstring that names its parity row and the test names.\n\nRules: AGENT.md Tests; asyncio.run, no async test; Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.agent\nclass AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f\"{request.task_id}-{uuid4().hex}\"), built in __init__; the run's own folder is <worktree>.tmp/<task id>-<uuid hex>)\n    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported\n    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder\n    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize\nModule hscaffold.engine.orchestrator.run.agent.factory.factory\nclass AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used\n\nTypes used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.",
    "done_when": "The files follow AGENT.md's test rules and `uv run ruff check tests/engine/orchestrator/run/agent tests/e2e/parity/progress/test_throttle.py` passes. The new tests fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.agent\nclass AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f\"{request.task_id}-{uuid4().hex}\"), built in __init__; the run's own folder is <worktree>.tmp/<task id>-<uuid hex>)\n    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported\n    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder\n    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize\nModule hscaffold.engine.orchestrator.run.agent.factory.factory\nclass AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used\n\nTypes used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the heavy slot of a parent, the end-to-end lock and the done check's scratch folder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/slot/test_parent.py",
      "tests/module/ticket/done/check/lock/test_lock.py",
      "tests/module/ticket/done/check/gate/test_end.py",
      "tests/module/ticket/done/check/gate/test_temporary.py",
      "tests/module/ticket/done/check/tree/test_scratch.py",
      "tests/module/ticket/done/check/gate/factory/test_factory.py",
      "tests/model/module/ticket/done/step/test_step.py"
    ],
    "brief": "Write the tests of the heavy checks of the done check before the code.\n\nSpecifications: REQ-T06-31 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\ntests/module/ticket/done/check/ already holds 5 Python files: put nothing new there, only in its sub-folders as listed. Reuse tests/module/ticket/done/check/gate/helpers.py by its full path, without changing it.\n\nWhat to write:\n- slot/test_parent.py, TestHeavySlotParent: with environment {HSCAFFOLD_HEAVY_SLOT: <path>} the slot is held at once, takes no lock file and release() leaves the parent's lock; a child Python process started with the environment apply() gives, while the parent holds every slot, takes its slot at once instead of waiting; take_within(0.2) returns False when every slot is held by another instance and True when one is free.\n- lock/test_lock.py, TestEndToEndLock: try_take/release; a second lock of the folder cannot take it while the first holds it; take(slot) takes the heavy slot first when it is not held, so the lock is never held without the slot; the lock of a killed holder is free again.\n- gate/test_end.py, TestDoneGateEndToEnd: two gates on one slot folder with 2 slots, each with an e2e step (a Python command that records its start and end times in a file), run at once with asyncio.gather: both hold a heavy slot, their e2e steps never overlap; a gate with no e2e step takes no end-to-end lock; after close neither lock is held.\n- gate/test_temporary.py, TestDoneGateTemporary: the commands of a gate built with a ScratchFolder see TEMP, TMP and TMPDIR set to it and HSCAFFOLD_HEAVY_SLOT set while a heavy step runs; a pytest run of a tiny suite started as a step writes its base temporary folder under the scratch folder; killing that run half-way, then running the gate again, leaves nothing in tempfile.gettempdir() (list it before and after); a gate with no e2e step and no scratch gives the same verdicts as today.\n- tree/test_scratch.py, TestDoneTreeScratch: the scratch folder is beside the tree, created by build and removed by remove, even when build fails half-way.\n- gate/factory/test_factory.py (existing): add that lock and scratch are passed on.\n- tests/model/module/ticket/done/step/test_step.py (existing): add that end_to_end is True for a command named e2e and False otherwise.\n\nRules: AGENT.md Tests; asyncio.run; Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "done_when": "The files follow AGENT.md's test rules and `uv run ruff check tests/module/ticket/done/check tests/model/module/ticket/done/step` passes. The new tests fail only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the hand-back check that gives up its wait for a heavy slot",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/check/test_slot.py"
    ],
    "brief": "Write the tests of the hand-back hook's heavy checks before the code.\n\nSpecifications: REQ-T06-31 criteria 1, 3 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nWhat to write: tests/module/rule/hook/check/test_slot.py, one class TestCheckTouchedHookSlot, built like test_touched.py (reuse tests/module/rule/hook/check/helpers.py by its full path, without changing it): a real Git repository with a linked worktree, a HookSet with one heavy check (a Python command that writes a marker file). Cover: with a free slot the heavy check runs and the slot is free again after the decision; with every slot held by another HeavySlot and hand_back_wait_s=1, the decision allows, runs no command (no marker), and holds the note \"<name> left to the done check: no heavy-work slot within 1 s.\"; with orchestrator.hand-back-wait-s written in the worktree's harness.yaml that value is used when the hook is given none; with HSCAFFOLD_HEAVY_SLOT in the environment (a parent holds a slot) the heavy check runs at once without waiting; light checks behave as today. Use asyncio.run, no mocks.\n\nThe folder holds 4 Python files; this adds the fifth, the limit.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(<common Git directory of the worktree> / \"hscaffold\" / \"slot\"), with await slot.take_within(wait)\n    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)\n    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end\n    # not taken in time: no command runs for it, the note f\"{check.name} left to the done check: no heavy-work slot within {wait} s.\" is added and the decision allows\n    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait\n\nTypes used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = \"HSCAFFOLD_HEAVY_SLOT\", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).",
    "done_when": "The file follows AGENT.md's test rules and `uv run ruff check tests/module/rule/hook/check` passes. It fails only because the pinned interface is not built yet.",
    "interface": "Module hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(<common Git directory of the worktree> / \"hscaffold\" / \"slot\"), with await slot.take_within(wait)\n    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)\n    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end\n    # not taken in time: no command runs for it, the note f\"{check.name} left to the done check: no heavy-work slot within {wait} s.\" is added and the decision allows\n    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait\n\nTypes used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = \"HSCAFFOLD_HEAVY_SLOT\", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the scratch-file and no-background-restart instructions of the worker and integrator templates",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/document/template/test_instruction.py"
    ],
    "brief": "Write the test that the prompt templates of the worker and of the integrator hold the two new instructions, before the templates change.\n\nSpecifications: REQ-T06-31 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nWhat to write: tests/module/document/template/test_instruction.py, one class TestRunTemplateInstructions. Find the templates as tests/module/document/template/test_plain.py does (Path(hscaffold.__file__).parent / \"conf\" / \"templates\"). Parametrise on ticket/run/worker.md and ticket/run/integrator.md and check that each file's text holds each of the two sentences of the interface, each on one line. Also check that every {{placeholder}} each template holds today (read both templates now and list them in the test as a ClassVar or a parametrisation) is still there. Do not change test_plain.py.\n\nThe folder holds 4 Python files; this adds the fifth, the limit. Rules: AGENT.md Tests (one Test<Subject> class, sentence names, no __init__.py).\n\nInterface (the tests and the code meet on it): No Python module is created: the contract is the text of two Markdown templates.\nFiles: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.\nEach holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:\n    1. \"Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.\"\n    2. \"When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.\"\nEvery {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.",
    "done_when": "The file follows AGENT.md's test rules and `uv run ruff check tests/module/document/template` passes. The sentence checks fail only because the templates do not hold the instructions yet.",
    "interface": "No Python module is created: the contract is the text of two Markdown templates.\nFiles: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.\nEach holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:\n    1. \"Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.\"\n    2. \"When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.\"\nEvery {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Build the orchestrator.throttle section and orchestrator.hand-back-wait-s",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/throttle/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/throttle/config.py",
      "src/hscaffold/model/core/config/orchestrator/throttle/exception/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/throttle/exception/orchestrator_throttle_config_exceptions.py",
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py"
    ],
    "brief": "Build the configuration the throttle and the hand-back check read, so that the tests of K01 pass.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 3, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), layout docs/specs/03-technical/repository-layout.md.\n\nWrite OrchestratorThrottleConfig as the other sub-sections of model/core/config are written (RuleHooksConfig of rule/hook/config.py is a model): HarnessSection, Field(description=...), a validator per field raising its own exception with the message shape of AGENT.md (\"Invalid orchestrator.throttle.max-running: {value!r}.\" then \"Must be ...\"). Add throttle and hand_back_wait_s to OrchestratorConfig, and leave both out of its dump while None so that today's harness.yaml and its tests are unchanged (D47). The keys and defaults are Proposed in REQ-T06-28 and REQ-T06-31, and are used as written. Models never log and import only hscaffold.model and hscaffold.core.exception.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.throttle.config\nclass OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case\n    SECTION: ClassVar[str] = \"orchestrator.throttle\"\n    MAX_RUNNING_MIN: ClassVar[int] = 0\n    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0\n    START_WINDOW_S_MIN: ClassVar[int] = 1\n    MAX_HOLD_S_MIN: ClassVar[int] = 1\n    WAIT_LIMIT_S_MIN: ClassVar[int] = 1\n    max_running: int = 10             # key max-running, 0 means no cap\n    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap\n    start_window_s: int = 60          # key start-window-s\n    max_hold_s: int = 7200            # key max-hold-s\n    wait_limit_s: int = 1500          # key wait-limit-s\n    validate_<field>(mode=\"before\") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception\n    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig\n        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.\n\nModule hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:\n    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception\n    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)\n\nModule hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:\n    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200\n    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1\n    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None\n    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None\n    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None\nNew in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:\n    SEOrchestratorConfigInvalidHandBackWait\n    SEOrchestratorConfigInvalidThrottle",
    "done_when": "`uv run pytest tests/model/core/config -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.core.config.orchestrator.throttle.config\nclass OrchestratorThrottleConfig(HarnessSection)  # hscaffold.model.core.config.harness_section.HarnessSection; the orchestrator.throttle section, keys in kebab-case\n    SECTION: ClassVar[str] = \"orchestrator.throttle\"\n    MAX_RUNNING_MIN: ClassVar[int] = 0\n    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0\n    START_WINDOW_S_MIN: ClassVar[int] = 1\n    MAX_HOLD_S_MIN: ClassVar[int] = 1\n    WAIT_LIMIT_S_MIN: ClassVar[int] = 1\n    max_running: int = 10             # key max-running, 0 means no cap\n    max_starts_per_minute: int = 10   # key max-starts-per-minute, 0 means no cap\n    start_window_s: int = 60          # key start-window-s\n    max_hold_s: int = 7200            # key max-hold-s\n    wait_limit_s: int = 1500          # key wait-limit-s\n    validate_<field>(mode=\"before\") for each field: None -> the default; a bool, a non-int or a value below its _MIN raises the field's exception\n    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig\n        # max_running and max_starts_per_minute: the smallest that is not 0 (0 only when both are 0); start_window_s, max_hold_s, wait_limit_s: the largest. Returns a new model.\n\nModule hscaffold.model.core.config.orchestrator.throttle.exception (re-exports with a sorted __all__), file orchestrator_throttle_config_exceptions.py:\n    SEInvalidOrchestratorThrottleConfigException(SEInvalidModelException)  # hscaffold.core.exception\n    SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)\n    SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)\n\nModule hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection) gains:\n    HAND_BACK_WAIT_S_DEFAULT: ClassVar[int] = 1200\n    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1\n    throttle: Optional[OrchestratorThrottleConfig] = None   # key throttle; None stays None; a mapping or an OrchestratorThrottleConfig is accepted; anything else raises SEOrchestratorConfigInvalidThrottle; left out of the dump while None\n    hand_back_wait_s: Optional[int] = None                  # key hand-back-wait-s; None stays None; an int >= HAND_BACK_WAIT_S_MIN, not bool, else SEOrchestratorConfigInvalidHandBackWait; left out of the dump while None\n    @property effective_hand_back_wait_s -> int             # hand_back_wait_s, or HAND_BACK_WAIT_S_DEFAULT when None\nNew in hscaffold.model.core.config.orchestrator.exception (orchestrator_config_exceptions.py, re-exported, sorted __all__), each a subclass of that file's base exception:\n    SEOrchestratorConfigInvalidHandBackWait\n    SEOrchestratorConfigInvalidThrottle",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Build the throttle models and the hold's met-by",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/limit/throttle/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/slot.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/throttle_slot_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/wait/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/wait/enums.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/wait/wait.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/wait/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/wait/exception/throttle_wait_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/state/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/state/state.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/state/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/state/exception/throttle_state_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/limit/credit/hold/hold.py",
      "src/hscaffold/model/engine/orchestrator/limit/credit/hold/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/limit/credit/hold/exception/credit_hold_exceptions.py"
    ],
    "brief": "Build the models of the machine throttle, one folder per entity, and add who met a rate limit to CreditHold, so that the tests of K02 pass.\n\nSpecifications: REQ-T06-28 criteria 4, 5, 7 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), layout docs/specs/03-technical/repository-layout.md (model/ mirrors engine/orchestrator/limit/).\n\nWrite them as the credit models beside them are written (model/engine/orchestrator/limit/credit/grant, hold, wait): Pydantic, extra=forbid, frozen, kebab-case aliases, a validator per field raising its own exception, enums in enums.py with @unique and Attributes:, exceptions grouped with their base first and re-exported. Models never log. ThrottleState.lines() only formats its figures: no report or command is built here (T9.54 builds the report).\n\nInterface (the tests and the code meet on it): All models: pydantic BaseModel, model_config extra=\"forbid\", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_<field>(mode=\"before\") raising the field's own exception; datetimes must be timezone-aware.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel)\n    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken\n    repository: str                 # the key of the repository, stripped, non-empty\n    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given\n    task: str                       # stripped, non-empty\n    taken_at: datetime              # aware\n    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle\n    warning: Optional[str] = None   # stripped, non-empty when given\n    @model_validator(mode=\"after\"): forced=True without a warning raises SEThrottleSlotInvalidWarning\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):\n    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.enums\n@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = \"rate-limited\", RUNNING_FULL = \"running-full\", STARTS_SPENT = \"starts-spent\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.wait\nclass ThrottleWait(BaseModel)\n    task: str                         # stripped, non-empty\n    reason: ThrottleWaitReason\n    since: datetime                   # aware, when the task first waited\n    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED\n    @property summary -> str          # \"<task> waits since <HH:MM:SS>: <why>.\", why = \"the agents running are at their cap\" | \"the starts of the window are spent\" | \"rate limited until <HH:MM:SS>\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):\n    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.state\nclass ThrottleState(BaseModel)\n    running: int                       # >= 0, the agents holding a slot on the machine\n    max_running: int                   # >= 0, 0 means no cap\n    starts: int                        # >= 0, the starts in the window\n    max_starts: int                    # >= 0, 0 means no cap\n    window_s: int                      # >= 1\n    hold_until: Optional[datetime] = None   # aware\n    hold_met_by: Optional[str] = None       # the task that met the rate limit\n    waits: List[ThrottleWait] = []\n    warnings: List[str] = []\n    def lines(self) -> List[str]\n        # [\"Agents running: <running> of <max_running or 'no cap'>. Starts in the last <window_s> s: <starts> of <max_starts or 'no cap'>.\", then when hold_until: \"Held until <HH:MM:SS> UTC after a rate limit met by <hold_met_by or 'an agent'>.\", then each wait.summary sorted by since, then each warning]\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):\n    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.\n\nModule hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:\n    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy\nNew SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/limit -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "All models: pydantic BaseModel, model_config extra=\"forbid\", frozen=True, kebab-case aliases accepted and dumped (as CreditGrant does), every field with Field(description=...) and a validate_<field>(mode=\"before\") raising the field's own exception; datetimes must be timezone-aware.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel)\n    slot_id: Optional[str] = None   # the slot's hex id, None when no slot was taken\n    repository: str                 # the key of the repository, stripped, non-empty\n    run: Optional[str] = None       # the run (ticket id) the agent belongs to, stripped, non-empty when given\n    task: str                       # stripped, non-empty\n    taken_at: datetime              # aware\n    forced: bool = False            # started without a slot, after the wait limit or a failure of the throttle\n    warning: Optional[str] = None   # stripped, non-empty when given\n    @model_validator(mode=\"after\"): forced=True without a warning raises SEThrottleSlotInvalidWarning\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.exception (throttle_slot_exceptions.py, sorted __all__):\n    SEInvalidThrottleSlotException(SEInvalidModelException) first, then SEThrottleSlotInvalidForced, SEThrottleSlotInvalidRepository, SEThrottleSlotInvalidRun, SEThrottleSlotInvalidSlotId, SEThrottleSlotInvalidTakenAt, SEThrottleSlotInvalidTask, SEThrottleSlotInvalidWarning, each subclassing it.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.enums\n@unique class ThrottleWaitReason(StrEnum): RATE_LIMITED = \"rate-limited\", RUNNING_FULL = \"running-full\", STARTS_SPENT = \"starts-spent\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.wait\nclass ThrottleWait(BaseModel)\n    task: str                         # stripped, non-empty\n    reason: ThrottleWaitReason\n    since: datetime                   # aware, when the task first waited\n    until: Optional[datetime] = None  # aware, the end of a hold for RATE_LIMITED\n    @property summary -> str          # \"<task> waits since <HH:MM:SS>: <why>.\", why = \"the agents running are at their cap\" | \"the starts of the window are spent\" | \"rate limited until <HH:MM:SS>\"\nModule hscaffold.model.engine.orchestrator.limit.throttle.wait.exception (throttle_wait_exceptions.py):\n    SEInvalidThrottleWaitException(SEInvalidModelException) first, then SEThrottleWaitInvalidReason, SEThrottleWaitInvalidSince, SEThrottleWaitInvalidTask, SEThrottleWaitInvalidUntil.\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.state\nclass ThrottleState(BaseModel)\n    running: int                       # >= 0, the agents holding a slot on the machine\n    max_running: int                   # >= 0, 0 means no cap\n    starts: int                        # >= 0, the starts in the window\n    max_starts: int                    # >= 0, 0 means no cap\n    window_s: int                      # >= 1\n    hold_until: Optional[datetime] = None   # aware\n    hold_met_by: Optional[str] = None       # the task that met the rate limit\n    waits: List[ThrottleWait] = []\n    warnings: List[str] = []\n    def lines(self) -> List[str]\n        # [\"Agents running: <running> of <max_running or 'no cap'>. Starts in the last <window_s> s: <starts> of <max_starts or 'no cap'>.\", then when hold_until: \"Held until <HH:MM:SS> UTC after a rate limit met by <hold_met_by or 'an agent'>.\", then each wait.summary sorted by since, then each warning]\nModule hscaffold.model.engine.orchestrator.limit.throttle.state.exception (throttle_state_exceptions.py):\n    SEInvalidThrottleStateException(SEInvalidModelException) first, then SEThrottleStateInvalidHoldMetBy, SEThrottleStateInvalidHoldUntil, SEThrottleStateInvalidMaxRunning, SEThrottleStateInvalidMaxStarts, SEThrottleStateInvalidRunning, SEThrottleStateInvalidStarts, SEThrottleStateInvalidWaits, SEThrottleStateInvalidWarnings, SEThrottleStateInvalidWindow.\n\nModule hscaffold.model.engine.orchestrator.limit.credit.hold.hold, class CreditHold gains:\n    met_by: Optional[str] = None   # key met-by, the task that met the rate limit; stripped; empty raises SECreditHoldInvalidMetBy\nNew SECreditHoldInvalidMetBy in hscaffold.model.engine.orchestrator.limit.credit.hold.exception (credit_hold_exceptions.py, re-exported, sorted __all__), a subclass of the file's base exception.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Build the run's scratch folder and a fixed command's environment",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/scratch/__init__.py",
      "src/hscaffold/engine/orchestrator/run/scratch/scratch.py",
      "src/hscaffold/engine/orchestrator/run/scratch/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/run/scratch/exception/scratch_errors.py",
      "src/hscaffold/engine/orchestrator/run/command/command.py",
      "src/hscaffold/engine/orchestrator/run/command/factory/factory.py"
    ],
    "brief": "Build the folder that keeps a run's temporary files beside its tree or worktree, and let a fixed command take extra environment variables, so that the tests of K06 pass and the existing command tests still pass.\n\nSpecifications: REQ-T06-31 criteria 4, 5 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).\n\nScratchFolder is a plain class (no runnable), its logger last and stored. remove() logs at WARNING and never raises. FixedCommand passes os.environ updated with the given variables to its process, and does exactly today's with None (D47). The factory still builds the command, and no command is built outside it.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.scratch.scratch\nclass ScratchFolder\n    SUFFIX: ClassVar[str] = \".tmp\"\n    VARIABLES: ClassVar[Tuple[str, ...]] = (\"TEMP\", \"TMP\", \"TMPDIR\")\n    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f\"{beside.name}{SUFFIX}\"; path = shared when run is None, else shared / run; touches no disk; made nothing yet\n    @property path -> Path\n    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError\n    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values\n    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)\nModule hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:\n    SEScratchError(SEError)\n    SEScratchFolderError(SEScratchError)\n\nModule hscaffold.engine.orchestrator.run.command.command\nclass FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    # the process runs with os.environ updated with environment; None keeps today's behaviour\nModule hscaffold.engine.orchestrator.run.command.factory.factory\nclass FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.\n\nThe folder of one run: when run is given, the run's folder is shared/<run>, where shared is <beside>.tmp, and the runs of one worktree share shared. remove() of one instance never deletes another run's folder, never deletes a folder it did not make, and removes shared only when it made it and it is empty, so a person's own folder beside a project root is never deleted. A folder that already existed before create() is never removed by remove(). create() retries once because a sibling run may remove shared at the same moment.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/scratch tests/engine/orchestrator/run/command -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.engine.orchestrator.run.scratch.scratch\nclass ScratchFolder\n    SUFFIX: ClassVar[str] = \".tmp\"\n    VARIABLES: ClassVar[Tuple[str, ...]] = (\"TEMP\", \"TMP\", \"TMPDIR\")\n    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None   # shared = beside.parent / f\"{beside.name}{SUFFIX}\"; path = shared when run is None, else shared / run; touches no disk; made nothing yet\n    @property path -> Path\n    def create(self) -> Path                               # makes path and its missing parents; an existing folder is no error; records what it made (path, and shared when run is given and it was missing); retries once when a parent a sibling run removed at the same moment is missing; raises SEScratchFolderError on OSError\n    def apply(self, environment: Dict[str, str]) -> None   # sets each of VARIABLES to str(path) in the mapping, overriding inherited values\n    def remove(self) -> None                               # removes path with its content only when create() made it; when run is given, then removes shared with os.rmdir only when create() made it and it is empty; removes nothing it did not make; no-op when nothing was made; never raises (WARNING on OSError)\nModule hscaffold.engine.orchestrator.run.scratch.exception (re-exports, sorted __all__), file scratch_errors.py:\n    SEScratchError(SEError)\n    SEScratchFolderError(SEScratchError)\n\nModule hscaffold.engine.orchestrator.run.command.command\nclass FixedCommand (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    # the process runs with os.environ updated with environment; None keeps today's behaviour\nModule hscaffold.engine.orchestrator.run.command.factory.factory\nclass FixedCommandFactory (existing) __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None; create() passes environment to FixedCommand.",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "Build the heavy slot of a parent, the end-to-end lock and the end-to-end step",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/slot/slot.py",
      "src/hscaffold/module/ticket/done/check/lock/__init__.py",
      "src/hscaffold/module/ticket/done/check/lock/lock.py",
      "src/hscaffold/model/module/ticket/done/step/step.py"
    ],
    "brief": "Make a heavy check never wait for a slot its own parent holds, build the repository's one end-to-end lock, and tell an end-to-end step apart, so that the slot, lock and step tests of K08 pass (tests/module/ticket/done/check/slot, tests/module/ticket/done/check/lock, tests/model/module/ticket/done/step).\n\nSpecifications: REQ-T06-31 criteria 1 and 2 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): the slots are lock files of the Git directory that the system releases when a process dies, UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nThe slot passes itself to the children through HSCAFFOLD_HEAVY_SLOT (apply). A slot built where that variable is set counts as held and takes and releases nothing. EndToEndLock is a FileLock of the slot folder and is always taken after a heavy slot. The end-to-end step is the pack command named e2e, which the language packs already use for Playwright. Keep the file shape of AGENT.md (banners, sync before async, docstrings, lazy logs). Models never log.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/slot tests/module/ticket/done/check/lock tests/model/module/ticket/done/step -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "wave": 2
  },
  {
    "id": "K21",
    "title": "Tell workers where scratch files go and never to restart a check in the background",
    "agent": "implementer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "src/hscaffold/conf/templates/ticket/run/worker.md",
      "src/hscaffold/conf/templates/ticket/run/integrator.md"
    ],
    "brief": "Add two short instructions to the prompt templates of the worker and of the integrator (the agents that write and fix a ticket's code), so that the test of K10 (tests/module/document/template/test_instruction.py) passes:\n1. Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.\n2. When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.\n\nSpecifications: REQ-T06-31 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nKeep every {{placeholder}} as it is, write in plain British English with no em dash, and change nothing else. These are Markdown templates in conf/templates/<owner>/ (AGENT.md, Data names). No Python changes.\n\nInterface (the tests and the code meet on it): No Python module is created: the contract is the text of two Markdown templates.\nFiles: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.\nEach holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:\n    1. \"Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.\"\n    2. \"When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.\"\nEvery {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.",
    "done_when": "Both templates hold the two instructions, and `uv run pytest tests/module/document/template -n 2`, `uv run pytest tests/convention -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass.",
    "interface": "No Python module is created: the contract is the text of two Markdown templates.\nFiles: src/hscaffold/conf/templates/ticket/run/worker.md and src/hscaffold/conf/templates/ticket/run/integrator.md.\nEach holds, verbatim and each on a line of its own (no wrap inside a sentence), these two instructions:\n    1. \"Write every scratch file only in your own worktree or in the run's temporary folder that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you.\"\n    2. \"When a check ran past its time or was killed, report it and never start it again in the background. The done check runs it again.\"\nEvery {{placeholder}} each template holds today is kept unchanged, and nothing else of the templates changes.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Build the credit check's active hold and the hold never lengthened",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/limit/credit/check.py"
    ],
    "brief": "Change CreditCheck so that the throttle can read the hold of a provider, and so that an answer met during a hold does not lengthen it, so that the tests of K03 pass and the existing credit tests still pass.\n\nSpecifications: REQ-T06-28 criterion 4 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md): a running agent is never stopped.\n\nKeep the class's shape (banners, sync before async, docstrings with Args/Returns/Raises, lazy logs, ERROR before each raise). active_hold works under the ledger lock only when hold.json exists. report_rate_limit keeps met_by = task in the hold it writes.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:\n    def active_hold(self, provider: str) -> Optional[CreditHold]\n        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold\n    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold\n        # outside an active hold: as today, the new hold's met_by = task\n        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)\n        # raises SECreditDelayError for a bad delay, as today\nModel hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).",
    "done_when": "`uv run pytest tests/engine/orchestrator/limit/credit -n 2`, `uv run pytest tests/e2e/parity/progress/test_throttle.py -k rate_limit -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.engine.orchestrator.limit.credit.check, class CreditCheck (existing) changes:\n    def active_hold(self, provider: str) -> Optional[CreditHold]\n        # the provider's hold when its until is after self.clock(), else None; touches no disk when there is no hold.json; raises SECreditGrantInvalidProvider (hscaffold.model.engine.orchestrator.limit.credit.grant.exception) for a provider that is no id, SECreditFolderError (hscaffold.engine.orchestrator.limit.credit.exception) for an unreadable hold\n    def report_rate_limit(self, provider: str, delay_s: Optional[float] = None, task: Optional[str] = None) -> CreditHold\n        # outside an active hold: as today, the new hold's met_by = task\n        # during an active hold (current.until > now): writes nothing and returns the current hold unchanged (no later until, no back-off step)\n        # raises SECreditDelayError for a bad delay, as today\nModel hscaffold.model.engine.orchestrator.limit.credit.hold.hold.CreditHold gains met_by: Optional[str] = None (key met-by).",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Build the throttle ledger, its errors and the settings reader",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/limit/throttle/__init__.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/exception/throttle_errors.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/ledger/__init__.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/ledger/ledger.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/setting/__init__.py",
      "src/hscaffold/engine/orchestrator/limit/throttle/setting/setting.py"
    ],
    "brief": "Build the shared disk state of the machine throttle and the reader of a repository's settings, so that the tests of K04 pass.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 3, 5 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): a slot is a lock the system releases when its process dies, BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), layout docs/specs/03-technical/repository-layout.md (the limits are in engine/orchestrator/limit/).\n\nWrite ThrottleLedger the way CreditLedger (engine/orchestrator/limit/credit/ledger/ledger.py) is written: FileLock of hscaffold.core.file.lock.lock for the ledger lock, one lock per slot held by its holder and probed to tell a dead holder, atomic writes through a temporary file of the same folder and os.replace, files opened with encoding=\"utf-8\". A release from another process (a hand stop) removes only the slot's json, never a lock file held open by another process, so that it works on Windows. ThrottleSettingsReader uses HarnessConfigFile of hscaffold.core.config.file and never raises. Errors subclass SEError and are logged at ERROR before each raise.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:\n    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)\n    SEThrottleFolderError(SEThrottleError)\n\nModule hscaffold.engine.orchestrator.limit.throttle.ledger.ledger\nclass ThrottleLedger\n    LOCK_TIMEOUT_S: ClassVar[float] = 10.0\n    LEDGER_LOCK_NAME: ClassVar[str] = \"throttle.lock\"\n    SLOTS_NAME: ClassVar[str] = \"slots\"\n    SETTINGS_NAME: ClassVar[str] = \"settings\"\n    STARTS_NAME: ClassVar[str] = \"starts.json\"\n    JSON_SUFFIX: ClassVar[str] = \".json\"\n    LOCK_SUFFIX: ClassVar[str] = \".lock\"\n    TEMPORARY_SUFFIX: ClassVar[str] = \".tmp\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk\n    @property folder -> Path\n    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError\n    def unlock(self) -> None      # no-op when not held\n    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/<id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file\n    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/<id>.lock held by this process, then writes slots/<id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails\n    def remove_slot(self, slot_id: str) -> bool      # removes slots/<id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent\n    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json\n    def add_start(self, moment: datetime) -> None\n    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/<first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life\n    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped\n    Notes: the caller holds lock() around a read and the writes that follow it.\n\nModule hscaffold.engine.orchestrator.limit.throttle.setting.setting\nclass ThrottleSettingsReader\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]\n        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises\n\nModels used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).",
    "done_when": "`uv run pytest tests/engine/orchestrator/limit/throttle/ledger tests/engine/orchestrator/limit/throttle/setting -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.engine.orchestrator.limit.throttle.exception (re-exports with a sorted __all__), file throttle_errors.py:\n    SEThrottleError(SEError)              # hscaffold.core.exception.SEError, built with (cause, action)\n    SEThrottleFolderError(SEThrottleError)\n\nModule hscaffold.engine.orchestrator.limit.throttle.ledger.ledger\nclass ThrottleLedger\n    LOCK_TIMEOUT_S: ClassVar[float] = 10.0\n    LEDGER_LOCK_NAME: ClassVar[str] = \"throttle.lock\"\n    SLOTS_NAME: ClassVar[str] = \"slots\"\n    SETTINGS_NAME: ClassVar[str] = \"settings\"\n    STARTS_NAME: ClassVar[str] = \"starts.json\"\n    JSON_SUFFIX: ClassVar[str] = \".json\"\n    LOCK_SUFFIX: ClassVar[str] = \".lock\"\n    TEMPORARY_SUFFIX: ClassVar[str] = \".tmp\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # touches no disk\n    @property folder -> Path\n    def lock(self) -> None        # takes throttle.lock (hscaffold.core.file.lock.lock.FileLock) within LOCK_TIMEOUT_S; raises SELockTimeoutError / SELockUnavailableError\n    def unlock(self) -> None      # no-op when not held\n    def live_slots(self) -> List[ThrottleSlot]   # slots whose holder still holds slots/<id>.lock, sorted by taken_at then slot_id; a slot whose holder is gone is dropped with a WARNING; raises SEThrottleFolderError for an unreadable or invalid file\n    def add_slot(self, slot: ThrottleSlot) -> None   # keeps slots/<id>.lock held by this process, then writes slots/<id>.json atomically; raises SEThrottleFolderError when slot_id is None or a write fails\n    def remove_slot(self, slot_id: str) -> bool      # removes slots/<id>.json, releases this ledger's lock of it when held and only then removes the .lock; True when a json was removed, False when absent\n    def starts(self, since: datetime) -> List[datetime]   # the starts after since, sorted; older ones are pruned from starts.json\n    def add_start(self, moment: datetime) -> None\n    def register(self, repository: str, config: OrchestratorThrottleConfig) -> None   # writes settings/<first 16 hex of sha256(repository)>.json and keeps its lock for the ledger's life\n    def live_settings(self) -> List[OrchestratorThrottleConfig]   # the settings whose repository lock is held, dead ones dropped\n    Notes: the caller holds lock() around a read and the writes that follow it.\n\nModule hscaffold.engine.orchestrator.limit.throttle.setting.setting\nclass ThrottleSettingsReader\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]\n        # orchestrator.throttle of the harness.yaml in folder or its nearest parent that has one (HarnessConfigFile().load of hscaffold.core.config.file); None when there is no file or no section, or when the file is unusable (logged at WARNING); never raises\n\nModels used: ThrottleSlot of hscaffold.model.engine.orchestrator.limit.throttle.slot.slot (slot_id, repository, run, task, taken_at, forced, warning) and OrchestratorThrottleConfig of hscaffold.model.core.config.orchestrator.throttle.config (max_running, max_starts_per_minute, start_window_s, max_hold_s, wait_limit_s, stricter).",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Run the done check's end-to-end step under its lock, with its temporary files beside the tree",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/gate/gate.py",
      "src/hscaffold/module/ticket/done/check/gate/factory/factory.py",
      "src/hscaffold/module/ticket/done/check/tree/tree.py",
      "src/hscaffold/module/ticket/done/check/check.py"
    ],
    "brief": "Make the done check take the end-to-end lock only inside its heavy slot, give its commands the slot's and the scratch folder's environment, and keep the scratch folder beside the clean tree and remove it with the tree, so that the gate, factory and tree tests of K08 pass and every existing done-check test still passes.\n\nSpecifications: REQ-T06-31 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nA project whose checks hold no e2e step, run on a machine with room, keeps today's steps and verdicts (D47). Keep DoneGate an AsyncRunnable built only by DoneGateFactory. close() releases the lock, then the slot, and is safe after a failed initialize. The tree's scratch folder is removed in remove() whatever happens, as the tree is.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "done_when": "`uv run pytest tests/module/ticket/done -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (existing) __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n    ENVIRONMENT_KEY: ClassVar[str] = \"HSCAFFOLD_HEAVY_SLOT\"\n    parent_held (bool): ENVIRONMENT_KEY is set and non-empty in environment (os.environ when None)\n    @property held -> bool                   # True when this instance took a slot or parent_held\n    def try_take(self) -> bool                # True at once, taking no lock, when parent_held; else as today\n    def release(self) -> None                 # no-op when parent_held or nothing taken\n    def apply(self, environment: Dict[str, str]) -> None   # when held, sets ENVIRONMENT_KEY to the taken lock's path (or the inherited value); nothing otherwise\n    async def take(self) -> None              # as today\n    async def take_within(self, wait_s: float) -> bool     # waits up to wait_s; True when held, False when none was free in time (INFO)\n\nModule hscaffold.module.ticket.done.check.lock.lock\nclass EndToEndLock\n    FILE_NAME: ClassVar[str] = \"end-to-end.lock\"\n    def __init__(self, folder: Path, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None   # FileLock(folder / FILE_NAME), takes nothing\n    @property held -> bool\n    def try_take(self) -> bool\n    def release(self) -> None                         # no-op unless held\n    async def take(self, slot: HeavySlot) -> None     # awaits slot.take() first when the slot is not held, then waits for the lock: always after the heavy slot\n\nModule hscaffold.model.module.ticket.done.step.step, class DoneStep (existing) gains:\n    END_TO_END_NAME: ClassVar[str] = \"e2e\"\n    @property end_to_end -> bool    # command.name == END_TO_END_NAME\n\nModule hscaffold.module.ticket.done.check.tree.tree, class DoneTree (existing) gains:\n    scratch (ScratchFolder): ScratchFolder(self.path), created by build() once the tree folder exists and removed by remove() with the tree, whatever happens\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable) (existing) __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None\n    # lock defaults to EndToEndLock(slot.folder); each command runs through FixedCommandFactory(argv, folder, environment) with environment = {} filled by scratch.apply (when given) and slot.apply\n    # an end_to_end step runs between await lock.take(slot) and lock.release(); close() releases the lock, then the slot\nModule hscaffold.module.ticket.done.check.gate.factory.factory\nclass DoneGateFactory (existing) __init__(self, steps, tree, evidence, slot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, logger: Optional[Logger] = None) -> None; create() passes lock and scratch on.\nModule hscaffold.module.ticket.done.check.check: DoneCheck passes tree.scratch to DoneGateFactory.\n\nTypes used: ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), FixedCommandFactory(argv, cwd, environment=None, logger=None) of hscaffold.engine.orchestrator.run.command.factory.factory.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Let the hand-back check wait for a heavy slot and give up its wait",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K11",
      "K16",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/check/check.py",
      "tests/module/rule/hook/check/test_touched.py"
    ],
    "brief": "Make the check-touched hook run a heavy check inside a heavy slot it waits for at most orchestrator.hand-back-wait-s, and otherwise run no command, let the worker go with a note and leave the check to the done check, so that the tests of K09 pass and the existing hook tests still pass.\n\nSpecifications: REQ-T06-31 criteria 1, 3 and 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nThe common Git directory of a linked worktree is found with Git (rev-parse --git-common-dir, which the hook already asks for in worktree()). The hand-back wait is read from the worktree top's harness.yaml with HarnessConfigFile of hscaffold.core.config.file, falling back to the default on a missing or unusable file, never failing. Light checks and their messages stay as they are (D47). Update the class's Notes: the bullet that says hooks have no heavy-work slot no longer holds. Never log a command's output or a changed path.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(<common Git directory of the worktree> / \"hscaffold\" / \"slot\"), with await slot.take_within(wait)\n    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)\n    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end\n    # not taken in time: no command runs for it, the note f\"{check.name} left to the done check: no heavy-work slot within {wait} s.\" is added and the decision allows\n    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait\n\nTypes used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = \"HSCAFFOLD_HEAVY_SLOT\", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).",
    "done_when": "`uv run pytest tests/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook) (existing) __init__(self, sets: Optional[List[HookSet]] = None, git: Optional[GitProcess] = None, slot: Optional[HeavySlot] = None, hand_back_wait_s: Optional[int] = None, logger: Optional[Logger] = None) -> None\n    # a heavy check that matches changed files no longer is skipped at once: the hook takes a heavy slot, the one given or HeavySlot(<common Git directory of the worktree> / \"hscaffold\" / \"slot\"), with await slot.take_within(wait)\n    # wait = hand_back_wait_s when given, else OrchestratorConfig.effective_hand_back_wait_s of the harness.yaml at the worktree's top (OrchestratorConfig.HAND_BACK_WAIT_S_DEFAULT, 1200, when missing or unusable)\n    # taken: the heavy check runs through FixedCommandFactory(argv, top, environment) with environment filled by slot.apply, and the slot is released once the checks end\n    # not taken in time: no command runs for it, the note f\"{check.name} left to the done check: no heavy-work slot within {wait} s.\" is added and the decision allows\n    # a slot held by a parent (HSCAFFOLD_HEAVY_SLOT set) counts as held: no wait\n\nTypes used: HeavySlot of hscaffold.module.ticket.done.check.slot.slot (ENVIRONMENT_KEY = \"HSCAFFOLD_HEAVY_SLOT\", held, try_take, release, apply(environment), async take, async take_within(wait_s) -> bool), OrchestratorConfig of hscaffold.model.core.config.orchestrator.config (hand_back_wait_s, effective_hand_back_wait_s, HAND_BACK_WAIT_S_DEFAULT), FixedCommandFactory(argv, cwd, environment=None, logger=None).",
    "wave": 3
  },
  {
    "id": "K23",
    "title": "Write and update the READMEs of the models and the configuration",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/limit/throttle/README.md",
      "src/hscaffold/model/engine/orchestrator/limit/credit/README.md",
      "src/hscaffold/model/engine/orchestrator/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/README.md",
      "src/hscaffold/README.md"
    ],
    "brief": "Write the README of the new model package and update those above it, in the shape of the readme skill (.claude/skills/readme/), using model/engine/orchestrator/limit/credit/README.md as the model.\n\n- src/hscaffold/model/engine/orchestrator/limit/throttle/README.md (new): the models ThrottleSlot, ThrottleWait with ThrottleWaitReason, and ThrottleState with lines(), and their exceptions. Give a table of folders and entities, the specifications they deliver, how they work, a Mermaid diagram, the structure tree, testing and related documentation. Note that the orchestrator.throttle keys are Proposed in REQ-T06-28.\n- src/hscaffold/model/engine/orchestrator/limit/credit/README.md: CreditHold's new met_by.\n- src/hscaffold/model/engine/orchestrator/README.md: list limit/throttle/.\n- src/hscaffold/model/core/config/README.md: the orchestrator.throttle section (OrchestratorThrottleConfig, its keys, defaults and stricter()) and orchestrator.hand-back-wait-s, both Proposed and left out of harness.yaml while unset.\n- src/hscaffold/model/README.md and src/hscaffold/README.md: add a line for the new package only where they list such packages. Leave a container README as it is.\n\nNo .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, working relative links.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/limit/throttle`, `--folder src/hscaffold/model/engine/orchestrator/limit/credit`, `--folder src/hscaffold/model/engine/orchestrator` and `--folder src/hscaffold/model/core/config` each print nothing (and model and src/hscaffold too, unless they are containers).",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Build the machine throttle",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/limit/throttle/throttle.py"
    ],
    "brief": "Build MachineThrottle, the one cap on the agents running and on the agents started per window, shared by every session, run and repository of the machine, so that the tests of K05 pass.\n\nSpecifications: REQ-T06-28 criteria 1 to 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md): a running agent is never stopped, D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md).\n\nWrite it the way CreditCheck is written (a plain class, no runnable, ClassVar constants, logger last and stored, sync public methods before the async take, Google docstrings, lazy logs, no print). The decision of try_take works under the ledger lock. take() never raises and never blocks the work by the throttle's own failure. With config None it writes nothing in the throttle folder, and the credit hold still applies. The forced start's warning is kept on the slot and in warnings, and logged at WARNING.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n    POLL_INTERVAL_S: ClassVar[float] = 1.0\n    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / \".hscaffold\" / \"throttle\"; clock gives aware UTC time\n        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)\n    @property folder -> Path\n    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited\n    def settings(self) -> Optional[OrchestratorThrottleConfig]\n        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock\n    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]\n        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)\n        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder\n        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot\n        # a wait keeps the task's first since; a slot removes the task from waits\n        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)\n    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone\n    def give_back_run(self, journal: RunJournal) -> List[str]\n        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []\n    def state(self) -> ThrottleState\n        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings\n    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot\n        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=<one sentence naming the task and why>) logged at WARNING and appended to warnings\n    Notes: it is no runnable and never stops a running agent.\n\nTypes: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).",
    "done_when": "`uv run pytest tests/engine/orchestrator/limit -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n    POLL_INTERVAL_S: ClassVar[float] = 1.0\n    def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n        # touches no disk; credit defaults to CreditCheck(CreditPolicy()) (the home's credit folder); folder defaults to Path.home() / \".hscaffold\" / \"throttle\"; clock gives aware UTC time\n        # attributes: config, repository, run, credit, root (Path), clock, poll_interval_s, ledger (ThrottleLedger(root)), waits (Dict[str, ThrottleWait]), warnings (List[str]), providers (List[str], the providers asked so far)\n    @property folder -> Path\n    @property waiting -> List[ThrottleWait]     # a copy, in the order the tasks first waited\n    def settings(self) -> Optional[OrchestratorThrottleConfig]\n        # None when config is None; else registers its own config and returns the stricter of every live repository's settings, its own included, under the ledger lock\n    def try_take(self, task: str, provider: Optional[str] = None) -> Union[ThrottleSlot, ThrottleWait]\n        # 1. provider given and credit.active_hold(provider) -> ThrottleWait(reason=RATE_LIMITED, until=hold.until)\n        # 2. config None -> ThrottleSlot(slot_id=None, repository, run, task, taken_at=now) without touching the throttle folder\n        # 3. under the ledger lock: effective = settings(); slots older than effective.max_hold_s are removed (WARNING); a non-zero max_running reached -> ThrottleWait(RUNNING_FULL); a non-zero max_starts_per_minute reached by the starts of the last start_window_s -> ThrottleWait(STARTS_SPENT); else add_slot (uuid4 hex id) and add_start(now) -> ThrottleSlot\n        # a wait keeps the task's first since; a slot removes the task from waits\n        # raises SEThrottleError, SELockTimeoutError, SELockUnavailableError or the credit check's errors (take() catches every SEError)\n    def give_back(self, slot: ThrottleSlot) -> None          # removes its slot; no-op when slot_id is None or already gone\n    def give_back_run(self, journal: RunJournal) -> List[str]\n        # gives back the slots of this repository whose run == journal.ticket and whose task is a journal task in JournalTaskState.RUNNING; returns the sorted task ids given back; a second call returns []\n    def state(self) -> ThrottleState\n        # running = live slots of the machine, starts = starts of the window, max_running / max_starts / window_s = the effective settings (0, 0 and OrchestratorThrottleConfig().start_window_s when config is None), hold_until and hold_met_by = the latest active hold among the providers asked, waits = waiting, warnings = this throttle's warnings\n    async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot\n        # polls try_take every poll_interval_s; never raises; past the wait limit (effective wait_limit_s, OrchestratorThrottleConfig().wait_limit_s when config is None) or on any SEError of the throttle itself returns ThrottleSlot(slot_id=None, forced=True, warning=<one sentence naming the task and why>) logged at WARNING and appended to warnings\n    Notes: it is no runnable and never stops a running agent.\n\nTypes: OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), CreditCheck (hscaffold.engine.orchestrator.limit.credit.check, with active_hold(provider) and report_rate_limit(provider, delay_s=None, task=None)), CreditPolicy (hscaffold.model.engine.orchestrator.limit.credit.policy.policy), ThrottleSlot (...limit.throttle.slot.slot), ThrottleWait (...limit.throttle.wait.wait), ThrottleWaitReason (...limit.throttle.wait.enums: RATE_LIMITED, RUNNING_FULL, STARTS_SPENT), ThrottleState (...limit.throttle.state.state, with lines()), ThrottleLedger (hscaffold.engine.orchestrator.limit.throttle.ledger.ledger), SEThrottleError (hscaffold.engine.orchestrator.limit.throttle.exception), RunJournal (hscaffold.model.engine.orchestrator.run.journal.journal: ticket, tasks), JournalTaskState (hscaffold.model.engine.orchestrator.run.journal.enums).",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Update the READMEs of the ticket and rule modules and of the ticket models for the heavy checks",
    "agent": "doc-writer",
    "depends_on": [
      "K18",
      "K19",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update the READMEs of the modules and models whose code changed, in the shape of the readme skill (.claude/skills/readme/).\n\n- src/hscaffold/module/ticket/README.md: the done check's heavy slot is passed to its children through HSCAFFOLD_HEAVY_SLOT, so a check started by a check never waits on its parent. The one end-to-end lock (done/check/lock/, EndToEndLock) is taken only inside a heavy slot, always after it, around a step named e2e. The tree's scratch folder holds the test tools' temporary files (TEMP, TMP, TMPDIR, so pytest's base temporary folder too) and is removed with the tree. Add the new folder to the structure tree.\n- src/hscaffold/module/rule/README.md: the check-touched hook now runs a heavy check inside a heavy slot it waits for at most orchestrator.hand-back-wait-s (1,200 s by default, Proposed), then leaves it to the done check with a note.\n- src/hscaffold/model/module/ticket/README.md: DoneStep (done/step/step.py) gains END_TO_END_NAME (\"e2e\") and the end_to_end property, which tells the done check's end-to-end step apart.\n- src/hscaffold/module/README.md: only where it describes these behaviours. Leave a container README as it is.\n\nNo .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-08 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, working relative links.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing (and module too, unless it is a container).",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Put the throttle and the scratch folder in front of every agent run",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/agent.py",
      "src/hscaffold/engine/orchestrator/run/agent/factory/factory.py"
    ],
    "brief": "Make every agent the engine starts take a throttle slot and a start before it runs, give the slot back however it ends, and work with TEMP, TMP and TMPDIR set to a scratch folder of its own run, <worktree>.tmp/<task id>-<uuid hex>, the uuid made in __init__, so that the tests of K07 pass, including the two parity tests of tests/e2e/parity/progress/test_throttle.py, and every existing agent test still passes.\n\nSpecifications: REQ-T06-28 criteria 1, 2, 5, 7 and 8 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\nKeep AgentRun an AsyncRunnable with only initialize, run and close. close must be safe after a failed or partial initialize. The throttle is built in the factory's create(), never in src/ outside a factory. src/ never passes a logger when it builds a class. The prompt and the output are never logged.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.agent\nclass AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f\"{request.task_id}-{uuid4().hex}\"), built in __init__; the run's own folder is <worktree>.tmp/<task id>-<uuid hex>)\n    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported\n    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder\n    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize\nModule hscaffold.engine.orchestrator.run.agent.factory.factory\nclass AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used\n\nTypes used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent -n 2`, `uv run pytest tests/e2e/parity/progress/test_throttle.py -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.agent\nclass AgentRun(AsyncRunnable) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    # new attributes: throttle (Optional[MachineThrottle]), slot (Optional[ThrottleSlot], None until initialize takes one), scratch (ScratchFolder(Path(request.worktree), run=f\"{request.task_id}-{uuid4().hex}\"), built in __init__; the run's own folder is <worktree>.tmp/<task id>-<uuid hex>)\n    async initialize(): as today, then, when throttle is not None, self.slot = await throttle.take(request.task_id, adapter.CATALOG_PROVIDER) (a forced slot logged at WARNING), then scratch.create(); an SEScratchFolderError becomes SEAgentUnavailable through _unsupported\n    _start: the environment is os.environ, updated with command.environment, then scratch.apply(environment) last, so TEMP, TMP and TMPDIR are the run's scratch folder\n    async close(): stops a process still going as today, then gives the slot back (throttle.give_back) and removes the run's scratch folder through scratch.remove(), which removes only what this run made, whatever happened; safe after a failed or partial initialize\nModule hscaffold.engine.orchestrator.run.agent.factory.factory\nclass AgentRunFactory(RunnableFactory[AgentRun]) (existing) __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> AgentRun   # AgentRun(adapter, request, throttle); a None throttle becomes, inside create(), MachineThrottle(ThrottleSettingsReader().read(Path(request.worktree)), repository=str(Path(request.worktree).resolve())), so the home's credit folder at creation time is used\n\nTypes used: MachineThrottle (hscaffold.engine.orchestrator.limit.throttle.throttle: __init__(config, repository, run=None, credit=None, folder=None, clock=None, poll_interval_s=None, logger=None), try_take, give_back, give_back_run, state, async take(task, provider=None) -> ThrottleSlot that never raises), ThrottleSettingsReader (hscaffold.engine.orchestrator.limit.throttle.setting.setting: read(folder) -> Optional[OrchestratorThrottleConfig]), ThrottleSlot (hscaffold.model.engine.orchestrator.limit.throttle.slot.slot), ThrottleWait and ThrottleWaitReason (hscaffold.model.engine.orchestrator.limit.throttle.wait), OrchestratorThrottleConfig (hscaffold.model.core.config.orchestrator.throttle.config), ScratchFolder (hscaffold.engine.orchestrator.run.scratch.scratch: path, create, apply, remove), CreditCheck and CreditPolicy as today.",
    "wave": 5
  },
  {
    "id": "K22",
    "title": "Update the READMEs of the engine for the throttle and the scratch folder",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/engine/README.md"
    ],
    "brief": "Update the READMEs of the code the ticket changed in engine/, in the shape of the readme skill (.claude/skills/readme/): status, prose of how it works, Mermaid diagram, structure tree, testing, related documentation.\n\n- src/hscaffold/engine/orchestrator/README.md: describe the machine throttle of engine/orchestrator/limit/throttle/ (MachineThrottle, ThrottleLedger, ThrottleSettingsReader and their errors): the shared folder ~/.hscaffold/throttle, the slot and start caps, the stricter settings of every live repository, the release however an agent ends (holder death, max hold, give_back_run from a run's journal), the hold of the credit check (active_hold, a hold never lengthened, met_by), the forced start past the wait limit. Also cover AgentRun taking its slot in initialize and giving it back in close, AgentRunFactory's throttle argument, ScratchFolder of run/scratch/ (a run's own folder inside <worktree>.tmp, what each run removes, and the empty shared folder that may remain when its creator closes first), and FixedCommand's environment. Add the new folders to the structure tree, and add a short usage example.\n- src/hscaffold/engine/README.md: add the new classes to its class tables, unless the file is a container README (one with no project of its own above other READMEs), in which case leave it.\n\nNo .graphify/ folder is drawn or changed (TKT-29). Specifications to link: REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-09 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), D41 (docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), BR-F5-09 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md). British English, no em dash, every link relative and working. In src/hscaffold/engine/orchestrator/README.md, the section on the scratch folder (around lines 581 to 596) describes ScratchFolder as K16 now builds it: ScratchFolder(beside, run=None, logger=None) makes a folder of its own for each run beside the worktree, create() records what it made, remove() deletes only what this instance made and never a folder it did not make, and AgentRun builds one per run with run=f\"{task_id}-{uuid4().hex}\", while DoneTree keeps ScratchFolder(self.path) with no run and removes it with the tree.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine` prints nothing unless engine is a container.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K25",
    "title": "Turn the parity rows to carried and update the conf and test READMEs",
    "agent": "doc-writer",
    "depends_on": [
      "K17",
      "K21"
    ],
    "files": [
      "docs/technical/parity.md",
      "src/hscaffold/conf/README.md",
      "tests/e2e/README.md",
      "tests/README.md"
    ],
    "brief": "Record what the ticket carries over from the bootstrap harness.\n\n- docs/technical/parity.md: turn the rows `TKT-35` (test TestThrottleParity.test_the_starts_of_a_minute_are_capped) and `.claude/hooks/throttle.py` (test TestThrottleParity.test_an_agent_is_not_started_while_the_provider_is_held) of the checklist from `failing` to `carried`, fill their other columns as the carried rows beside them are filled, and remove their two lines from the list of what the engine lacks. Leave the row `TKT-27`, which is already carried, and every other row as they are. Say in the TKT-35 row that the starts are capped by orchestrator.throttle.max-starts-per-minute (REQ-T06-28), not by the credit budget.\n- src/hscaffold/conf/README.md: mention the two new instructions of the worker and integrator templates (scratch files and checks never restarted in the background), only where it describes the templates.\n- tests/e2e/README.md and tests/README.md: update the lines on the parity rows of the throttle and on the new test folders (tests/engine/orchestrator/limit/throttle/, tests/module/ticket/done/check/lock/, tests/engine/orchestrator/run/agent/agent/, tests/engine/orchestrator/run/scratch/) only where they list such folders. Leave a container README as it is.\n\nSpecifications to link: REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). No .graphify/ folder is changed. British English, no em dash.",
    "done_when": "`uv run pytest tests/e2e/parity -n 2` passes with no xfail left in tests/e2e/parity/progress/test_throttle.py, the two rows read `carried`, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
