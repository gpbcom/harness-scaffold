# 🎫 T8.07: Replay of a reported bug

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F8-06 Replay a reported bug](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [📏 BR-F8-02 Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F8-04 The fleet runs isolated](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)
- [📏 BR-F8-01 The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-05 Bugs are filed through the project-management adapter](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)
- [🗃️ E-F8-02 Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🔀 FL-F8-01 QA run of a release](../../specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [Repository layout](../../technical/layout.md)
- [Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T8.07 adds the replay of a reported bug. It runs from a fingerprint, or from a filed item read through the project-management adapter, which is only read. A new dated BugReplay entry goes on the ledger record (BugReport.replays). The module package src/hscaffold/module/qa/replay/ holds the errors, the finding and item readers, the result text, a process-backed ScriptRunner (an AsyncRunnable per play) and the QaReplayRun runnable with its factory. The command class hscaffold qa replay holds no logic. The tests come first, in eight test-writer tasks (models, errors and finding, item, text, script player, replay run, module entry, command). Eight implementer tasks follow, one concern and one layer each. The last task is a doc-writer task for the qa READMEs: it writes a new command/qa/README.md and also owns src/hscaffold/command/README.md, the README of the folder above it, as check_plan.py asks (TKT-29). That file is held by T3.12 and T6.04, so the ticket waits for them under the start rule.

## 🧐 Assumptions

- The command names and the options `--item`, `--target`, `--times` and `--local`, the settings `qa.target.url`, `qa.ledger-dir` and `qa.runs-dir`, the closest-fingerprint list and the warning on an older build are (Proposed) in UC-F8-06: the roadmap row asks only for the replay from a fingerprint or a filed item, so the plan takes the proposed forms of what it builds and leaves the optional ones out unless the row needs them.
- The repository holds the abstract `ScriptRunner` of T8.05 and no implementation of it, and neither the specifications nor the roadmap say how a stored script is executed: the most conservative option is that the replay plays it through that interface, and the plan states what concrete runner it needs.
- The transport of the optional test-environment contract (restore, clock) is not set by the specifications: the replay states what it cannot restore and labels itself degraded when no contract is given.
- E-F8-04 lists no field for the dated replay entry that UC-F8-06 adds to a finding: its shape is left to the plan, as an addition to the ledger record that changes no existing field.
- E-F8-04 says a fingerprint joins its prefix with an underscore while its example and UC-F8-06 use a dash: the dash of the built model is kept.
- Whether an item read through `read_item` carries the fingerprint is not stated: the plan checks the adapter and records the gap rather than adding a write or a new operation.
- The roadmap has T8.07 name the replay command in a bug's report; the `replay` field and the report of T8.06 already hold it, so the ticket verifies it.
- The command names and the options `--item`, `--target`, `--times` and `--local`, the settings `qa.target.url`, `qa.ledger-dir` and `qa.runs-dir`, the closest-fingerprint list and the warning on an older build are (Proposed) in UC-F8-06: the roadmap row asks only for the replay from a fingerprint or a filed item, so the plan takes the proposed forms of what it builds and leaves the optional ones out unless the row needs them.
- The repository holds the abstract `ScriptRunner` of T8.05 and no implementation of it, and neither the specifications nor the roadmap say how a stored script is executed: the most conservative option is that the replay plays it through that interface, and the plan states what concrete runner it needs.
- The transport of the optional test-environment contract (restore, clock) is not set by the specifications: the replay states what it cannot restore and labels itself degraded when no contract is given.
- E-F8-04 lists no field for the dated replay entry that UC-F8-06 adds to a finding: its shape is left to the plan, as an addition to the ledger record that changes no existing field.
- E-F8-04 says a fingerprint joins its prefix with an underscore while its example and UC-F8-06 use a dash: the dash of the built model is kept.
- Whether an item read through `read_item` carries the fingerprint is not stated: the plan checks the adapter and records the gap rather than adding a write or a new operation.
- The roadmap has T8.07 name the replay command in a bug's report; the `replay` field and the report of T8.06 already hold it, so the ticket verifies it.
- Ledger, scenario and run folders: no setting of harness.yaml gives them, and qa.ledger-dir, qa.scenarios-dir and qa.runs-dir are Proposed. QaReplay uses qa/ledger, qa/scenarios and qa/runs below the project, as ClassVars standing for those settings, as PersonaFlow does with qa/personas. The evidence goes to qa/runs/replay-<fingerprint>-<n>/, the path UC-F8-06 proposes.
- How a stored script is run: the specifications set no protocol, and the repository has only the abstract ScriptRunner of T8.05. The plan adds ProcessScriptRunner, which plays the script once in ScriptPlayRun (an AsyncRunnable built by its factory, the only class that starts the process). The script runs with the engine's interpreter, since the E-F8-02 example is a .py file. It gets the target, the clock, the fixtures and its evidence folder in HSCAFFOLD_QA_* variables, and gives its attempt as a JSON ScriptAttempt on its last stdout line.
- Test-environment contract: the specifications do not say how one is reached. ProcessScriptRunner restores nothing, so a replay from the command line is always labelled degraded and runs against a fresh data set (AC 9). A ScriptRunner that does restore can be given with environment=True. Its failed restore stops with aborted-env (SEReplayEnvironmentAborted) and the ledger is left unchanged (AC 6).
- Isolation (AC 8, BR-F8-04): the replay uses the scenario's fixtures and clock, starts no agent, and removes the credential variables of RunnerSettings from the child's environment. The specifications define no image for running one stored script inside T8.04's container, so the replay does not start that container. The reviewer should check this against AC 8.
- Build: nothing gives the build of the target. The command takes --build <name>, "unknown" by default, and records it in the entry. The Proposed warning on an older build is left out, and so are --times, --local and the closest-fingerprint list. --target is kept, because a script needs the address of the product.
- Quarantine: no store keeps the flaky history of a script. QaReplayRun takes it as an argument, empty from the command line, so a replay from the command line is never quarantined. The tests pass a history that quarantines (AC 7).
- Dated replay entry (E-F8-04 lists no such field): BugReport.replays is a list of BugReplay (date, build, outcome not-reproduced or reproduced, degraded, failed-then, evidence), empty by default. No existing field changes. Ledger files now carry "replays": [], and bug-report.json gains an optional replays property. BugState does not change: proposing the close is the next run's report (out of scope).
- Exit codes: 1 when the replay reproduces the bug (the script failed again), 0 when it is not reproduced on this build, 2 for neither or both of a fingerprint and --item. A replay failure exits with its error's EXIT_CODE (1).
- Item: the fingerprint is read from the item's qa-fp-<fingerprint> label, else from the first word of its title, the shape BugBody of T8.06 files. Only read_item is called. A Degradation, a refused read or an item with no fingerprint is an SEReplayItemUnreadable. No operation is added to the adapter.
- AC 10 needs no code: BugFingerprint.REPLAY_COMMAND and BugBody.body of T8.06 already name `hscaffold qa replay <fingerprint>`, and K07 checks them with tests. The fingerprint keeps the dash of the built model.
- src/hscaffold/command/README.md is held by T3.12 and T6.04, but check_plan.py requires a task of this plan to own it, as the README of the folder above command/qa/ (TKT-29, LV-P0-02). K17 owns it and changes only the lines about the qa group (a link to the new command/qa/README.md and the replay command). Under the start rule (TKT-16), T8.07 therefore waits until T3.12 and T6.04 are done.
- Tests are in tests/e2e/qa/replay/ as TICKET.md asks, mirroring src/hscaffold/module/qa/replay/. The model tests are in tests/model/module/qa/bug/ and the command tests in tests/command/qa/, the folders those layers already use.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11), [K12](#k12), [K13](#k13) | 3 of 3 |
| 4 | [K14](#k14) | 1 of 1 |
| 5 | [K15](#k15) | 1 of 1 |
| 6 | [K16](#k16) | 1 of 1 |
| 7 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the BugReplay model, its enum and BugReport.replays | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the replay errors and of ReplayFinding | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of ReplayItem, the fingerprint read from a filed item | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of ReplayText, the result lines | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the script player: ScriptPlayRun, its factory and ProcessScriptRunner | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of QaReplayRun and its factory | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of QaReplay, the module entry, and of the replay command named in a report | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the hscaffold qa replay command | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) BugReplay model, ReplayOutcome enum and BugReport.replays | 🐍 implementer | [K01](#k01) | [K12](#k12), [K14](#k14), [K17](#k17) |
| 2 | [K10](#k10) Replay errors and ReplayFinding | 🐍 implementer | [K02](#k02) | [K11](#k11), [K13](#k13), [K14](#k14) |
| 3 | [K11](#k11) ReplayItem, the fingerprint read from a filed item | 🐍 implementer | [K03](#k03), [K10](#k10) | [K15](#k15) |
| 3 | [K12](#k12) ReplayText, the result lines of a replay | 🐍 implementer | [K04](#k04), [K09](#k09) | [K14](#k14) |
| 3 | [K13](#k13) Script player: ScriptPlayRun, its factory and ProcessScriptRunner | 🐍 implementer | [K05](#k05), [K10](#k10) | [K14](#k14) |
| 4 | [K14](#k14) QaReplayRun and its factory | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10), [K12](#k12), [K13](#k13) | [K15](#k15) |
| 5 | [K15](#k15) QaReplay, the module entry of the replay | 🐍 implementer | [K07](#k07), [K11](#k11), [K14](#k14) | [K16](#k16), [K17](#k17) |
| 6 | [K16](#k16) The hscaffold qa replay command class | 🐍 implementer | [K08](#k08), [K15](#k15) | [K17](#k17) |
| 7 | [K17](#k17) READMEs of the qa module, the qa models, the qa command group and the command layer | 📝 doc-writer | [K09](#k09), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the BugReplay model, its enum and BugReport.replays"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the replay errors and of ReplayFinding"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of ReplayItem, the fingerprint read from a filed item"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of ReplayText, the result lines"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the script player: ScriptPlayRun, its factory and ProcessScriptRunner"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of QaReplayRun and its factory"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of QaReplay, the module entry, and of the replay command named in a report"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the hscaffold qa replay command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>BugReplay model, ReplayOutcome enum and BugReport.replays"]:::implementer
    K10["K10 · 🐍 implementer<br/>Replay errors and ReplayFinding"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>ReplayItem, the fingerprint read from a filed item"]:::implementer
    K12["K12 · 🐍 implementer<br/>ReplayText, the result lines of a replay"]:::implementer
    K13["K13 · 🐍 implementer<br/>Script player: ScriptPlayRun, its factory and ProcessScriptRunner"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>QaReplayRun and its factory"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>QaReplay, the module entry of the replay"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The hscaffold qa replay command class"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the qa module, the qa models, the qa command group and the command layer"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K10 --> K11
  K04 --> K12
  K09 --> K12
  K05 --> K13
  K10 --> K13
  K06 --> K14
  K09 --> K14
  K10 --> K14
  K12 --> K14
  K13 --> K14
  K07 --> K15
  K11 --> K15
  K14 --> K15
  K08 --> K16
  K15 --> K16
  K09 --> K17
  K15 --> K17
  K16 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the BugReplay model, its enum and BugReport.replays

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/bug/replay/test_replay.py`
- `tests/model/module/qa/bug/replay/test_enums.py`
- `tests/model/module/qa/bug/test_replays.py`
- `tests/model/module/qa/bug/test_bug.py`
- `tests/module/qa/bug/ledger/test_ledger.py`

**Done when:** `uv run pytest tests/model/module/qa/bug/replay tests/model/module/qa/bug/test_replays.py -n 2` collects every test, and they fail only because hscaffold.model.module.qa.bug.replay is missing. `uv run pytest tests/model/module/qa/bug/test_bug.py tests/module/qa/bug/ledger/test_ledger.py -n 2` passes on the current code. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the dated replay entry that UC-F8-06 adds to a finding (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md, step 7 and alternative flow 2), as an addition to the ledger record of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) that changes no existing field. BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) applies: the script decides the outcome.

- tests/model/module/qa/bug/replay/test_replay.py: one TestBugReplay class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Add the cases of check_failed_then: reproduced without failed-then, and not-reproduced with it, raise SEBugReplayFailedThenMismatch. Also check that a datetime is refused for date and a bool for failed-then. Use the kebab-case JSON keys (failed-then) in the round trip.
- tests/model/module/qa/bug/replay/test_enums.py: one TestEnums class for ReplayOutcome (values kebab-case, unique, members).
- tests/model/module/qa/bug/test_replays.py: one TestBugReportReplays class. Build a BugReport from FleetContract(ContractName.BUG_REPORT).example() (hscaffold.module.qa.contract.contract, hscaffold.model.module.qa.enums) and check the following. A report without replays gets an empty list. Replays given as mappings come back as BugReplay. None becomes []. A non-list, or one invalid item, raises SEBugReportInvalidReplays. A report with replays round-trips through model_dump(mode="json", by_alias=True). Every other field stays the same.
- tests/model/module/qa/bug/test_bug.py and tests/module/qa/bug/ledger/test_ledger.py: change them only if they assert the exact set of keys or the exact bytes of a dumped report, so they accept the new replays key. Otherwise leave them as they are.

Rules: AGENT.md "Tests" (no __init__.py, one Test&lt;Subject> class per file, sentence names, pytest.raises on the specific exception, parametrize). Import the exceptions from their package. Write against the interface below only: the code does not exist yet.

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):
- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = "not-reproduced" (the script passed on the build), REPRODUCED = "reproduced" (the script failed again).

Module hscaffold.model.module.qa.bug.replay.replay:
- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)
  - date: datetime.date: the day of the replay. validate_date(mode="before") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate
  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild
  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome
  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded
  - failed_then: Optional[int] = None (JSON key "failed-then"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen
  - evidence: List[str] = []: relative paths with "/". None becomes [] -> SEBugReplayInvalidEvidence
  - @model_validator(mode="after") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch
  - extra="forbid": an unknown key is refused as in the other qa models.

Package hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.

Changed: hscaffold.model.module.qa.bug.bug.BugReport gains
- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key "replays". validate_replays(mode="before") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).
- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.
- Every existing field, validator and rule is unchanged, and a ledger file without "replays" still loads.

### <a id="k02"></a>K02: Tests of the replay errors and of ReplayFinding

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/exception/test_replay_errors.py`
- `tests/e2e/qa/replay/finding/test_finding.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/exception tests/e2e/qa/replay/finding -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the replay's errors and of ReplayFinding. ReplayFinding reads the finding from the ledger and checks that its script and its scenario still exist: UC-F8-06 step 2 and its error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), the ledger of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) and the scenario files of E-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md). The acceptance criteria are 4 (unknown fingerprint, nothing written) and 5 (missing script, path named), under BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

- test_replay_errors.py: one TestReplayErrors class. Every error is an SEReplayError and an SEQaError, keeps its cause and its action, and has the EXIT_CODE of the interface (USAGE for SEReplayArgumentInvalid, FAILURE for the others). Follow tests/module/qa/report/exception/test_report_errors.py.
- test_finding.py: one TestReplayFinding class, on a tmp project. Write a ledger file with BugLedger(folder).write(BugReport built from FleetContract(ContractName.BUG_REPORT).example()). Write a scenario file &lt;scenarios>/&lt;release>/&lt;scenario>.yaml whose id is the report's scenario, from FleetContract(ContractName.SCENARIO).example(), dumped with ScenarioStore(root).write. Then cover these cases:
  - report() gives the report.
  - An unknown fingerprint raises SEReplayFingerprintUnknown, and the ledger folder is left unchanged.
  - script() gives project / report.script when the file exists. A missing file raises SEReplayScriptMissing whose cause names the relative path with "/".
  - scenario() gives the QaScenario. A missing or unreadable scenario file raises SEReplayScenarioMissing.

Rules: AGENT.md "Tests", real files in tmp_path, no unittest.mock. A coroutine runs through asyncio.run (the async-test rule). Write against the interface below only.

Interface (the tests and the code meet on it): Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:
- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)
- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given
- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names "aborted-env"
- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint
- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint
- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project
- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with "/"
- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout
Each is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.

Module hscaffold.module.qa.replay.finding.finding:
- class ReplayFinding
  - SCENARIO_SUFFIX: ClassVar[str] = ".yaml"
  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)
  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.
  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).
  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob("*/" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.
  - It logs at ERROR before each raise and never logs a value of the finding.
Prerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.

### <a id="k03"></a>K03: Tests of ReplayItem, the fingerprint read from a filed item

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/item/test_item.py`
- `tests/e2e/qa/replay/item/stand_in_tool.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/item -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of ReplayItem, which reads the fingerprint of a filed item through the project-management adapter, read only. This covers UC-F8-06 alternative flow 1 and acceptance criterion 3 of TICKET.md: the fingerprint is read from the item and nothing is written to the tool (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It also covers BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) and the read_item operation of docs/technical/interfaces/pm-tool.md.

- stand_in_tool.py: one class StandInTool, a subclass of NoToolAdapter (hscaffold.extension.adapter.pm.none.none). It returns a BoardItem it is given (or a Degradation, or raises SEProjectToolRefusedError) from read_item, and records the name of every other method called, so a test can assert that no write method ran.
- test_item.py: one TestReplayItem class. Cover these cases:
  - The label qa-fp-&lt;fingerprint> gives the fingerprint (the shape BugBody.labels files).
  - With no such label, the first word of the title gives it (the shape BugBody.title files).
  - A custom label_prefix is used.
  - A Degradation, a refused read, or an item with no fingerprint raises SEReplayItemUnreadable.
  - Only read_item is called.

Build BoardItem with its required fields (roadmap_id, kind, title...) as the pm adapter tests do. Rules: AGENT.md "Tests", no unittest.mock. Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.item.item:
- class ReplayItem
  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX ("qa-fp-", hscaffold.module.qa.bug.body.body.BugBody).
  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.
  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.
Errors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).
Prerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r"^(bug|ux|amb|td)-[0-9a-f]{16}$" (hscaffold.model.module.qa.bug.bug).

### <a id="k04"></a>K04: Tests of ReplayText, the result lines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/text/test_text.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/text -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of ReplayText, which gives the lines a replay prints: UC-F8-06 step 6 and alternative flow 2, error flow 4 (quarantine) and alternative flow 4 (degraded) (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). The acceptance criteria of TICKET.md are 1 (the failed then line, its specification quotation, the evidence paths and the build), 2 ("not reproduced on this build"), 7 (quarantined), 9 (degraded) and 11 (the same lines on the three systems apart from paths, NFR-PLAT-01 of docs/specs/05-non-functional/platforms.md). BR-F8-02 applies (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

One TestReplayText class. Build the BugReport from FleetContract(ContractName.BUG_REPORT).example() and the QaScenario from FleetContract(ContractName.SCENARIO).example() (hscaffold.module.qa.contract.contract). Build the BugReplay directly. Cover these cases:
- A reproduced replay prints REPRODUCED, then the then line at failed_then, then the quote with the spec refs, then one Evidence line per sorted path.
- Not reproduced prints NOT_REPRODUCED and no Failed line.
- The DEGRADED and QUARANTINED lines come first when they apply.
- A failed_then out of range prints FAILED_INDEX.
- The same input gives the same lines twice.
- No line holds a backslash, a date or an ANSI escape.

Rules: AGENT.md "Tests". Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.text.text:
- class ReplayText
  - DEGRADED: ClassVar[str] = "Degraded: no test-environment contract, the script ran against a fresh data set."
  - QUARANTINED: ClassVar[str] = "Quarantined: the script of {scenario} is quarantined, no verdict is recorded."
  - REPRODUCED: ClassVar[str] = "Reproduced {fingerprint} on build {build}."
  - NOT_REPRODUCED: ClassVar[str] = "Not reproduced on this build: {build}."
  - FAILED_THEN: ClassVar[str] = "Failed: {line}"
  - FAILED_INDEX: ClassVar[str] = "Failed: then line {index}."
  - QUOTE: ClassVar[str] = "Specification ({refs}): \"{quote}\""
  - EVIDENCE: ClassVar[str] = "Evidence: {path}"
  - __init__(self, logger: Optional[Logger] = None) -> None
  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:
    - DEGRADED when replay.degraded.
    - QUARANTINED.format(scenario=scenario.id) when quarantined.
    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=", ".join(report.spec_refs), quote=report.quote) when report.quote is set.
    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).
    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with "/" separators.
    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.
Prerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = "not-reproduced" and REPRODUCED = "reproduced". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].

### <a id="k05"></a>K05: Tests of the script player: ScriptPlayRun, its factory and ProcessScriptRunner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/script/run/test_run.py`
- `tests/e2e/qa/replay/script/run/helpers.py`
- `tests/e2e/qa/replay/script/run/factory/test_factory.py`
- `tests/e2e/qa/replay/script/runner/test_runner.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/script -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the concrete ScriptRunner the replay uses to play a stored script once: UC-F8-06 step 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It does this with the same fixtures and clock as the scenario and starts no agent (BR-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md, acceptance criterion 8). It holds no credential (NFR-SEC-07 of docs/specs/05-non-functional/security.md). BR-F8-02 applies (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md). The script is a Python file (E-F8-02 example qa/scripts/1.4/test_sc_0042.py, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).

- helpers.py: writes a sample script into tmp_path as text, never as a module of tests/. The script reads the HSCAFFOLD_QA_* variables, writes one evidence file in HSCAFFOLD_QA_EVIDENCE, and prints, as its last stdout line, a JSON ScriptAttempt (scenario, passed, failed-then, outcome, evidence). A flag file in its folder sets whether it passes (the bug fixed) or fails at then line 0. It also writes variants that print nothing, print no JSON, or sleep past a short timeout, and a sample QaScenario with fixtures and a clock (FleetContract(ContractName.SCENARIO).example()).
- script/run/test_run.py: one TestScriptPlayRun class, through execute(). Cover these cases:
  - The attempt is read from the last line, and a failed then gives passed False and failed_then 0.
  - The child sees the target, the clock (ISO 8601), the fixtures joined by "," and the evidence folder.
  - A variable named in hidden (for example a token variable set with monkeypatch) is absent from the child.
  - No output, invalid JSON, a scenario mismatch or a timeout raises SEReplayScriptUnreadable, and close() leaves no process running.
- script/run/factory/test_factory.py: one TestScriptPlayRunFactory class. create() gives a new, uninitialised ScriptPlayRun with the same arguments each time.
- script/runner/test_runner.py: one TestProcessScriptRunner class. Cover these cases:
  - restore() does nothing and raises nothing.
  - play(scenario.id) gives the ScriptAttempt of the sample script, the same on two plays of the same build.
  - It is a ScriptRunner.

Use sys.executable for the interpreter. A coroutine runs through asyncio.run. Rules: AGENT.md "Tests", no unittest.mock. Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.script.run.run:
- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)
  - TIMEOUT_S: ClassVar[float] = 600.0
  - TARGET_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_TARGET". CLOCK_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_CLOCK". FIXTURES_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_FIXTURES". EVIDENCE_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_EVIDENCE"
  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)
  - async initialize(self) -> None: creates folder (parents included).
  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (",".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with "/". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.
  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.
  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.

Module hscaffold.module.qa.replay.script.run.factory.factory:
- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.

Module hscaffold.module.qa.replay.script.runner.runner:
- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)
  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None
  - plays: int, the plays so far, 0 at first
  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.
  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.
Errors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.
Prerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key "failed-then", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].

### <a id="k06"></a>K06: Tests of QaReplayRun and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/run/run/conftest.py`
- `tests/e2e/qa/replay/run/run/helpers.py`
- `tests/e2e/qa/replay/run/run/stand_in_runner.py`
- `tests/e2e/qa/replay/run/run/test_outcome.py`
- `tests/e2e/qa/replay/run/run/test_refusal.py`
- `tests/e2e/qa/replay/run/run/test_label.py`
- `tests/e2e/qa/replay/run/factory/test_factory.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/run -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of QaReplayRun, the runnable that replays one finding. It reads the finding, restores the environment when a contract is given, plays the script once, prints the result and records a dated replay. This covers UC-F8-06 main, alternative and error flows (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) and E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md). The acceptance criteria of TICKET.md are 1, 2, 4, 5, 6, 7, 8 and 9.

- stand_in_runner.py: StandInRunner(ScriptRunner) plays a scripted list of ScriptAttempt, counts restore and play calls, and raises SEVerdictRestoreFailed from restore when told to.
- helpers.py and conftest.py: a tmp project with qa/ledger (a BugReport from FleetContract(ContractName.BUG_REPORT).example() written by BugLedger), qa/scenarios/&lt;release>/&lt;scenario>.yaml and the report's script file, plus a fixed today.
- test_outcome.py, TestOutcome:
  - A failing attempt gives REPRODUCED with failed_then, and lines with the failed then line, the quote and the evidence relative to the project.
  - Two runs on the same build give the same lines and two entries in report.replays (AC 1).
  - A passing attempt gives NOT_REPRODUCED, a "Not reproduced on this build" line and a recorded entry (AC 2).
  - restore is called once and play once when environment is True.
- test_refusal.py, TestRefusal:
  - An unknown fingerprint raises SEReplayFingerprintUnknown and writes nothing (AC 4).
  - A missing script raises SEReplayScriptMissing naming the path (AC 5).
  - A missing scenario raises SEReplayScenarioMissing.
  - A failed restore raises SEReplayEnvironmentAborted, and the ledger bytes are unchanged (AC 6).
- test_label.py, TestLabel:
  - A flaky_history that quarantines (two True of the last five) still plays, prints the Quarantined line and writes no entry (AC 7).
  - environment False calls no restore and gives a degraded entry with the Degraded line (AC 9).
  - With runner None, a ProcessScriptRunner plays the scenario's script in runs_folder/replay-&lt;fingerprint>-1 with the scenario's fixtures and clock. Use a sample script that prints a JSON attempt as its last line and checks HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_CLOCK (AC 8).
  - No module of hscaffold.extension.adapter.ai is imported by hscaffold.module.qa.replay.run.run.
- run/factory/test_factory.py, TestQaReplayRunFactory: create() gives a new, uninitialised QaReplayRun each call.

Run through asyncio.run(run.execute()). Rules: AGENT.md "Tests", at most five Python files a folder (conftest.py excluded), no unittest.mock. Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.run.run:
- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)
  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None
  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.
  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f"replay-{fingerprint}-{len(report.replays) + 1}". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.
  - async run(self) -> None:
    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, "aborted-env" named) and nothing is written. Otherwise there is no restore and the replay is degraded.
    - attempt = await runner.play(scenario.id), exactly once.
    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with "/", or p as given when folder is not below project.
    - lines = ReplayText().lines(report, scenario, replay, quarantined).
    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.
  - async close(self) -> None: safe after a failed or partial initialize.
  - It imports no AI coding tool adapter and starts no agent.

Module hscaffold.module.qa.replay.run.factory.factory:
- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.

Used interfaces:
- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.
- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = "Degraded: no test-environment contract, the script ran against a fresh data set.", QUARANTINED = "Quarantined: the script of {scenario} is quarantined, no verdict is recorded.", REPRODUCED = "Reproduced {fingerprint} on build {build}.", NOT_REPRODUCED = "Not reproduced on this build: {build}.", FAILED_THEN = "Failed: {line}", EVIDENCE = "Evidence: {path}".
- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.
- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.
- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].
- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).

### <a id="k07"></a>K07: Tests of QaReplay, the module entry, and of the replay command named in a report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/replay/replay/helpers.py`
- `tests/e2e/qa/replay/replay/stand_in_tool.py`
- `tests/e2e/qa/replay/replay/test_fingerprint.py`
- `tests/e2e/qa/replay/replay/test_item.py`
- `tests/e2e/qa/replay/replay/test_usage.py`
- `tests/e2e/qa/replay/report/test_report.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/replay -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/e2e/qa/replay/report -n 2` passes on the current code. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the end-to-end tests of QaReplay on a sample bug: UC-F8-06 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md: stdout and exit code are the interface) and NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).

- helpers.py: a tmp project with qa/ledger/&lt;fingerprint>.json (a BugReport from FleetContract(ContractName.BUG_REPORT).example(), with its script field set to a sample script path), qa/scenarios/&lt;release>/&lt;scenario>.yaml and the sample script as text. The script prints a JSON ScriptAttempt as its last stdout line. A flag file makes it pass (a fixed build) or fail at then line 0. Also a TerminalConsole the test reads back: follow tests/e2e/qa/runner/doctor/test_doctor.py for how its output is captured.
- stand_in_tool.py: StandInTool, a subclass of NoToolAdapter (hscaffold.extension.adapter.pm.none.none). It returns a BoardItem labelled qa-fp-&lt;fingerprint> from read_item and records any other method called.
- test_fingerprint.py, TestFingerprint:
  - Two replays on the same build print the same lines (the failed then line, the quotation, the evidence paths and the build) and return ExitCode.FAILURE (AC 1).
  - With the flag set, it prints "Not reproduced on this build", returns ExitCode.SUCCESS and a passing replay is recorded (AC 2).
  - The lines hold no backslash and differ between two projects only in paths (AC 11).
  - The replay is degraded with the default runner (AC 9).
- test_item.py, TestItem: QaReplay(project, item="42", adapter=StandInTool(...)) replays the same script, and only read_item was called (AC 3).
- test_usage.py, TestUsage:
  - Neither or both of fingerprint and item raises SEReplayArgumentInvalid (EXIT_CODE USAGE).
  - An unknown fingerprint raises SEReplayFingerprintUnknown and leaves qa/ledger unchanged (AC 4).
  - A missing script raises SEReplayScriptMissing naming the path (AC 5).
  - A stand-in ScriptRunner whose restore raises SEVerdictRestoreFailed, with environment=True, raises SEReplayEnvironmentAborted and leaves the ledger bytes unchanged (AC 6).
- report/test_report.py, TestReport (AC 10, existing code): BugFingerprint().replay(fp) == f"hscaffold qa replay {fp}", and BugBody().body(report) holds a Replay section with that command.

Run coroutines through asyncio.run. Rules: AGENT.md "Tests", at most five Python files a folder, no unittest.mock. Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.replay:
- class QaReplay
  - LEDGER_FOLDER: ClassVar[str] = "qa/ledger". SCENARIOS_FOLDER: ClassVar[str] = "qa/scenarios". RUNS_FOLDER: ClassVar[str] = "qa/runs". CONFIG_FILE: ClassVar[str] = "harness.yaml". BUILD: ClassVar[str] = "unknown"
  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None
  - async replay(self) -> ExitCode:
    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.
    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.
    - hidden = RunnerSettingsSection().read().credential_variables.
    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().
    - It prints each of run.lines with console.text(line).
    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.
    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.
Used interfaces:
- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.
- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-&lt;fp> or the first word of the title.
- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).
- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): "Reproduced {fingerprint} on build {build}.", "Failed: {line}", "Specification ({refs}): \"{quote}\"", "Evidence: {path}", "Not reproduced on this build: {build}." and "Degraded: no test-environment contract, the script ran against a fresh data set.".
- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).
- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = "hscaffold qa replay {fingerprint}". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds "## Replay" and the report's replay command.

### <a id="k08"></a>K08: Tests of the hscaffold qa replay command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/command/qa/test_replay.py`
- `tests/command/qa/test_qa.py`

**Done when:** `uv run pytest tests/command/qa/test_replay.py -n 2` collects every test, and they fail only because hscaffold.command.qa.replay is missing. `uv run pytest tests/command/qa/test_qa.py -n 2` fails only on the missing replay command, if it lists the commands. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the command class of `hscaffold qa replay <fingerprint>` and `hscaffold qa replay --item <reference>`. It is a command class that holds no logic and calls the module QaReplay: UC-F8-06 trigger (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) and docs/technical/architecture.md#the-six-layers. The acceptance criteria are 1, 2, 4 and 11 of TICKET.md, through the command line, with the exit codes of the interface.

- tests/command/qa/test_replay.py: one TestQaReplayCommand class, following tests/command/qa/test_doctor.py for how the Typer app is invoked and the project root set. On a tmp project, build a sample bug: a ledger file qa/ledger/&lt;fingerprint>.json from FleetContract(ContractName.BUG_REPORT).example() with its script set, the scenario file in qa/scenarios/&lt;release>/ and a sample script written as text that prints a JSON ScriptAttempt as its last stdout line. Cover these cases:
  - `qa replay <fingerprint>` exits 1 and prints the failed then line, the quotation, the evidence and the build.
  - Two invocations print the same output.
  - The script passing (a flag file) exits 0 and prints "Not reproduced on this build".
  - An unknown fingerprint exits non-zero and writes no ledger change.
  - No argument at all exits 2.
  - `--help` lists --item, --target and --build.
- tests/command/qa/test_qa.py: update it only if it lists the commands of the qa group, so it expects replay beside personas and doctor.

Rules: AGENT.md "Tests", no unittest.mock. Write against the interface below only.

Interface (the tests and the code meet on it): Module hscaffold.command.qa.replay:
- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)
  - NAME: ClassVar[str] = "replay". HELP: ClassVar[str] = "Replay a reported bug from its fingerprint or its filed item.". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: returns self.replay
  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option("--item", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option("--target", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option("--build", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.
- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.
- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).
Used: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: "Reproduced {fingerprint} on build {build}.", "Failed: {line}", "Specification ({refs}): \"{quote}\"", "Evidence: {path}", "Not reproduced on this build: {build}." and "Degraded: no test-environment contract, the script ran against a fresh data set.". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.

### <a id="k09"></a>K09: BugReplay model, ReplayOutcome enum and BugReport.replays

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/bug/replay/__init__.py`
- `src/hscaffold/model/module/qa/bug/replay/enums.py`
- `src/hscaffold/model/module/qa/bug/replay/replay.py`
- `src/hscaffold/model/module/qa/bug/replay/exception/__init__.py`
- `src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`
- `src/hscaffold/model/module/qa/bug/bug.py`
- `src/hscaffold/model/module/qa/bug/exception/__init__.py`
- `src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`
- `src/hscaffold/module/qa/contract/schema/bug-report.json`

**Done when:** `uv run pytest tests/model/module/qa/bug tests/module/qa/bug tests/module/qa/contract -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/qa/bug` and `uv run mypy src/hscaffold/model/module/qa/bug` print no error.

**Brief:**

Add the dated replay entry of a finding, which UC-F8-06 step 7 and alternative flow 2 record (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It is an addition to the ledger record of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) that changes no existing field. BR-F8-02 applies: the script decides the outcome (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

- Create the model package hscaffold.model.module.qa.bug.replay: ReplayOutcome in enums.py, BugReplay in replay.py (on QaModel, written like BugOccurrence of hscaffold/model/module/qa/bug/occurrence/occurrence.py) and its exceptions in exception/bug_replay_exceptions.py, re-exported by exception/__init__.py in a sorted __all__.
- Add BugReport.replays with its validator and SEBugReportInvalidReplays (in bug_report_exceptions.py, sorted after the base, and re-exported by exception/__init__.py). Change nothing else in BugReport.
- In src/hscaffold/module/qa/contract/schema/bug-report.json, add the optional "replays" property: an array of objects with date (YYYY-MM-DD), build, outcome (enum not-reproduced or reproduced), degraded (boolean), failed-then (integer >= 0 or null) and evidence (array of strings), with additionalProperties false. Do not add it to "required".

Rules: AGENT.md and the Harness-Scaffold section. Models are Pydantic, import only hscaffold.model and hscaffold.core.exception, and never log. They have no @classmethod. Every field has Field(description=...) and a validate_&lt;field> with mode="before". extra="forbid". Kebab-case enum values. Google docstrings with Attributes, and British English. Exceptions start with SE and the base comes first.

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):
- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = "not-reproduced" (the script passed on the build), REPRODUCED = "reproduced" (the script failed again).

Module hscaffold.model.module.qa.bug.replay.replay:
- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)
  - date: datetime.date: the day of the replay. validate_date(mode="before") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate
  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild
  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome
  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded
  - failed_then: Optional[int] = None (JSON key "failed-then"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen
  - evidence: List[str] = []: relative paths with "/". None becomes [] -> SEBugReplayInvalidEvidence
  - @model_validator(mode="after") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch
  - extra="forbid": an unknown key is refused as in the other qa models.

Package hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.

Changed: hscaffold.model.module.qa.bug.bug.BugReport gains
- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key "replays". validate_replays(mode="before") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).
- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.
- Every existing field, validator and rule is unchanged, and a ledger file without "replays" still loads.

### <a id="k10"></a>K10: Replay errors and ReplayFinding

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/__init__.py`
- `src/hscaffold/module/qa/replay/exception/__init__.py`
- `src/hscaffold/module/qa/replay/exception/replay_errors.py`
- `src/hscaffold/module/qa/replay/finding/__init__.py`
- `src/hscaffold/module/qa/replay/finding/finding.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/exception tests/e2e/qa/replay/finding -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Create the package hscaffold.module.qa.replay, with its error family and ReplayFinding. ReplayFinding reads a finding from the ledger and checks that its script and its scenario still exist: UC-F8-06 step 2 and error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), E-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

- exception/replay_errors.py: the SEReplayError family, written like hscaffold/module/qa/bug/exception/bug_errors.py, each class with its EXIT_CODE ClassVar and docstring. exception/__init__.py re-exports them in a sorted __all__.
- finding/finding.py: ReplayFinding, as the interface says. It logs DEBUG and INFO for what it reads, and ERROR just before each raise. Messages follow the exception-and-log-messages skill: one sentence per line, the first ending with `# noqa: E501`, cause and action. Never quote a value of the finding beyond the fingerprint and the script path.
- src/hscaffold/module/qa/replay/__init__.py is empty.

Rules: AGENT.md and its Harness-Scaffold section (layers: module imports engine, extension, core and model, never command). One class per file, banners, Google docstrings, typing from typing, no `|` unions, no Any, utf-8 encoding, lazy logging, the logger as the last argument.

Interface (the tests and the code meet on it): Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:
- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)
- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given
- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names "aborted-env"
- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint
- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint
- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project
- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with "/"
- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout
Each is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.

Module hscaffold.module.qa.replay.finding.finding:
- class ReplayFinding
  - SCENARIO_SUFFIX: ClassVar[str] = ".yaml"
  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)
  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.
  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).
  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob("*/" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.
  - It logs at ERROR before each raise and never logs a value of the finding.
Prerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.

### <a id="k11"></a>K11: ReplayItem, the fingerprint read from a filed item

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/item/__init__.py`
- `src/hscaffold/module/qa/replay/item/item.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/item -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/item` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Write ReplayItem, which reads the fingerprint of a filed item through the project-management adapter and never writes to the tool. This covers UC-F8-06 alternative flow 1 and its "Adapters involved" (read only) (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) and read_item of docs/technical/interfaces/pm-tool.md#operations. The item carries the fingerprint the way T8.06 files it: the label BugBody.LABEL_PREFIX + fingerprint, and the fingerprint as the first word of the title.

Write one class in item/item.py and an empty item/__init__.py. Log DEBUG for the decision (label or title), INFO for the fingerprint found, and ERROR before each raise. Never log the title or the body of the item.

Rules: AGENT.md and its Harness-Scaffold section (a module imports the extension interface ProjectToolAdapter, never a concrete adapter). One class per file, banners, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument. Messages follow the exception-and-log-messages skill.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.item.item:
- class ReplayItem
  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX ("qa-fp-", hscaffold.module.qa.bug.body.body.BugBody).
  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.
  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.
Errors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).
Prerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r"^(bug|ux|amb|td)-[0-9a-f]{16}$" (hscaffold.model.module.qa.bug.bug).

### <a id="k12"></a>K12: ReplayText, the result lines of a replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/text/__init__.py`
- `src/hscaffold/module/qa/replay/text/text.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/text -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/text` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Write ReplayText, which gives the lines a replay prints: UC-F8-06 step 6, alternative flows 2 and 4 and error flow 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). The lines are the failed then line with its specification quotation, the evidence paths and the build, or "not reproduced on this build", with the degraded and quarantined labels. They must be the same on Windows, macOS and Linux apart from paths (NFR-PLAT-01 of docs/specs/05-non-functional/platforms.md, acceptance criterion 11), under BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

Write one class in text/text.py and an empty text/__init__.py. The texts are ClassVar constants, exactly as the interface gives them. Log DEBUG with the count of lines only, never their text.

Rules: AGENT.md and its Harness-Scaffold section. One class per file, banners, Google docstrings with every constant under Attributes, typing from typing, lazy logging, the logger as the last argument, British English.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.text.text:
- class ReplayText
  - DEGRADED: ClassVar[str] = "Degraded: no test-environment contract, the script ran against a fresh data set."
  - QUARANTINED: ClassVar[str] = "Quarantined: the script of {scenario} is quarantined, no verdict is recorded."
  - REPRODUCED: ClassVar[str] = "Reproduced {fingerprint} on build {build}."
  - NOT_REPRODUCED: ClassVar[str] = "Not reproduced on this build: {build}."
  - FAILED_THEN: ClassVar[str] = "Failed: {line}"
  - FAILED_INDEX: ClassVar[str] = "Failed: then line {index}."
  - QUOTE: ClassVar[str] = "Specification ({refs}): \"{quote}\""
  - EVIDENCE: ClassVar[str] = "Evidence: {path}"
  - __init__(self, logger: Optional[Logger] = None) -> None
  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:
    - DEGRADED when replay.degraded.
    - QUARANTINED.format(scenario=scenario.id) when quarantined.
    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=", ".join(report.spec_refs), quote=report.quote) when report.quote is set.
    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).
    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with "/" separators.
    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.
Prerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = "not-reproduced" and REPRODUCED = "reproduced". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].

### <a id="k13"></a>K13: Script player: ScriptPlayRun, its factory and ProcessScriptRunner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/script/__init__.py`
- `src/hscaffold/module/qa/replay/script/run/__init__.py`
- `src/hscaffold/module/qa/replay/script/run/run.py`
- `src/hscaffold/module/qa/replay/script/run/factory/__init__.py`
- `src/hscaffold/module/qa/replay/script/run/factory/factory.py`
- `src/hscaffold/module/qa/replay/script/runner/__init__.py`
- `src/hscaffold/module/qa/replay/script/runner/runner.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/script -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/script` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Write the concrete ScriptRunner the replay needs to play a stored script once, as TICKET.md's assumption asks. The repository holds only the abstract ScriptRunner of T8.05 (hscaffold.module.qa.verdict.runner.runner). This covers UC-F8-06 step 5 and alternative flow 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It uses the scenario's fixtures and clock and starts no agent (BR-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md). It removes the credential variables from the child (NFR-SEC-07, docs/specs/05-non-functional/security.md). A replay takes one script's time and no tokens (NFR-PERF-08, docs/specs/05-non-functional/performance.md). The script is a Python file (E-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).

- script/run/run.py: ScriptPlayRun, the only class that starts a process. It is an AsyncRunnable, one per play, built only by its factory (the process-runnable and runnable-factory rules). Use asyncio.create_subprocess_exec, never a shell. Wait with asyncio.wait_for on timeout_s and kill the process in close().
- script/run/factory/factory.py: ScriptPlayRunFactory on RunnableFactory, like hscaffold/module/qa/report/run/factory/factory.py.
- script/runner/runner.py: ProcessScriptRunner. restore() logs a WARNING that no test-environment contract restores the product. play() creates a ScriptPlayRun through the factory and awaits its execute().
- The __init__.py files are empty.

Logging: INFO for the play done (scenario ID, exit code, duration_ms), DEBUG for the steps, WARNING for the restore that cannot be done, ERROR before each raise. Never log stdout, stderr or environment values.

Rules: AGENT.md and its Harness-Scaffold section (lifecycle: initialize, run and close take no arguments, results are read from attributes, close is safe after a partial initialize). One class per file, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, units in names (timeout_s, duration_ms), lazy logging, the logger as the last argument, never passed when creating a class.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.script.run.run:
- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)
  - TIMEOUT_S: ClassVar[float] = 600.0
  - TARGET_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_TARGET". CLOCK_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_CLOCK". FIXTURES_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_FIXTURES". EVIDENCE_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_EVIDENCE"
  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)
  - async initialize(self) -> None: creates folder (parents included).
  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (",".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with "/". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.
  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.
  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.

Module hscaffold.module.qa.replay.script.run.factory.factory:
- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.

Module hscaffold.module.qa.replay.script.runner.runner:
- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)
  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None
  - plays: int, the plays so far, 0 at first
  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.
  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.
Errors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.
Prerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key "failed-then", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].

### <a id="k14"></a>K14: QaReplayRun and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K10](#k10), [K12](#k12), [K13](#k13) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/run/__init__.py`
- `src/hscaffold/module/qa/replay/run/run.py`
- `src/hscaffold/module/qa/replay/run/factory/__init__.py`
- `src/hscaffold/module/qa/replay/run/factory/factory.py`

**Done when:** `uv run pytest tests/e2e/qa/replay/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/run` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Write QaReplayRun, the AsyncRunnable that replays one finding, and its factory. The run follows UC-F8-06 main flow steps 2 to 7, alternative flows 2 and 4 and error flows 1 to 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md):
- read the finding and check its script and scenario;
- restore the environment when a contract is given, and stop with aborted-env otherwise, leaving the ledger unchanged;
- play the stored script once;
- build the dated BugReplay;
- render the lines;
- record the replay on the finding in the ledger, but not for a quarantined script.

BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md: same fixtures and clock, no agent), BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) apply.

- run/run.py: QaReplayRun, written like hscaffold/module/qa/report/run/run.py. Record the replay with BugLedger.write on a report validated again with its replays extended, for example BugReport.model_validate({**report.model_dump(by_alias=True), "replays": [...]}), so the ledger stays the one stable dump.
- run/factory/factory.py: QaReplayRunFactory on RunnableFactory[QaReplayRun], which is the only place that calls QaReplayRun().
- The __init__.py files are empty.

Logging: INFO for the outcome and whether it was recorded, WARNING for the degraded and quarantined cases, ERROR before each raise. Log the fingerprint and counts, never the finding's text.

Rules: AGENT.md and its Harness-Scaffold section (lifecycle, factories, layers: no import of hscaffold.extension.adapter.ai). One class per file, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.run.run:
- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)
  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None
  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.
  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f"replay-{fingerprint}-{len(report.replays) + 1}". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.
  - async run(self) -> None:
    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, "aborted-env" named) and nothing is written. Otherwise there is no restore and the replay is degraded.
    - attempt = await runner.play(scenario.id), exactly once.
    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with "/", or p as given when folder is not below project.
    - lines = ReplayText().lines(report, scenario, replay, quarantined).
    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.
  - async close(self) -> None: safe after a failed or partial initialize.
  - It imports no AI coding tool adapter and starts no agent.

Module hscaffold.module.qa.replay.run.factory.factory:
- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.

Used interfaces:
- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.
- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = "Degraded: no test-environment contract, the script ran against a fresh data set.", QUARANTINED = "Quarantined: the script of {scenario} is quarantined, no verdict is recorded.", REPRODUCED = "Reproduced {fingerprint} on build {build}.", NOT_REPRODUCED = "Not reproduced on this build: {build}.", FAILED_THEN = "Failed: {line}", EVIDENCE = "Evidence: {path}".
- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.
- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.
- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].
- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).

### <a id="k15"></a>K15: QaReplay, the module entry of the replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K14](#k14) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/replay/replay.py`

**Done when:** `uv run pytest tests/e2e/qa/replay -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay` and `uv run mypy src/hscaffold/module/qa/replay` print no error.

**Brief:**

Write QaReplay, the module the command calls, in the way QaDoctor of hscaffold/module/qa/runner/doctor/doctor.py is written. It covers UC-F8-06 trigger, main flow and alternative flow 1 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-05 (read only through the project-management adapter, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) and I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md: stdout and exit code are the interface). It does the following:
- checks the argument;
- resolves an item to its fingerprint through ReplayItem;
- reads the credential variables of the runner settings;
- builds the run through QaReplayRunFactory and executes it;
- prints its lines through TerminalConsole.text;
- returns the exit code.

The folders are the ClassVars of the interface, below the project. They stand for the Proposed qa.ledger-dir, qa.scenarios-dir and qa.runs-dir, as PersonaFlow's qa/personas does. Say so under Notes.

Logging: INFO for the replay done (fingerprint, outcome), DEBUG for the item resolution, ERROR before raising SEReplayArgumentInvalid.

Rules: AGENT.md and its Harness-Scaffold section (module layer: it may import extension and core, never command). Nothing in src/ uses print. One class, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument, never passed when creating a class.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.replay.replay:
- class QaReplay
  - LEDGER_FOLDER: ClassVar[str] = "qa/ledger". SCENARIOS_FOLDER: ClassVar[str] = "qa/scenarios". RUNS_FOLDER: ClassVar[str] = "qa/runs". CONFIG_FILE: ClassVar[str] = "harness.yaml". BUILD: ClassVar[str] = "unknown"
  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None
  - async replay(self) -> ExitCode:
    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.
    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.
    - hidden = RunnerSettingsSection().read().credential_variables.
    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().
    - It prints each of run.lines with console.text(line).
    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.
    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.
Used interfaces:
- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.
- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-&lt;fp> or the first word of the title.
- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).
- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): "Reproduced {fingerprint} on build {build}.", "Failed: {line}", "Specification ({refs}): \"{quote}\"", "Evidence: {path}", "Not reproduced on this build: {build}." and "Degraded: no test-environment contract, the script ran against a fresh data set.".
- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).
- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = "hscaffold qa replay {fingerprint}". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds "## Replay" and the report's replay command.

### <a id="k16"></a>K16: The hscaffold qa replay command class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/qa/replay.py`
- `src/hscaffold/command/qa/qa.py`

**Done when:** `uv run pytest tests/command/qa -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command/qa` and `uv run mypy src/hscaffold/command/qa` print no error. `uv run hscaffold qa replay --help` lists --item, --target and --build.

**Brief:**

Write the command class of `hscaffold qa replay <fingerprint>` and `--item <reference>` (UC-F8-06 trigger, docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), and register it in the qa group. It is a command class that holds no logic and calls the module QaReplay (docs/technical/architecture.md#the-six-layers, docs/technical/layout.md, I-T01-01 docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

- src/hscaffold/command/qa/replay.py: QaReplayCommand, written exactly like QaDoctorCommand of src/hscaffold/command/qa/doctor.py. Its usage and exit codes go under the Notes of the replay docstring.
- src/hscaffold/command/qa/qa.py: register QaReplayCommand beside the personas and doctor commands, and add its usage to the class Notes.

Rules: the Harness-Scaffold section of AGENT.md. Typer only in command/. No argparse and no sys.argv. A command class holds no branch, loop, try, with or comprehension (the command-logic rule). Google docstrings, typing from typing, no `|` unions, the logger as the last argument.

Interface (the tests and the code meet on it): Module hscaffold.command.qa.replay:
- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)
  - NAME: ClassVar[str] = "replay". HELP: ClassVar[str] = "Replay a reported bug from its fingerprint or its filed item.". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: returns self.replay
  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option("--item", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option("--target", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option("--build", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.
- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.
- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).
Used: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: "Reproduced {fingerprint} on build {build}.", "Failed: {line}", "Specification ({refs}): \"{quote}\"", "Evidence: {path}", "Not reproduced on this build: {build}." and "Degraded: no test-environment contract, the script ran against a fresh data set.". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.

### <a id="k17"></a>K17: READMEs of the qa module, the qa models, the qa command group and the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K09](#k09), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/model/module/qa/README.md`
- `src/hscaffold/command/qa/README.md`
- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.

**Brief:**

Update the READMEs of the folders whose code T8.07 changes, in the shape the readme skill gives (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works and a Mermaid diagram (TKT-29). Draw no graphify graph and touch no .graphify/ folder.

- src/hscaffold/module/qa/README.md: add the replay. Cover these points:
  - What `hscaffold qa replay <fingerprint>` and `--item <ref>` do, as UC-F8-06 says (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).
  - Its parts: ReplayFinding, ReplayItem (read only through the project-management adapter, BR-F8-05, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), ProcessScriptRunner with ScriptPlayRun, QaReplayRun, ReplayText and QaReplay.
  - The script protocol: HSCAFFOLD_QA_* variables, and a JSON ScriptAttempt as the last stdout line.
  - The degraded and quarantined cases, aborted-env, and the exit codes.
  - The folders qa/ledger, qa/scenarios and qa/runs/replay-&lt;fingerprint>-&lt;n>/.
  - A Mermaid flowchart of the replay, from UC-F8-06's flowchart.
  - In the contracts table, that bug-report now carries optional replays (E-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).
- src/hscaffold/model/module/qa/README.md: add BugReplay and ReplayOutcome under the bug models, and BugReport.replays.
- src/hscaffold/command/qa/README.md (new): the qa command group, with personas, doctor and replay, their usage and exit codes, how each class calls its module (docs/technical/architecture.md#the-six-layers, I-T01-01 docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), and a Mermaid diagram. Write it in the shape of the other command READMEs.
- src/hscaffold/command/README.md, the README of the folder above command/qa/: change only the lines about the qa group. Add `hscaffold qa replay` to the qa commands it lists and link the new command/qa/README.md where it lists the groups' READMEs. Keep every other line as it is: T3.12 and T6.04 also change this file, so the ticket starts only once they are done (TKT-16).

Write in British English with no em dash, and state only what the code and the specifications state.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the BugReplay model, its enum and BugReport.replays",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/bug/replay/test_replay.py",
      "tests/model/module/qa/bug/replay/test_enums.py",
      "tests/model/module/qa/bug/test_replays.py",
      "tests/model/module/qa/bug/test_bug.py",
      "tests/module/qa/bug/ledger/test_ledger.py"
    ],
    "brief": "Write the tests of the dated replay entry that UC-F8-06 adds to a finding (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md, step 7 and alternative flow 2), as an addition to the ledger record of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) that changes no existing field. BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md) applies: the script decides the outcome.\n\n- tests/model/module/qa/bug/replay/test_replay.py: one TestBugReplay class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Add the cases of check_failed_then: reproduced without failed-then, and not-reproduced with it, raise SEBugReplayFailedThenMismatch. Also check that a datetime is refused for date and a bool for failed-then. Use the kebab-case JSON keys (failed-then) in the round trip.\n- tests/model/module/qa/bug/replay/test_enums.py: one TestEnums class for ReplayOutcome (values kebab-case, unique, members).\n- tests/model/module/qa/bug/test_replays.py: one TestBugReportReplays class. Build a BugReport from FleetContract(ContractName.BUG_REPORT).example() (hscaffold.module.qa.contract.contract, hscaffold.model.module.qa.enums) and check the following. A report without replays gets an empty list. Replays given as mappings come back as BugReplay. None becomes []. A non-list, or one invalid item, raises SEBugReportInvalidReplays. A report with replays round-trips through model_dump(mode=\"json\", by_alias=True). Every other field stays the same.\n- tests/model/module/qa/bug/test_bug.py and tests/module/qa/bug/ledger/test_ledger.py: change them only if they assert the exact set of keys or the exact bytes of a dumped report, so they accept the new replays key. Otherwise leave them as they are.\n\nRules: AGENT.md \"Tests\" (no __init__.py, one Test<Subject> class per file, sentence names, pytest.raises on the specific exception, parametrize). Import the exceptions from their package. Write against the interface below only: the code does not exist yet.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):\n- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = \"not-reproduced\" (the script passed on the build), REPRODUCED = \"reproduced\" (the script failed again).\n\nModule hscaffold.model.module.qa.bug.replay.replay:\n- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)\n  - date: datetime.date: the day of the replay. validate_date(mode=\"before\") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate\n  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild\n  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome\n  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded\n  - failed_then: Optional[int] = None (JSON key \"failed-then\"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen\n  - evidence: List[str] = []: relative paths with \"/\". None becomes [] -> SEBugReplayInvalidEvidence\n  - @model_validator(mode=\"after\") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch\n  - extra=\"forbid\": an unknown key is refused as in the other qa models.\n\nPackage hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.\n\nChanged: hscaffold.model.module.qa.bug.bug.BugReport gains\n- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key \"replays\". validate_replays(mode=\"before\") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).\n- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.\n- Every existing field, validator and rule is unchanged, and a ledger file without \"replays\" still loads.",
    "done_when": "`uv run pytest tests/model/module/qa/bug/replay tests/model/module/qa/bug/test_replays.py -n 2` collects every test, and they fail only because hscaffold.model.module.qa.bug.replay is missing. `uv run pytest tests/model/module/qa/bug/test_bug.py tests/module/qa/bug/ledger/test_ledger.py -n 2` passes on the current code. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):\n- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = \"not-reproduced\" (the script passed on the build), REPRODUCED = \"reproduced\" (the script failed again).\n\nModule hscaffold.model.module.qa.bug.replay.replay:\n- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)\n  - date: datetime.date: the day of the replay. validate_date(mode=\"before\") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate\n  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild\n  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome\n  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded\n  - failed_then: Optional[int] = None (JSON key \"failed-then\"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen\n  - evidence: List[str] = []: relative paths with \"/\". None becomes [] -> SEBugReplayInvalidEvidence\n  - @model_validator(mode=\"after\") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch\n  - extra=\"forbid\": an unknown key is refused as in the other qa models.\n\nPackage hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.\n\nChanged: hscaffold.model.module.qa.bug.bug.BugReport gains\n- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key \"replays\". validate_replays(mode=\"before\") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).\n- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.\n- Every existing field, validator and rule is unchanged, and a ledger file without \"replays\" still loads.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the replay errors and of ReplayFinding",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/exception/test_replay_errors.py",
      "tests/e2e/qa/replay/finding/test_finding.py"
    ],
    "brief": "Write the tests of the replay's errors and of ReplayFinding. ReplayFinding reads the finding from the ledger and checks that its script and its scenario still exist: UC-F8-06 step 2 and its error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), the ledger of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) and the scenario files of E-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md). The acceptance criteria are 4 (unknown fingerprint, nothing written) and 5 (missing script, path named), under BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\n- test_replay_errors.py: one TestReplayErrors class. Every error is an SEReplayError and an SEQaError, keeps its cause and its action, and has the EXIT_CODE of the interface (USAGE for SEReplayArgumentInvalid, FAILURE for the others). Follow tests/module/qa/report/exception/test_report_errors.py.\n- test_finding.py: one TestReplayFinding class, on a tmp project. Write a ledger file with BugLedger(folder).write(BugReport built from FleetContract(ContractName.BUG_REPORT).example()). Write a scenario file <scenarios>/<release>/<scenario>.yaml whose id is the report's scenario, from FleetContract(ContractName.SCENARIO).example(), dumped with ScenarioStore(root).write. Then cover these cases:\n  - report() gives the report.\n  - An unknown fingerprint raises SEReplayFingerprintUnknown, and the ledger folder is left unchanged.\n  - script() gives project / report.script when the file exists. A missing file raises SEReplayScriptMissing whose cause names the relative path with \"/\".\n  - scenario() gives the QaScenario. A missing or unreadable scenario file raises SEReplayScenarioMissing.\n\nRules: AGENT.md \"Tests\", real files in tmp_path, no unittest.mock. A coroutine runs through asyncio.run (the async-test rule). Write against the interface below only.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:\n- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)\n- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given\n- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names \"aborted-env\"\n- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint\n- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint\n- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project\n- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with \"/\"\n- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout\nEach is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.\n\nModule hscaffold.module.qa.replay.finding.finding:\n- class ReplayFinding\n  - SCENARIO_SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)\n  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.\n  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).\n  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob(\"*/\" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.\n  - It logs at ERROR before each raise and never logs a value of the finding.\nPrerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.",
    "done_when": "`uv run pytest tests/e2e/qa/replay/exception tests/e2e/qa/replay/finding -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:\n- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)\n- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given\n- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names \"aborted-env\"\n- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint\n- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint\n- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project\n- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with \"/\"\n- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout\nEach is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.\n\nModule hscaffold.module.qa.replay.finding.finding:\n- class ReplayFinding\n  - SCENARIO_SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)\n  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.\n  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).\n  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob(\"*/\" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.\n  - It logs at ERROR before each raise and never logs a value of the finding.\nPrerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of ReplayItem, the fingerprint read from a filed item",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/item/test_item.py",
      "tests/e2e/qa/replay/item/stand_in_tool.py"
    ],
    "brief": "Write the tests of ReplayItem, which reads the fingerprint of a filed item through the project-management adapter, read only. This covers UC-F8-06 alternative flow 1 and acceptance criterion 3 of TICKET.md: the fingerprint is read from the item and nothing is written to the tool (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It also covers BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) and the read_item operation of docs/technical/interfaces/pm-tool.md.\n\n- stand_in_tool.py: one class StandInTool, a subclass of NoToolAdapter (hscaffold.extension.adapter.pm.none.none). It returns a BoardItem it is given (or a Degradation, or raises SEProjectToolRefusedError) from read_item, and records the name of every other method called, so a test can assert that no write method ran.\n- test_item.py: one TestReplayItem class. Cover these cases:\n  - The label qa-fp-<fingerprint> gives the fingerprint (the shape BugBody.labels files).\n  - With no such label, the first word of the title gives it (the shape BugBody.title files).\n  - A custom label_prefix is used.\n  - A Degradation, a refused read, or an item with no fingerprint raises SEReplayItemUnreadable.\n  - Only read_item is called.\n\nBuild BoardItem with its required fields (roadmap_id, kind, title...) as the pm adapter tests do. Rules: AGENT.md \"Tests\", no unittest.mock. Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.item.item:\n- class ReplayItem\n  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX (\"qa-fp-\", hscaffold.module.qa.bug.body.body.BugBody).\n  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.\n  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.\nErrors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).\nPrerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\" (hscaffold.model.module.qa.bug.bug).",
    "done_when": "`uv run pytest tests/e2e/qa/replay/item -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.qa.replay.item.item:\n- class ReplayItem\n  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX (\"qa-fp-\", hscaffold.module.qa.bug.body.body.BugBody).\n  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.\n  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.\nErrors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).\nPrerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\" (hscaffold.model.module.qa.bug.bug).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of ReplayText, the result lines",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/text/test_text.py"
    ],
    "brief": "Write the tests of ReplayText, which gives the lines a replay prints: UC-F8-06 step 6 and alternative flow 2, error flow 4 (quarantine) and alternative flow 4 (degraded) (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). The acceptance criteria of TICKET.md are 1 (the failed then line, its specification quotation, the evidence paths and the build), 2 (\"not reproduced on this build\"), 7 (quarantined), 9 (degraded) and 11 (the same lines on the three systems apart from paths, NFR-PLAT-01 of docs/specs/05-non-functional/platforms.md). BR-F8-02 applies (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\nOne TestReplayText class. Build the BugReport from FleetContract(ContractName.BUG_REPORT).example() and the QaScenario from FleetContract(ContractName.SCENARIO).example() (hscaffold.module.qa.contract.contract). Build the BugReplay directly. Cover these cases:\n- A reproduced replay prints REPRODUCED, then the then line at failed_then, then the quote with the spec refs, then one Evidence line per sorted path.\n- Not reproduced prints NOT_REPRODUCED and no Failed line.\n- The DEGRADED and QUARANTINED lines come first when they apply.\n- A failed_then out of range prints FAILED_INDEX.\n- The same input gives the same lines twice.\n- No line holds a backslash, a date or an ANSI escape.\n\nRules: AGENT.md \"Tests\". Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.text.text:\n- class ReplayText\n  - DEGRADED: ClassVar[str] = \"Degraded: no test-environment contract, the script ran against a fresh data set.\"\n  - QUARANTINED: ClassVar[str] = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\"\n  - REPRODUCED: ClassVar[str] = \"Reproduced {fingerprint} on build {build}.\"\n  - NOT_REPRODUCED: ClassVar[str] = \"Not reproduced on this build: {build}.\"\n  - FAILED_THEN: ClassVar[str] = \"Failed: {line}\"\n  - FAILED_INDEX: ClassVar[str] = \"Failed: then line {index}.\"\n  - QUOTE: ClassVar[str] = \"Specification ({refs}): \\\"{quote}\\\"\"\n  - EVIDENCE: ClassVar[str] = \"Evidence: {path}\"\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:\n    - DEGRADED when replay.degraded.\n    - QUARANTINED.format(scenario=scenario.id) when quarantined.\n    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=\", \".join(report.spec_refs), quote=report.quote) when report.quote is set.\n    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).\n    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with \"/\" separators.\n    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.\nPrerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = \"not-reproduced\" and REPRODUCED = \"reproduced\". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].",
    "done_when": "`uv run pytest tests/e2e/qa/replay/text -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.qa.replay.text.text:\n- class ReplayText\n  - DEGRADED: ClassVar[str] = \"Degraded: no test-environment contract, the script ran against a fresh data set.\"\n  - QUARANTINED: ClassVar[str] = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\"\n  - REPRODUCED: ClassVar[str] = \"Reproduced {fingerprint} on build {build}.\"\n  - NOT_REPRODUCED: ClassVar[str] = \"Not reproduced on this build: {build}.\"\n  - FAILED_THEN: ClassVar[str] = \"Failed: {line}\"\n  - FAILED_INDEX: ClassVar[str] = \"Failed: then line {index}.\"\n  - QUOTE: ClassVar[str] = \"Specification ({refs}): \\\"{quote}\\\"\"\n  - EVIDENCE: ClassVar[str] = \"Evidence: {path}\"\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:\n    - DEGRADED when replay.degraded.\n    - QUARANTINED.format(scenario=scenario.id) when quarantined.\n    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=\", \".join(report.spec_refs), quote=report.quote) when report.quote is set.\n    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).\n    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with \"/\" separators.\n    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.\nPrerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = \"not-reproduced\" and REPRODUCED = \"reproduced\". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the script player: ScriptPlayRun, its factory and ProcessScriptRunner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/script/run/test_run.py",
      "tests/e2e/qa/replay/script/run/helpers.py",
      "tests/e2e/qa/replay/script/run/factory/test_factory.py",
      "tests/e2e/qa/replay/script/runner/test_runner.py"
    ],
    "brief": "Write the tests of the concrete ScriptRunner the replay uses to play a stored script once: UC-F8-06 step 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It does this with the same fixtures and clock as the scenario and starts no agent (BR-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md, acceptance criterion 8). It holds no credential (NFR-SEC-07 of docs/specs/05-non-functional/security.md). BR-F8-02 applies (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md). The script is a Python file (E-F8-02 example qa/scripts/1.4/test_sc_0042.py, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).\n\n- helpers.py: writes a sample script into tmp_path as text, never as a module of tests/. The script reads the HSCAFFOLD_QA_* variables, writes one evidence file in HSCAFFOLD_QA_EVIDENCE, and prints, as its last stdout line, a JSON ScriptAttempt (scenario, passed, failed-then, outcome, evidence). A flag file in its folder sets whether it passes (the bug fixed) or fails at then line 0. It also writes variants that print nothing, print no JSON, or sleep past a short timeout, and a sample QaScenario with fixtures and a clock (FleetContract(ContractName.SCENARIO).example()).\n- script/run/test_run.py: one TestScriptPlayRun class, through execute(). Cover these cases:\n  - The attempt is read from the last line, and a failed then gives passed False and failed_then 0.\n  - The child sees the target, the clock (ISO 8601), the fixtures joined by \",\" and the evidence folder.\n  - A variable named in hidden (for example a token variable set with monkeypatch) is absent from the child.\n  - No output, invalid JSON, a scenario mismatch or a timeout raises SEReplayScriptUnreadable, and close() leaves no process running.\n- script/run/factory/test_factory.py: one TestScriptPlayRunFactory class. create() gives a new, uninitialised ScriptPlayRun with the same arguments each time.\n- script/runner/test_runner.py: one TestProcessScriptRunner class. Cover these cases:\n  - restore() does nothing and raises nothing.\n  - play(scenario.id) gives the ScriptAttempt of the sample script, the same on two plays of the same build.\n  - It is a ScriptRunner.\n\nUse sys.executable for the interpreter. A coroutine runs through asyncio.run. Rules: AGENT.md \"Tests\", no unittest.mock. Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.script.run.run:\n- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)\n  - TIMEOUT_S: ClassVar[float] = 600.0\n  - TARGET_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_TARGET\". CLOCK_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_CLOCK\". FIXTURES_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_FIXTURES\". EVIDENCE_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_EVIDENCE\"\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)\n  - async initialize(self) -> None: creates folder (parents included).\n  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (\",\".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with \"/\". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.\n  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.\n  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.\n\nModule hscaffold.module.qa.replay.script.run.factory.factory:\n- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.\n\nModule hscaffold.module.qa.replay.script.runner.runner:\n- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - plays: int, the plays so far, 0 at first\n  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.\n  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.\nErrors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.\nPrerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key \"failed-then\", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].",
    "done_when": "`uv run pytest tests/e2e/qa/replay/script -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.qa.replay.script.run.run:\n- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)\n  - TIMEOUT_S: ClassVar[float] = 600.0\n  - TARGET_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_TARGET\". CLOCK_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_CLOCK\". FIXTURES_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_FIXTURES\". EVIDENCE_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_EVIDENCE\"\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)\n  - async initialize(self) -> None: creates folder (parents included).\n  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (\",\".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with \"/\". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.\n  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.\n  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.\n\nModule hscaffold.module.qa.replay.script.run.factory.factory:\n- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.\n\nModule hscaffold.module.qa.replay.script.runner.runner:\n- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - plays: int, the plays so far, 0 at first\n  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.\n  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.\nErrors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.\nPrerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key \"failed-then\", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of QaReplayRun and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/run/run/conftest.py",
      "tests/e2e/qa/replay/run/run/helpers.py",
      "tests/e2e/qa/replay/run/run/stand_in_runner.py",
      "tests/e2e/qa/replay/run/run/test_outcome.py",
      "tests/e2e/qa/replay/run/run/test_refusal.py",
      "tests/e2e/qa/replay/run/run/test_label.py",
      "tests/e2e/qa/replay/run/factory/test_factory.py"
    ],
    "brief": "Write the tests of QaReplayRun, the runnable that replays one finding. It reads the finding, restores the environment when a contract is given, plays the script once, prints the result and records a dated replay. This covers UC-F8-06 main, alternative and error flows (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) and E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md). The acceptance criteria of TICKET.md are 1, 2, 4, 5, 6, 7, 8 and 9.\n\n- stand_in_runner.py: StandInRunner(ScriptRunner) plays a scripted list of ScriptAttempt, counts restore and play calls, and raises SEVerdictRestoreFailed from restore when told to.\n- helpers.py and conftest.py: a tmp project with qa/ledger (a BugReport from FleetContract(ContractName.BUG_REPORT).example() written by BugLedger), qa/scenarios/<release>/<scenario>.yaml and the report's script file, plus a fixed today.\n- test_outcome.py, TestOutcome:\n  - A failing attempt gives REPRODUCED with failed_then, and lines with the failed then line, the quote and the evidence relative to the project.\n  - Two runs on the same build give the same lines and two entries in report.replays (AC 1).\n  - A passing attempt gives NOT_REPRODUCED, a \"Not reproduced on this build\" line and a recorded entry (AC 2).\n  - restore is called once and play once when environment is True.\n- test_refusal.py, TestRefusal:\n  - An unknown fingerprint raises SEReplayFingerprintUnknown and writes nothing (AC 4).\n  - A missing script raises SEReplayScriptMissing naming the path (AC 5).\n  - A missing scenario raises SEReplayScenarioMissing.\n  - A failed restore raises SEReplayEnvironmentAborted, and the ledger bytes are unchanged (AC 6).\n- test_label.py, TestLabel:\n  - A flaky_history that quarantines (two True of the last five) still plays, prints the Quarantined line and writes no entry (AC 7).\n  - environment False calls no restore and gives a degraded entry with the Degraded line (AC 9).\n  - With runner None, a ProcessScriptRunner plays the scenario's script in runs_folder/replay-<fingerprint>-1 with the scenario's fixtures and clock. Use a sample script that prints a JSON attempt as its last line and checks HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_CLOCK (AC 8).\n  - No module of hscaffold.extension.adapter.ai is imported by hscaffold.module.qa.replay.run.run.\n- run/factory/test_factory.py, TestQaReplayRunFactory: create() gives a new, uninitialised QaReplayRun each call.\n\nRun through asyncio.run(run.execute()). Rules: AGENT.md \"Tests\", at most five Python files a folder (conftest.py excluded), no unittest.mock. Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.run.run:\n- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)\n  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.\n  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f\"replay-{fingerprint}-{len(report.replays) + 1}\". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.\n  - async run(self) -> None:\n    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, \"aborted-env\" named) and nothing is written. Otherwise there is no restore and the replay is degraded.\n    - attempt = await runner.play(scenario.id), exactly once.\n    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with \"/\", or p as given when folder is not below project.\n    - lines = ReplayText().lines(report, scenario, replay, quarantined).\n    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.\n  - async close(self) -> None: safe after a failed or partial initialize.\n  - It imports no AI coding tool adapter and starts no agent.\n\nModule hscaffold.module.qa.replay.run.factory.factory:\n- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.\n\nUsed interfaces:\n- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.\n- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = \"Degraded: no test-environment contract, the script ran against a fresh data set.\", QUARANTINED = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\", REPRODUCED = \"Reproduced {fingerprint} on build {build}.\", NOT_REPRODUCED = \"Not reproduced on this build: {build}.\", FAILED_THEN = \"Failed: {line}\", EVIDENCE = \"Evidence: {path}\".\n- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.\n- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).",
    "done_when": "`uv run pytest tests/e2e/qa/replay/run -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.qa.replay.run.run:\n- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)\n  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.\n  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f\"replay-{fingerprint}-{len(report.replays) + 1}\". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.\n  - async run(self) -> None:\n    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, \"aborted-env\" named) and nothing is written. Otherwise there is no restore and the replay is degraded.\n    - attempt = await runner.play(scenario.id), exactly once.\n    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with \"/\", or p as given when folder is not below project.\n    - lines = ReplayText().lines(report, scenario, replay, quarantined).\n    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.\n  - async close(self) -> None: safe after a failed or partial initialize.\n  - It imports no AI coding tool adapter and starts no agent.\n\nModule hscaffold.module.qa.replay.run.factory.factory:\n- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.\n\nUsed interfaces:\n- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.\n- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = \"Degraded: no test-environment contract, the script ran against a fresh data set.\", QUARANTINED = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\", REPRODUCED = \"Reproduced {fingerprint} on build {build}.\", NOT_REPRODUCED = \"Not reproduced on this build: {build}.\", FAILED_THEN = \"Failed: {line}\", EVIDENCE = \"Evidence: {path}\".\n- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.\n- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of QaReplay, the module entry, and of the replay command named in a report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/replay/replay/helpers.py",
      "tests/e2e/qa/replay/replay/stand_in_tool.py",
      "tests/e2e/qa/replay/replay/test_fingerprint.py",
      "tests/e2e/qa/replay/replay/test_item.py",
      "tests/e2e/qa/replay/replay/test_usage.py",
      "tests/e2e/qa/replay/report/test_report.py"
    ],
    "brief": "Write the end-to-end tests of QaReplay on a sample bug: UC-F8-06 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md: stdout and exit code are the interface) and NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).\n\n- helpers.py: a tmp project with qa/ledger/<fingerprint>.json (a BugReport from FleetContract(ContractName.BUG_REPORT).example(), with its script field set to a sample script path), qa/scenarios/<release>/<scenario>.yaml and the sample script as text. The script prints a JSON ScriptAttempt as its last stdout line. A flag file makes it pass (a fixed build) or fail at then line 0. Also a TerminalConsole the test reads back: follow tests/e2e/qa/runner/doctor/test_doctor.py for how its output is captured.\n- stand_in_tool.py: StandInTool, a subclass of NoToolAdapter (hscaffold.extension.adapter.pm.none.none). It returns a BoardItem labelled qa-fp-<fingerprint> from read_item and records any other method called.\n- test_fingerprint.py, TestFingerprint:\n  - Two replays on the same build print the same lines (the failed then line, the quotation, the evidence paths and the build) and return ExitCode.FAILURE (AC 1).\n  - With the flag set, it prints \"Not reproduced on this build\", returns ExitCode.SUCCESS and a passing replay is recorded (AC 2).\n  - The lines hold no backslash and differ between two projects only in paths (AC 11).\n  - The replay is degraded with the default runner (AC 9).\n- test_item.py, TestItem: QaReplay(project, item=\"42\", adapter=StandInTool(...)) replays the same script, and only read_item was called (AC 3).\n- test_usage.py, TestUsage:\n  - Neither or both of fingerprint and item raises SEReplayArgumentInvalid (EXIT_CODE USAGE).\n  - An unknown fingerprint raises SEReplayFingerprintUnknown and leaves qa/ledger unchanged (AC 4).\n  - A missing script raises SEReplayScriptMissing naming the path (AC 5).\n  - A stand-in ScriptRunner whose restore raises SEVerdictRestoreFailed, with environment=True, raises SEReplayEnvironmentAborted and leaves the ledger bytes unchanged (AC 6).\n- report/test_report.py, TestReport (AC 10, existing code): BugFingerprint().replay(fp) == f\"hscaffold qa replay {fp}\", and BugBody().body(report) holds a Replay section with that command.\n\nRun coroutines through asyncio.run. Rules: AGENT.md \"Tests\", at most five Python files a folder, no unittest.mock. Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.replay:\n- class QaReplay\n  - LEDGER_FOLDER: ClassVar[str] = \"qa/ledger\". SCENARIOS_FOLDER: ClassVar[str] = \"qa/scenarios\". RUNS_FOLDER: ClassVar[str] = \"qa/runs\". CONFIG_FILE: ClassVar[str] = \"harness.yaml\". BUILD: ClassVar[str] = \"unknown\"\n  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - async replay(self) -> ExitCode:\n    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.\n    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.\n    - hidden = RunnerSettingsSection().read().credential_variables.\n    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().\n    - It prints each of run.lines with console.text(line).\n    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.\n    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.\nUsed interfaces:\n- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.\n- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-<fp> or the first word of the title.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).\n- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\".\n- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).\n- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = \"hscaffold qa replay {fingerprint}\". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds \"## Replay\" and the report's replay command.",
    "done_when": "`uv run pytest tests/e2e/qa/replay/replay -n 2` collects every test, and they fail only because hscaffold.module.qa.replay is missing. `uv run pytest tests/e2e/qa/replay/report -n 2` passes on the current code. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.qa.replay.replay:\n- class QaReplay\n  - LEDGER_FOLDER: ClassVar[str] = \"qa/ledger\". SCENARIOS_FOLDER: ClassVar[str] = \"qa/scenarios\". RUNS_FOLDER: ClassVar[str] = \"qa/runs\". CONFIG_FILE: ClassVar[str] = \"harness.yaml\". BUILD: ClassVar[str] = \"unknown\"\n  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - async replay(self) -> ExitCode:\n    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.\n    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.\n    - hidden = RunnerSettingsSection().read().credential_variables.\n    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().\n    - It prints each of run.lines with console.text(line).\n    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.\n    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.\nUsed interfaces:\n- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.\n- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-<fp> or the first word of the title.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).\n- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\".\n- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).\n- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = \"hscaffold qa replay {fingerprint}\". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds \"## Replay\" and the report's replay command.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the hscaffold qa replay command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/qa/test_replay.py",
      "tests/command/qa/test_qa.py"
    ],
    "brief": "Write the tests of the command class of `hscaffold qa replay <fingerprint>` and `hscaffold qa replay --item <reference>`. It is a command class that holds no logic and calls the module QaReplay: UC-F8-06 trigger (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) and docs/technical/architecture.md#the-six-layers. The acceptance criteria are 1, 2, 4 and 11 of TICKET.md, through the command line, with the exit codes of the interface.\n\n- tests/command/qa/test_replay.py: one TestQaReplayCommand class, following tests/command/qa/test_doctor.py for how the Typer app is invoked and the project root set. On a tmp project, build a sample bug: a ledger file qa/ledger/<fingerprint>.json from FleetContract(ContractName.BUG_REPORT).example() with its script set, the scenario file in qa/scenarios/<release>/ and a sample script written as text that prints a JSON ScriptAttempt as its last stdout line. Cover these cases:\n  - `qa replay <fingerprint>` exits 1 and prints the failed then line, the quotation, the evidence and the build.\n  - Two invocations print the same output.\n  - The script passing (a flag file) exits 0 and prints \"Not reproduced on this build\".\n  - An unknown fingerprint exits non-zero and writes no ledger change.\n  - No argument at all exits 2.\n  - `--help` lists --item, --target and --build.\n- tests/command/qa/test_qa.py: update it only if it lists the commands of the qa group, so it expects replay beside personas and doctor.\n\nRules: AGENT.md \"Tests\", no unittest.mock. Write against the interface below only.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.qa.replay:\n- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)\n  - NAME: ClassVar[str] = \"replay\". HELP: ClassVar[str] = \"Replay a reported bug from its fingerprint or its filed item.\". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: returns self.replay\n  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option(\"--item\", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option(\"--target\", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option(\"--build\", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.\n- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.\n- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).\nUsed: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.",
    "done_when": "`uv run pytest tests/command/qa/test_replay.py -n 2` collects every test, and they fail only because hscaffold.command.qa.replay is missing. `uv run pytest tests/command/qa/test_qa.py -n 2` fails only on the missing replay command, if it lists the commands. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.command.qa.replay:\n- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)\n  - NAME: ClassVar[str] = \"replay\". HELP: ClassVar[str] = \"Replay a reported bug from its fingerprint or its filed item.\". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: returns self.replay\n  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option(\"--item\", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option(\"--target\", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option(\"--build\", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.\n- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.\n- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).\nUsed: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "BugReplay model, ReplayOutcome enum and BugReport.replays",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/qa/bug/replay/__init__.py",
      "src/hscaffold/model/module/qa/bug/replay/enums.py",
      "src/hscaffold/model/module/qa/bug/replay/replay.py",
      "src/hscaffold/model/module/qa/bug/replay/exception/__init__.py",
      "src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py",
      "src/hscaffold/model/module/qa/bug/bug.py",
      "src/hscaffold/model/module/qa/bug/exception/__init__.py",
      "src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py",
      "src/hscaffold/module/qa/contract/schema/bug-report.json"
    ],
    "brief": "Add the dated replay entry of a finding, which UC-F8-06 step 7 and alternative flow 2 record (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It is an addition to the ledger record of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) that changes no existing field. BR-F8-02 applies: the script decides the outcome (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\n- Create the model package hscaffold.model.module.qa.bug.replay: ReplayOutcome in enums.py, BugReplay in replay.py (on QaModel, written like BugOccurrence of hscaffold/model/module/qa/bug/occurrence/occurrence.py) and its exceptions in exception/bug_replay_exceptions.py, re-exported by exception/__init__.py in a sorted __all__.\n- Add BugReport.replays with its validator and SEBugReportInvalidReplays (in bug_report_exceptions.py, sorted after the base, and re-exported by exception/__init__.py). Change nothing else in BugReport.\n- In src/hscaffold/module/qa/contract/schema/bug-report.json, add the optional \"replays\" property: an array of objects with date (YYYY-MM-DD), build, outcome (enum not-reproduced or reproduced), degraded (boolean), failed-then (integer >= 0 or null) and evidence (array of strings), with additionalProperties false. Do not add it to \"required\".\n\nRules: AGENT.md and the Harness-Scaffold section. Models are Pydantic, import only hscaffold.model and hscaffold.core.exception, and never log. They have no @classmethod. Every field has Field(description=...) and a validate_<field> with mode=\"before\". extra=\"forbid\". Kebab-case enum values. Google docstrings with Attributes, and British English. Exceptions start with SE and the base comes first.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):\n- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = \"not-reproduced\" (the script passed on the build), REPRODUCED = \"reproduced\" (the script failed again).\n\nModule hscaffold.model.module.qa.bug.replay.replay:\n- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)\n  - date: datetime.date: the day of the replay. validate_date(mode=\"before\") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate\n  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild\n  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome\n  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded\n  - failed_then: Optional[int] = None (JSON key \"failed-then\"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen\n  - evidence: List[str] = []: relative paths with \"/\". None becomes [] -> SEBugReplayInvalidEvidence\n  - @model_validator(mode=\"after\") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch\n  - extra=\"forbid\": an unknown key is refused as in the other qa models.\n\nPackage hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.\n\nChanged: hscaffold.model.module.qa.bug.bug.BugReport gains\n- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key \"replays\". validate_replays(mode=\"before\") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).\n- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.\n- Every existing field, validator and rule is unchanged, and a ledger file without \"replays\" still loads.",
    "done_when": "`uv run pytest tests/model/module/qa/bug tests/module/qa/bug tests/module/qa/contract -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/qa/bug` and `uv run mypy src/hscaffold/model/module/qa/bug` print no error.",
    "interface": "Module hscaffold.model.module.qa.bug.replay.enums (src/hscaffold/model/module/qa/bug/replay/enums.py):\n- @unique class ReplayOutcome(StrEnum): NOT_REPRODUCED = \"not-reproduced\" (the script passed on the build), REPRODUCED = \"reproduced\" (the script failed again).\n\nModule hscaffold.model.module.qa.bug.replay.replay:\n- class BugReplay(QaModel)   (QaModel of hscaffold.model.module.qa.model, kebab-case JSON aliases as BugOccurrence has)\n  - date: datetime.date: the day of the replay. validate_date(mode=\"before\") takes a YYYY-MM-DD string or a date and refuses a datetime -> SEBugReplayInvalidDate\n  - build: str: the build it ran against, a name without white space (QaModel.NAME_PATTERN) -> SEBugReplayInvalidBuild\n  - outcome: ReplayOutcome: a member or its value -> SEBugReplayInvalidOutcome\n  - degraded: bool = False: None becomes False, a non-bool is refused -> SEBugReplayInvalidDegraded\n  - failed_then: Optional[int] = None (JSON key \"failed-then\"): an integer of at least 0, a bool refused -> SEBugReplayInvalidFailedThen\n  - evidence: List[str] = []: relative paths with \"/\". None becomes [] -> SEBugReplayInvalidEvidence\n  - @model_validator(mode=\"after\") check_failed_then(self) -> BugReplay: REPRODUCED needs failed_then and NOT_REPRODUCED refuses it -> SEBugReplayFailedThenMismatch\n  - extra=\"forbid\": an unknown key is refused as in the other qa models.\n\nPackage hscaffold.model.module.qa.bug.replay.exception re-exports, in a sorted __all__, the classes of bug_replay_exceptions.py. SEInvalidBugReplayException(SEInvalidModelException) comes first. Then come SEBugReplayFailedThenMismatch, SEBugReplayInvalidBuild, SEBugReplayInvalidDate, SEBugReplayInvalidDegraded, SEBugReplayInvalidEvidence, SEBugReplayInvalidFailedThen and SEBugReplayInvalidOutcome, each a subclass of SEInvalidBugReplayException, raised with (message, action) as the other qa model exceptions are.\n\nChanged: hscaffold.model.module.qa.bug.bug.BugReport gains\n- replays: List[BugReplay] = Field(default_factory=list): the dated replays of the finding, oldest first, JSON key \"replays\". validate_replays(mode=\"before\") turns None into [] and takes BugReplay instances or mappings validated with BugReplay.model_validate. A non-list, or one invalid item, raises SEBugReportInvalidReplays (cause kept with `from error`).\n- SEBugReportInvalidReplays, a subclass of the base exception that opens hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py, is re-exported by hscaffold.model.module.qa.bug.exception.\n- Every existing field, validator and rule is unchanged, and a ledger file without \"replays\" still loads.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Replay errors and ReplayFinding",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/__init__.py",
      "src/hscaffold/module/qa/replay/exception/__init__.py",
      "src/hscaffold/module/qa/replay/exception/replay_errors.py",
      "src/hscaffold/module/qa/replay/finding/__init__.py",
      "src/hscaffold/module/qa/replay/finding/finding.py"
    ],
    "brief": "Create the package hscaffold.module.qa.replay, with its error family and ReplayFinding. ReplayFinding reads a finding from the ledger and checks that its script and its scenario still exist: UC-F8-06 step 2 and error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), E-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\n- exception/replay_errors.py: the SEReplayError family, written like hscaffold/module/qa/bug/exception/bug_errors.py, each class with its EXIT_CODE ClassVar and docstring. exception/__init__.py re-exports them in a sorted __all__.\n- finding/finding.py: ReplayFinding, as the interface says. It logs DEBUG and INFO for what it reads, and ERROR just before each raise. Messages follow the exception-and-log-messages skill: one sentence per line, the first ending with `# noqa: E501`, cause and action. Never quote a value of the finding beyond the fingerprint and the script path.\n- src/hscaffold/module/qa/replay/__init__.py is empty.\n\nRules: AGENT.md and its Harness-Scaffold section (layers: module imports engine, extension, core and model, never command). One class per file, banners, Google docstrings, typing from typing, no `|` unions, no Any, utf-8 encoding, lazy logging, the logger as the last argument.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:\n- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)\n- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given\n- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names \"aborted-env\"\n- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint\n- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint\n- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project\n- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with \"/\"\n- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout\nEach is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.\n\nModule hscaffold.module.qa.replay.finding.finding:\n- class ReplayFinding\n  - SCENARIO_SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)\n  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.\n  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).\n  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob(\"*/\" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.\n  - It logs at ERROR before each raise and never logs a value of the finding.\nPrerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.",
    "done_when": "`uv run pytest tests/e2e/qa/replay/exception tests/e2e/qa/replay/finding -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Package hscaffold.module.qa.replay.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/replay/exception/replay_errors.py:\n- SEReplayError(SEQaError)   (SEQaError of hscaffold.module.qa.exception). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode of hscaffold.core.exception.enums)\n- SEReplayArgumentInvalid(SEReplayError), EXIT_CODE = ExitCode.USAGE: neither or both of a fingerprint and an item were given\n- SEReplayEnvironmentAborted(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the test environment cannot be restored. Its cause names \"aborted-env\"\n- SEReplayFingerprintUnknown(SEReplayError), EXIT_CODE = ExitCode.FAILURE: no ledger file for the fingerprint\n- SEReplayItemUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the filed item cannot be read or carries no fingerprint\n- SEReplayScenarioMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the scenario of the finding is no longer in the project\n- SEReplayScriptMissing(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script of the finding is missing. Its cause names the relative path with \"/\"\n- SEReplayScriptUnreadable(SEReplayError), EXIT_CODE = ExitCode.FAILURE: the script ended without a valid attempt line, or ran past its timeout\nEach is built as the SEError subclasses are, SE...(cause: str, action: str), and read back as .cause and .action.\n\nModule hscaffold.module.qa.replay.finding.finding:\n- class ReplayFinding\n  - SCENARIO_SUFFIX: ClassVar[str] = \".yaml\"\n  - __init__(self, project: Path, ledger: BugLedger, scenarios: Path, logger: Optional[Logger] = None) -> None   (BugLedger of hscaffold.module.qa.bug.ledger.ledger)\n  - report(self, fingerprint: str) -> BugReport: ledger.read(fingerprint). None raises SEReplayFingerprintUnknown naming the fingerprint. SEBugLedgerUnreadable propagates.\n  - script(self, report: BugReport) -> Path: project / report.script. report.script None, or no such file, raises SEReplayScriptMissing whose cause names report.script (or the scenario when the report has no script).\n  - scenario(self, report: BugReport) -> QaScenario: the first, in sorted order, of scenarios.glob(\"*/\" + report.scenario + SCENARIO_SUFFIX), read with FleetContract(ContractName.SCENARIO).read(path). No file, SEQaContractUnreadable or SEQaContractInvalid raises SEReplayScenarioMissing.\n  - It logs at ERROR before each raise and never logs a value of the finding.\nPrerequisites: BugLedger(folder: Path).read(fingerprint: str) -> Optional[BugReport] and write(report: BugReport) -> Path. BugReport of hscaffold.model.module.qa.bug.bug (fields fingerprint, script: Optional[str], scenario: str...). QaScenario of hscaffold.model.module.qa.scenario.scenario. FleetContract of hscaffold.module.qa.contract.contract.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "ReplayItem, the fingerprint read from a filed item",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/item/__init__.py",
      "src/hscaffold/module/qa/replay/item/item.py"
    ],
    "brief": "Write ReplayItem, which reads the fingerprint of a filed item through the project-management adapter and never writes to the tool. This covers UC-F8-06 alternative flow 1 and its \"Adapters involved\" (read only) (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-05 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md) and read_item of docs/technical/interfaces/pm-tool.md#operations. The item carries the fingerprint the way T8.06 files it: the label BugBody.LABEL_PREFIX + fingerprint, and the fingerprint as the first word of the title.\n\nWrite one class in item/item.py and an empty item/__init__.py. Log DEBUG for the decision (label or title), INFO for the fingerprint found, and ERROR before each raise. Never log the title or the body of the item.\n\nRules: AGENT.md and its Harness-Scaffold section (a module imports the extension interface ProjectToolAdapter, never a concrete adapter). One class per file, banners, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument. Messages follow the exception-and-log-messages skill.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.item.item:\n- class ReplayItem\n  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX (\"qa-fp-\", hscaffold.module.qa.bug.body.body.BugBody).\n  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.\n  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.\nErrors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).\nPrerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\" (hscaffold.model.module.qa.bug.bug).",
    "done_when": "`uv run pytest tests/e2e/qa/replay/item -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/item` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Module hscaffold.module.qa.replay.item.item:\n- class ReplayItem\n  - __init__(self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None) -> None. label_prefix defaults to BugBody.LABEL_PREFIX (\"qa-fp-\", hscaffold.module.qa.bug.body.body.BugBody).\n  - fingerprint(self, reference: str) -> str: calls adapter.read_item(reference) and no other method of the adapter, never a write. It returns the rest of the first label that starts with label_prefix and whose rest matches BugReport.FINGERPRINT_PATTERN, else the first word of BoardItem.title that matches the pattern.\n  - Raises SEReplayItemUnreadable when read_item returns a Degradation, when it raises SEProjectToolError (cause kept), or when the item carries no fingerprint. It logs at ERROR before raising and never logs the title.\nErrors: package hscaffold.module.qa.replay.exception, with SEReplayError(SEQaError) and EXIT_CODE ExitCode.FAILURE. SEReplayItemUnreadable(SEReplayError) has EXIT_CODE ExitCode.FAILURE and is built with (cause: str, action: str).\nPrerequisites: ProjectToolAdapter (hscaffold.extension.adapter.pm.tool), read_item(self, tool_id: str) -> Union[BoardItem, Degradation]. NoToolAdapter (hscaffold.extension.adapter.pm.none.none). BoardItem (hscaffold.model.extension.adapter.pm.board.item.item), fields roadmap_id, kind, title: str, tool_id, labels: List[str]... Degradation (hscaffold.model.extension.adapter.pm.degradation.degradation). SEProjectToolError and SEProjectToolRefusedError (hscaffold.model.extension.adapter.pm.exception). BugReport.FINGERPRINT_PATTERN = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\" (hscaffold.model.module.qa.bug.bug).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "ReplayText, the result lines of a replay",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/text/__init__.py",
      "src/hscaffold/module/qa/replay/text/text.py"
    ],
    "brief": "Write ReplayText, which gives the lines a replay prints: UC-F8-06 step 6, alternative flows 2 and 4 and error flow 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). The lines are the failed then line with its specification quotation, the evidence paths and the build, or \"not reproduced on this build\", with the degraded and quarantined labels. They must be the same on Windows, macOS and Linux apart from paths (NFR-PLAT-01 of docs/specs/05-non-functional/platforms.md, acceptance criterion 11), under BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\nWrite one class in text/text.py and an empty text/__init__.py. The texts are ClassVar constants, exactly as the interface gives them. Log DEBUG with the count of lines only, never their text.\n\nRules: AGENT.md and its Harness-Scaffold section. One class per file, banners, Google docstrings with every constant under Attributes, typing from typing, lazy logging, the logger as the last argument, British English.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.text.text:\n- class ReplayText\n  - DEGRADED: ClassVar[str] = \"Degraded: no test-environment contract, the script ran against a fresh data set.\"\n  - QUARANTINED: ClassVar[str] = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\"\n  - REPRODUCED: ClassVar[str] = \"Reproduced {fingerprint} on build {build}.\"\n  - NOT_REPRODUCED: ClassVar[str] = \"Not reproduced on this build: {build}.\"\n  - FAILED_THEN: ClassVar[str] = \"Failed: {line}\"\n  - FAILED_INDEX: ClassVar[str] = \"Failed: then line {index}.\"\n  - QUOTE: ClassVar[str] = \"Specification ({refs}): \\\"{quote}\\\"\"\n  - EVIDENCE: ClassVar[str] = \"Evidence: {path}\"\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:\n    - DEGRADED when replay.degraded.\n    - QUARANTINED.format(scenario=scenario.id) when quarantined.\n    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=\", \".join(report.spec_refs), quote=report.quote) when report.quote is set.\n    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).\n    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with \"/\" separators.\n    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.\nPrerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = \"not-reproduced\" and REPRODUCED = \"reproduced\". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].",
    "done_when": "`uv run pytest tests/e2e/qa/replay/text -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/text` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Module hscaffold.module.qa.replay.text.text:\n- class ReplayText\n  - DEGRADED: ClassVar[str] = \"Degraded: no test-environment contract, the script ran against a fresh data set.\"\n  - QUARANTINED: ClassVar[str] = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\"\n  - REPRODUCED: ClassVar[str] = \"Reproduced {fingerprint} on build {build}.\"\n  - NOT_REPRODUCED: ClassVar[str] = \"Not reproduced on this build: {build}.\"\n  - FAILED_THEN: ClassVar[str] = \"Failed: {line}\"\n  - FAILED_INDEX: ClassVar[str] = \"Failed: then line {index}.\"\n  - QUOTE: ClassVar[str] = \"Specification ({refs}): \\\"{quote}\\\"\"\n  - EVIDENCE: ClassVar[str] = \"Evidence: {path}\"\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - lines(self, report: BugReport, scenario: QaScenario, replay: BugReplay, quarantined: bool) -> List[str]. The lines, in this order:\n    - DEGRADED when replay.degraded.\n    - QUARANTINED.format(scenario=scenario.id) when quarantined.\n    - For outcome REPRODUCED: REPRODUCED.format(fingerprint=report.fingerprint, build=replay.build). Then FAILED_THEN.format(line=scenario.then[replay.failed_then]), or FAILED_INDEX.format(index=replay.failed_then) when the index is out of range. Then QUOTE.format(refs=\", \".join(report.spec_refs), quote=report.quote) when report.quote is set.\n    - For outcome NOT_REPRODUCED: NOT_REPRODUCED.format(build=replay.build).\n    - Last, one EVIDENCE.format(path=p) for each p of sorted(replay.evidence), with \"/\" separators.\n    - No date, absolute path or colour code, so the lines are the same on Windows, macOS and Linux.\nPrerequisites: BugReplay (hscaffold.model.module.qa.bug.replay.replay), fields date: datetime.date, build: str, outcome: ReplayOutcome, degraded: bool = False, failed_then: Optional[int] = None (required for REPRODUCED, refused for NOT_REPRODUCED), evidence: List[str] = []. ReplayOutcome (hscaffold.model.module.qa.bug.replay.enums), with NOT_REPRODUCED = \"not-reproduced\" and REPRODUCED = \"reproduced\". BugReport (hscaffold.model.module.qa.bug.bug), with fingerprint, spec_refs: List[str] and quote: Optional[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str and then: List[str].",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Script player: ScriptPlayRun, its factory and ProcessScriptRunner",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/script/__init__.py",
      "src/hscaffold/module/qa/replay/script/run/__init__.py",
      "src/hscaffold/module/qa/replay/script/run/run.py",
      "src/hscaffold/module/qa/replay/script/run/factory/__init__.py",
      "src/hscaffold/module/qa/replay/script/run/factory/factory.py",
      "src/hscaffold/module/qa/replay/script/runner/__init__.py",
      "src/hscaffold/module/qa/replay/script/runner/runner.py"
    ],
    "brief": "Write the concrete ScriptRunner the replay needs to play a stored script once, as TICKET.md's assumption asks. The repository holds only the abstract ScriptRunner of T8.05 (hscaffold.module.qa.verdict.runner.runner). This covers UC-F8-06 step 5 and alternative flow 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md). It uses the scenario's fixtures and clock and starts no agent (BR-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md). It removes the credential variables from the child (NFR-SEC-07, docs/specs/05-non-functional/security.md). A replay takes one script's time and no tokens (NFR-PERF-08, docs/specs/05-non-functional/performance.md). The script is a Python file (E-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md).\n\n- script/run/run.py: ScriptPlayRun, the only class that starts a process. It is an AsyncRunnable, one per play, built only by its factory (the process-runnable and runnable-factory rules). Use asyncio.create_subprocess_exec, never a shell. Wait with asyncio.wait_for on timeout_s and kill the process in close().\n- script/run/factory/factory.py: ScriptPlayRunFactory on RunnableFactory, like hscaffold/module/qa/report/run/factory/factory.py.\n- script/runner/runner.py: ProcessScriptRunner. restore() logs a WARNING that no test-environment contract restores the product. play() creates a ScriptPlayRun through the factory and awaits its execute().\n- The __init__.py files are empty.\n\nLogging: INFO for the play done (scenario ID, exit code, duration_ms), DEBUG for the steps, WARNING for the restore that cannot be done, ERROR before each raise. Never log stdout, stderr or environment values.\n\nRules: AGENT.md and its Harness-Scaffold section (lifecycle: initialize, run and close take no arguments, results are read from attributes, close is safe after a partial initialize). One class per file, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, units in names (timeout_s, duration_ms), lazy logging, the logger as the last argument, never passed when creating a class.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.script.run.run:\n- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)\n  - TIMEOUT_S: ClassVar[float] = 600.0\n  - TARGET_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_TARGET\". CLOCK_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_CLOCK\". FIXTURES_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_FIXTURES\". EVIDENCE_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_EVIDENCE\"\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)\n  - async initialize(self) -> None: creates folder (parents included).\n  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (\",\".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with \"/\". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.\n  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.\n  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.\n\nModule hscaffold.module.qa.replay.script.run.factory.factory:\n- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.\n\nModule hscaffold.module.qa.replay.script.runner.runner:\n- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - plays: int, the plays so far, 0 at first\n  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.\n  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.\nErrors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.\nPrerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key \"failed-then\", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].",
    "done_when": "`uv run pytest tests/e2e/qa/replay/script -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/script` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Module hscaffold.module.qa.replay.script.run.run:\n- class ScriptPlayRun(AsyncRunnable)   (AsyncRunnable of hscaffold.core.runnable.asynchronous: initialize, run, close, and execute() that runs all three and always closes)\n  - TIMEOUT_S: ClassVar[float] = 600.0\n  - TARGET_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_TARGET\". CLOCK_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_CLOCK\". FIXTURES_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_FIXTURES\". EVIDENCE_VARIABLE: ClassVar[str] = \"HSCAFFOLD_QA_EVIDENCE\"\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n  - attempt: Optional[ScriptAttempt] (None until run), exit_code: Optional[int] (None until run)\n  - async initialize(self) -> None: creates folder (parents included).\n  - async run(self) -> None: starts [interpreter or sys.executable, str(script)] with asyncio.create_subprocess_exec, cwd folder. Its environment is os.environ without the names in hidden, plus TARGET_VARIABLE (when target is set), CLOCK_VARIABLE (scenario.clock.isoformat(), when set), FIXTURES_VARIABLE (\",\".join(scenario.fixtures)) and EVIDENCE_VARIABLE (str(folder)). It waits at most timeout_s (TIMEOUT_S by default). The last non-empty stdout line must be a JSON object that ScriptAttempt.model_validate accepts, with scenario equal to scenario.id. Its evidence holds paths relative to folder, with \"/\". It sets attempt and exit_code. A non-zero exit with a valid attempt is no error.\n  - Raises SEReplayScriptUnreadable on a timeout, no line, invalid JSON, a refusal by ScriptAttempt or a scenario mismatch. It logs at ERROR first, never stdout or stderr content, only sizes and the exit code.\n  - async close(self) -> None: kills the process if it still runs. Safe after a failed or partial initialize.\n\nModule hscaffold.module.qa.replay.script.run.factory.factory:\n- class ScriptPlayRunFactory(RunnableFactory[ScriptPlayRun])   (RunnableFactory of hscaffold.core.runnable.factory.factory). Same __init__ arguments as ScriptPlayRun, and create(self) -> ScriptPlayRun gives a new run each call.\n\nModule hscaffold.module.qa.replay.script.runner.runner:\n- class ProcessScriptRunner(ScriptRunner)   (ScriptRunner of hscaffold.module.qa.verdict.runner.runner: async restore(self) -> None, async play(self, scenario: str) -> ScriptAttempt)\n  - __init__(self, script: Path, scenario: QaScenario, folder: Path, target: Optional[str] = None, hidden: Sequence[str] = (), interpreter: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - plays: int, the plays so far, 0 at first\n  - async restore(self) -> None: there is no test-environment contract, so it restores nothing, logs a WARNING and never raises.\n  - async play(self, scenario: str) -> ScriptAttempt: builds ScriptPlayRunFactory(script, self.scenario, folder, target, hidden, interpreter).create(), awaits its execute(), adds 1 to plays and returns its attempt. SEReplayScriptUnreadable propagates.\nErrors: SEReplayScriptUnreadable(SEReplayError), with EXIT_CODE ExitCode.FAILURE, from the package hscaffold.module.qa.replay.exception. SEReplayError subclasses SEQaError.\nPrerequisites: ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt), with scenario: str, passed: bool, failed_then: Optional[int] (key \"failed-then\", required when passed is false), outcome: str and evidence: List[str]. QaScenario (hscaffold.model.module.qa.scenario.scenario), with id: str, fixtures: List[str] and clock: Optional[datetime].",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "QaReplayRun and its factory",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/run/__init__.py",
      "src/hscaffold/module/qa/replay/run/run.py",
      "src/hscaffold/module/qa/replay/run/factory/__init__.py",
      "src/hscaffold/module/qa/replay/run/factory/factory.py"
    ],
    "brief": "Write QaReplayRun, the AsyncRunnable that replays one finding, and its factory. The run follows UC-F8-06 main flow steps 2 to 7, alternative flows 2 and 4 and error flows 1 to 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md):\n- read the finding and check its script and scenario;\n- restore the environment when a contract is given, and stop with aborted-env otherwise, leaving the ledger unchanged;\n- play the stored script once;\n- build the dated BugReplay;\n- render the lines;\n- record the replay on the finding in the ledger, but not for a quarantined script.\n\nBR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md: same fixtures and clock, no agent), BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) apply.\n\n- run/run.py: QaReplayRun, written like hscaffold/module/qa/report/run/run.py. Record the replay with BugLedger.write on a report validated again with its replays extended, for example BugReport.model_validate({**report.model_dump(by_alias=True), \"replays\": [...]}), so the ledger stays the one stable dump.\n- run/factory/factory.py: QaReplayRunFactory on RunnableFactory[QaReplayRun], which is the only place that calls QaReplayRun().\n- The __init__.py files are empty.\n\nLogging: INFO for the outcome and whether it was recorded, WARNING for the degraded and quarantined cases, ERROR before each raise. Log the fingerprint and counts, never the finding's text.\n\nRules: AGENT.md and its Harness-Scaffold section (lifecycle, factories, layers: no import of hscaffold.extension.adapter.ai). One class per file, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.run.run:\n- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)\n  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.\n  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f\"replay-{fingerprint}-{len(report.replays) + 1}\". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.\n  - async run(self) -> None:\n    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, \"aborted-env\" named) and nothing is written. Otherwise there is no restore and the replay is degraded.\n    - attempt = await runner.play(scenario.id), exactly once.\n    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with \"/\", or p as given when folder is not below project.\n    - lines = ReplayText().lines(report, scenario, replay, quarantined).\n    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.\n  - async close(self) -> None: safe after a failed or partial initialize.\n  - It imports no AI coding tool adapter and starts no agent.\n\nModule hscaffold.module.qa.replay.run.factory.factory:\n- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.\n\nUsed interfaces:\n- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.\n- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = \"Degraded: no test-environment contract, the script ran against a fresh data set.\", QUARANTINED = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\", REPRODUCED = \"Reproduced {fingerprint} on build {build}.\", NOT_REPRODUCED = \"Not reproduced on this build: {build}.\", FAILED_THEN = \"Failed: {line}\", EVIDENCE = \"Evidence: {path}\".\n- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.\n- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).",
    "done_when": "`uv run pytest tests/e2e/qa/replay/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay/run` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Module hscaffold.module.qa.replay.run.run:\n- class QaReplayRun(AsyncRunnable)   (hscaffold.core.runnable.asynchronous.AsyncRunnable: initialize, run, close, execute)\n  - __init__(self, project: Path, ledger_folder: Path, scenarios_folder: Path, runs_folder: Path, fingerprint: str, build: str, runner: Optional[ScriptRunner] = None, environment: bool = False, target: Optional[str] = None, hidden: Sequence[str] = (), flaky_history: Sequence[bool] = (), today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - Attributes: report: Optional[BugReport] = None, scenario: Optional[QaScenario] = None, replay: Optional[BugReplay] = None, quarantined: bool = False, recorded: bool = False, lines: List[str] = [], folder: Optional[Path] = None.\n  - async initialize(self) -> None: f = ReplayFinding(project, BugLedger(ledger_folder), scenarios_folder). report = f.report(fingerprint) (SEReplayFingerprintUnknown), script = f.script(report) (SEReplayScriptMissing), scenario = f.scenario(report) (SEReplayScenarioMissing). quarantined = ScriptQuarantine().quarantined(flaky_history). folder = runs_folder / f\"replay-{fingerprint}-{len(report.replays) + 1}\". When runner is None it builds ProcessScriptRunner(script, scenario, folder, target, hidden), and environment is then treated as False.\n  - async run(self) -> None:\n    - When environment is set: await runner.restore(). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception) raises SEReplayEnvironmentAborted (cause kept, \"aborted-env\" named) and nothing is written. Otherwise there is no restore and the replay is degraded.\n    - attempt = await runner.play(scenario.id), exactly once.\n    - replay = BugReplay(date=today or datetime.date.today(), build=build, outcome=ReplayOutcome.NOT_REPRODUCED if attempt.passed else ReplayOutcome.REPRODUCED, degraded=not environment, failed_then=attempt.failed_then, evidence=sorted paths). Each path is (folder / p) relative to project with \"/\", or p as given when folder is not below project.\n    - lines = ReplayText().lines(report, scenario, replay, quarantined).\n    - When not quarantined: BugLedger(ledger_folder).write(report updated with replays + [replay]) and recorded = True. When quarantined, nothing is written.\n  - async close(self) -> None: safe after a failed or partial initialize.\n  - It imports no AI coding tool adapter and starts no agent.\n\nModule hscaffold.module.qa.replay.run.factory.factory:\n- class QaReplayRunFactory(RunnableFactory[QaReplayRun]): same __init__ arguments, and create(self) -> QaReplayRun gives a new run each call.\n\nUsed interfaces:\n- ReplayFinding(project: Path, ledger: BugLedger, scenarios: Path), from hscaffold.module.qa.replay.finding.finding, with report(fingerprint) -> BugReport, script(report) -> Path and scenario(report) -> QaScenario.\n- ReplayText().lines(report, scenario, replay, quarantined) -> List[str], from hscaffold.module.qa.replay.text.text. DEGRADED = \"Degraded: no test-environment contract, the script ran against a fresh data set.\", QUARANTINED = \"Quarantined: the script of {scenario} is quarantined, no verdict is recorded.\", REPRODUCED = \"Reproduced {fingerprint} on build {build}.\", NOT_REPRODUCED = \"Not reproduced on this build: {build}.\", FAILED_THEN = \"Failed: {line}\", EVIDENCE = \"Evidence: {path}\".\n- ProcessScriptRunner(script, scenario, folder, target=None, hidden=(), interpreter=None), from hscaffold.module.qa.replay.script.runner.runner. Its restore() does nothing. play() runs the script with HSCAFFOLD_QA_TARGET, HSCAFFOLD_QA_CLOCK, HSCAFFOLD_QA_FIXTURES and HSCAFFOLD_QA_EVIDENCE and reads a JSON ScriptAttempt from the last stdout line.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayScenarioMissing and SEReplayScriptMissing, each an SEReplayError(SEQaError) with EXIT_CODE ExitCode.FAILURE.\n- BugReplay and ReplayOutcome of hscaffold.model.module.qa.bug.replay. BugReport.replays: List[BugReplay].\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner), ScriptQuarantine (hscaffold.module.qa.verdict.quarantine.quarantine, FLAKY_RUNS 2 in WINDOW_RUNS 5), BugLedger (hscaffold.module.qa.bug.ledger.ledger) and ScriptAttempt (hscaffold.model.module.qa.judge.attempt.attempt).",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "QaReplay, the module entry of the replay",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/qa/replay/replay.py"
    ],
    "brief": "Write QaReplay, the module the command calls, in the way QaDoctor of hscaffold/module/qa/runner/doctor/doctor.py is written. It covers UC-F8-06 trigger, main flow and alternative flow 1 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), BR-F8-05 (read only through the project-management adapter, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) and I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md: stdout and exit code are the interface). It does the following:\n- checks the argument;\n- resolves an item to its fingerprint through ReplayItem;\n- reads the credential variables of the runner settings;\n- builds the run through QaReplayRunFactory and executes it;\n- prints its lines through TerminalConsole.text;\n- returns the exit code.\n\nThe folders are the ClassVars of the interface, below the project. They stand for the Proposed qa.ledger-dir, qa.scenarios-dir and qa.runs-dir, as PersonaFlow's qa/personas does. Say so under Notes.\n\nLogging: INFO for the replay done (fingerprint, outcome), DEBUG for the item resolution, ERROR before raising SEReplayArgumentInvalid.\n\nRules: AGENT.md and its Harness-Scaffold section (module layer: it may import extension and core, never command). Nothing in src/ uses print. One class, banners with async after sync, Google docstrings, typing from typing, no `|` unions, no Any, lazy logging, the logger as the last argument, never passed when creating a class.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.replay.replay:\n- class QaReplay\n  - LEDGER_FOLDER: ClassVar[str] = \"qa/ledger\". SCENARIOS_FOLDER: ClassVar[str] = \"qa/scenarios\". RUNS_FOLDER: ClassVar[str] = \"qa/runs\". CONFIG_FILE: ClassVar[str] = \"harness.yaml\". BUILD: ClassVar[str] = \"unknown\"\n  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - async replay(self) -> ExitCode:\n    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.\n    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.\n    - hidden = RunnerSettingsSection().read().credential_variables.\n    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().\n    - It prints each of run.lines with console.text(line).\n    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.\n    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.\nUsed interfaces:\n- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.\n- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-<fp> or the first word of the title.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).\n- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\".\n- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).\n- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = \"hscaffold qa replay {fingerprint}\". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds \"## Replay\" and the report's replay command.",
    "done_when": "`uv run pytest tests/e2e/qa/replay -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/qa/replay` and `uv run mypy src/hscaffold/module/qa/replay` print no error.",
    "interface": "Module hscaffold.module.qa.replay.replay:\n- class QaReplay\n  - LEDGER_FOLDER: ClassVar[str] = \"qa/ledger\". SCENARIOS_FOLDER: ClassVar[str] = \"qa/scenarios\". RUNS_FOLDER: ClassVar[str] = \"qa/runs\". CONFIG_FILE: ClassVar[str] = \"harness.yaml\". BUILD: ClassVar[str] = \"unknown\"\n  - __init__(self, project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, adapter: Optional[ProjectToolAdapter] = None, runner: Optional[ScriptRunner] = None, environment: bool = False, flaky_history: Sequence[bool] = (), console: Optional[TerminalConsole] = None, today: Optional[datetime.date] = None, logger: Optional[Logger] = None) -> None\n  - async replay(self) -> ExitCode:\n    - Exactly one of fingerprint and item must be given, else SEReplayArgumentInvalid.\n    - With an item: the adapter, or AdapterLookup().project_tool(HarnessConfigFile().load(project / CONFIG_FILE)) when none is given, then fingerprint = ReplayItem(adapter).fingerprint(item). Nothing is written to the tool.\n    - hidden = RunnerSettingsSection().read().credential_variables.\n    - run = QaReplayRunFactory(project, project / LEDGER_FOLDER, project / SCENARIOS_FOLDER, project / RUNS_FOLDER, fingerprint, build or BUILD, runner, environment, target, hidden, flaky_history, today).create(), then await run.execute().\n    - It prints each of run.lines with console.text(line).\n    - It returns ExitCode.FAILURE when the bug was reproduced (run.replay.outcome is REPRODUCED), and ExitCode.SUCCESS when it was not reproduced.\n    - The SEReplayError subclasses, SEBugLedgerUnreadable and SEBugLedgerUnwritable propagate unchanged, for the command line to print with their EXIT_CODE. Nothing is written to the ledger then.\nUsed interfaces:\n- QaReplayRun and QaReplayRunFactory (hscaffold.module.qa.replay.run.run and .run.factory.factory), with attributes lines: List[str], replay: Optional[BugReplay], recorded: bool and quarantined: bool.\n- ReplayItem(adapter).fingerprint(reference) -> str (hscaffold.module.qa.replay.item.item), which reads the label qa-fp-<fp> or the first word of the title.\n- The errors of hscaffold.module.qa.replay.exception: SEReplayArgumentInvalid (EXIT_CODE ExitCode.USAGE), and SEReplayEnvironmentAborted, SEReplayFingerprintUnknown, SEReplayItemUnreadable, SEReplayScenarioMissing, SEReplayScriptMissing and SEReplayScriptUnreadable (EXIT_CODE ExitCode.FAILURE).\n- The result lines of ReplayText (hscaffold.module.qa.replay.text.text): \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\".\n- TerminalConsole (hscaffold.core.terminal.output.console.console, text(self, text: str, role: Optional[ThemeRole] = None) -> None). ExitCode (hscaffold.core.exception.enums). ScriptRunner (hscaffold.module.qa.verdict.runner.runner). SEVerdictRestoreFailed (hscaffold.module.qa.verdict.exception). ProjectToolAdapter (hscaffold.extension.adapter.pm.tool). AdapterLookup (hscaffold.extension.adapter.lookup.lookup). HarnessConfigFile (hscaffold.core.config.file). RunnerSettingsSection (hscaffold.module.qa.runner.settings.settings).\n- Existing, for test_report.py: BugFingerprint (hscaffold.module.qa.bug.fingerprint.fingerprint), whose replay(self, fingerprint: str) -> str uses REPLAY_COMMAND = \"hscaffold qa replay {fingerprint}\". BugBody (hscaffold.module.qa.bug.body.body), whose body(self, report: BugReport, left_out: Sequence[str] = ()) -> str holds \"## Replay\" and the report's replay command.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "The hscaffold qa replay command class",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15"
    ],
    "files": [
      "src/hscaffold/command/qa/replay.py",
      "src/hscaffold/command/qa/qa.py"
    ],
    "brief": "Write the command class of `hscaffold qa replay <fingerprint>` and `--item <reference>` (UC-F8-06 trigger, docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md), and register it in the qa group. It is a command class that holds no logic and calls the module QaReplay (docs/technical/architecture.md#the-six-layers, docs/technical/layout.md, I-T01-01 docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\n- src/hscaffold/command/qa/replay.py: QaReplayCommand, written exactly like QaDoctorCommand of src/hscaffold/command/qa/doctor.py. Its usage and exit codes go under the Notes of the replay docstring.\n- src/hscaffold/command/qa/qa.py: register QaReplayCommand beside the personas and doctor commands, and add its usage to the class Notes.\n\nRules: the Harness-Scaffold section of AGENT.md. Typer only in command/. No argparse and no sys.argv. A command class holds no branch, loop, try, with or comprehension (the command-logic rule). Google docstrings, typing from typing, no `|` unions, the logger as the last argument.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.qa.replay:\n- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)\n  - NAME: ClassVar[str] = \"replay\". HELP: ClassVar[str] = \"Replay a reported bug from its fingerprint or its filed item.\". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: returns self.replay\n  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option(\"--item\", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option(\"--target\", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option(\"--build\", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.\n- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.\n- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).\nUsed: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.",
    "done_when": "`uv run pytest tests/command/qa -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command/qa` and `uv run mypy src/hscaffold/command/qa` print no error. `uv run hscaffold qa replay --help` lists --item, --target and --build.",
    "interface": "Module hscaffold.command.qa.replay:\n- class QaReplayCommand(LifecycleCommand)   (LifecycleCommand of hscaffold.command.lifecycle.lifecycle: _roots() -> ScopeRoots with .project, _leave(ctx, code: ExitCode) -> None, and register(app) as QaDoctorCommand uses it)\n  - NAME: ClassVar[str] = \"replay\". HELP: ClassVar[str] = \"Replay a reported bug from its fingerprint or its filed item.\". FINGERPRINT_HELP, ITEM_HELP, TARGET_HELP and BUILD_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: returns self.replay\n  - replay(self, ctx: typer.Context, fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None, item: Annotated[Optional[str], typer.Option(\"--item\", help=QaReplayCommand.ITEM_HELP)] = None, target: Annotated[Optional[str], typer.Option(\"--target\", help=QaReplayCommand.TARGET_HELP)] = None, build: Annotated[Optional[str], typer.Option(\"--build\", help=QaReplayCommand.BUILD_HELP)] = None) -> None. The body is only `code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build).replay())` and `self._leave(ctx, code)`, with no branch, loop, try, with or comprehension.\n- hscaffold.command.qa.qa.QaCommand.register adds QaReplayCommand().register(group) beside QaPersonasCommand and the doctor. Its Usage note names `hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>]`.\n- Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown fingerprint, missing script or scenario, aborted-env, unreadable item or script output), 2 for neither or both of a fingerprint and --item (SEReplayArgumentInvalid).\nUsed: QaReplay(project: Path, fingerprint: Optional[str] = None, item: Optional[str] = None, target: Optional[str] = None, build: Optional[str] = None, ...) of hscaffold.module.qa.replay.replay, with async replay(self) -> ExitCode. It reads qa/ledger, qa/scenarios and qa/runs below the project and prints the lines of ReplayText: \"Reproduced {fingerprint} on build {build}.\", \"Failed: {line}\", \"Specification ({refs}): \\\"{quote}\\\"\", \"Evidence: {path}\", \"Not reproduced on this build: {build}.\" and \"Degraded: no test-environment contract, the script ran against a fresh data set.\". The SEReplayError subclasses of hscaffold.module.qa.replay.exception carry their EXIT_CODE, which the command line turns into the exit code.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "READMEs of the qa module, the qa models, the qa command group and the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/model/module/qa/README.md",
      "src/hscaffold/command/qa/README.md",
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code T8.07 changes, in the shape the readme skill gives (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works and a Mermaid diagram (TKT-29). Draw no graphify graph and touch no .graphify/ folder.\n\n- src/hscaffold/module/qa/README.md: add the replay. Cover these points:\n  - What `hscaffold qa replay <fingerprint>` and `--item <ref>` do, as UC-F8-06 says (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).\n  - Its parts: ReplayFinding, ReplayItem (read only through the project-management adapter, BR-F8-05, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), ProcessScriptRunner with ScriptPlayRun, QaReplayRun, ReplayText and QaReplay.\n  - The script protocol: HSCAFFOLD_QA_* variables, and a JSON ScriptAttempt as the last stdout line.\n  - The degraded and quarantined cases, aborted-env, and the exit codes.\n  - The folders qa/ledger, qa/scenarios and qa/runs/replay-<fingerprint>-<n>/.\n  - A Mermaid flowchart of the replay, from UC-F8-06's flowchart.\n  - In the contracts table, that bug-report now carries optional replays (E-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).\n- src/hscaffold/model/module/qa/README.md: add BugReplay and ReplayOutcome under the bug models, and BugReport.replays.\n- src/hscaffold/command/qa/README.md (new): the qa command group, with personas, doctor and replay, their usage and exit codes, how each class calls its module (docs/technical/architecture.md#the-six-layers, I-T01-01 docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), and a Mermaid diagram. Write it in the shape of the other command READMEs.\n- src/hscaffold/command/README.md, the README of the folder above command/qa/: change only the lines about the qa group. Add `hscaffold qa replay` to the qa commands it lists and link the new command/qa/README.md where it lists the groups' READMEs. Keep every other line as it is: T3.12 and T6.04 also change this file, so the ticket starts only once they are done (TKT-16).\n\nWrite in British English with no em dash, and state only what the code and the specifications state.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
