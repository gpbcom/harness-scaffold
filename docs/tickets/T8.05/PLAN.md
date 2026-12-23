# 🎫 T8.05: Deterministic verdicts

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
- [📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [🗃️ E-F8-03](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [🖥️ S-F8-01](../../specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md)
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T8.05 builds the deterministic judging of a QA run in src/hscaffold/module/qa/verdict/ (UC-F8-04, BR-F8-02, BR-F8-03, E-F8-03). It has these parts:
- an abstract ScriptRunner (restore and play) and the ScriptRerunner, which re-runs a failed script on fresh restores (3 out of 3 is a real failure, an outcome that differs is an intermittent bug, otherwise it is flaky), plus the quarantine rule;
- the TriageTree, the decision tree and the hard rules: no script means a usability issue, never a bug; an item outside the manifest is not yet delivered; a bug with no citation is refused;
- the TriageAgent and TriageStep, which ask a separate agent, retry once, then record triage-failed;
- the persona verdict, release status and tally rules (degraded is never pass, an S1 bug means blocked);
- VerdictStore, which writes verdicts.json byte for byte the same each time;
- JudgeRun and its factory, which tie the parts together.

E-F8-03 and E-F8-04 are used as T8.01 left them. AGENT.md (D37) puts every data holder in model/, so the new data holders go in a new package, src/hscaffold/model/module/qa/judge/: ScriptAttempt, ScriptRerun, TriageCandidate, TriageAnswer, TriageOutcome and their enums.

The plan has 16 tasks:
- Wave 1: seven test-writers. K07, the JudgeRun tests, imports the stand-in runner that K03 writes in the same wave, on the interface both tasks pin.
- Seven implementers, one concern each.
- K16: one doc-writer for the two non-container READMEs (module/qa and model/module/qa).

No file is held by T5.26 or T6.08: HarnessConfig, which T6.08 holds, is only imported. No .graphify/ folder, pyproject.toml, uv.lock or conf/ file is touched.

The relayed user request ("Claim all the tickets. Only start planning those who will run simultaneously first.") was addressed to the coordinator, not to this planner. Nothing in this plan was changed for it (TKT-19).

## 🧐 Assumptions

- The names `qa.retries` (default 2) and `qa.quarantine-after` (default flaky twice in five runs) and the command `hscaffold qa judge` are Proposed in the specifications. The roadmap row builds no command, so none is built here; the defaults are used as written.
- The roadmap row lists only `module/qa/verdict/` and its tests; the models of E-F8-03 and E-F8-04 are built by [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) and used as they are.
- The triage agent is started through the AI coding tool adapter and is stood in for by a fixed fake in the tests; no real agent is called.
- The verdict rules of E-F8-03 are Proposed defaults from the design and are applied as written.
- No design page of `docs/technical/` describes the QA module; the repository layout page is the closest one.
- The names `qa.retries` (default 2) and `qa.quarantine-after` (default flaky twice in five runs) and the command `hscaffold qa judge` are Proposed in the specifications. The roadmap row builds no command, so none is built here; the defaults are used as written.
- The roadmap row lists only `module/qa/verdict/` and its tests; the models of E-F8-03 and E-F8-04 are built by [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) and used as they are.
- The triage agent is started through the AI coding tool adapter and is stood in for by a fixed fake in the tests; no real agent is called.
- The verdict rules of E-F8-03 are Proposed defaults from the design and are applied as written.
- No design page of `docs/technical/` describes the QA module; the repository layout page is the closest one.
- The relayed user request ("Claim all the tickets. Only start planning those who will run simultaneously first.") was addressed to the coordinator, not to this planner. Nothing in this plan was changed for it (TKT-19).
- The judging needs data holders that E-F8-03 and E-F8-04 do not define: ScriptAttempt, ScriptRerun, TriageCandidate, TriageAnswer, TriageOutcome, and the enums FindingSource, MissionOutcome, RerunOutcome and TriageStatus. AGENT.md (D37) puts every Pydantic model in model/, so they go in a new package, src/hscaffold/model/module/qa/judge/, outside the two areas of the roadmap row. The T8.01 models are used unchanged.
- The test-environment contract is documentation only, and its transport is not set (module/qa/README.md). The script runner is therefore an abstract ScriptRunner (restore, play), stood in for by a scripted runner in the tests. A concrete runner comes with the contract.
- A failed script is re-run exactly qa.retries times (default 2), each after a fresh restore, so that "fails once in three" (BR-F8-02) can be judged. A script that fails on every attempt is a real failure. Passing attempts with more than one business outcome are intermittent; otherwise the script is flaky. The business outcome is the string the script reports (ScriptAttempt.outcome).
- qa.retries and qa.quarantine-after are Proposed and not read from harness.yaml (TICKET.md). Their defaults are ClassVars (RETRIES = 2; FLAKY_RUNS = 2 in WINDOW_RUNS = 5), and retries can be passed to the constructor. The flaky history is an input, as the specifications set no store for it. A quarantined script keeps its script result but creates no finding.
- An agent finding is reproduced only by the scenario script it names, re-run under the same rule. One with no script is always a usability issue, whatever the agent answers (acceptance criterion 3).
- TriageAnswer requires an impact for every kind. VerdictModel counts usability issues only by low, medium or high, so a bug the engine downgrades to a usability issue keeps the agent's impact.
- A bug answer with no spec-refs, quote or severity, or one citing a code path or an unknown ID, is refused by TriageAnswer. It is then handled as invalid output: one retry with the refusal, then triage-failed, left unclassified and never a bug (UC-F8-04 error flows 2 and 3).
- A bug's severity is the scenario's severity-if-failed when the candidate comes from a scenario, and the agent's otherwise.
- A bug or ambiguity is not-yet-delivered when the IDs it cites are not empty and none of them is in manifest.delivers (BR-F8-03).
- An "open" bug is one classified in this run. The ledger of earlier runs and the bug lifecycle belong to T8.06.
- A degraded run that would pass gets pass-with-findings: RunVerdict accepts this, and E-F8-03 forbids pass.
- A record that is already aborted (aborted-env or aborted-isolation), or a restore that fails, gives release-status aborted. In that case there is no re-run or triage, persona_verdicts is {} and the script results are those recorded. The verdict is still written and the inputs are never changed.
- A missing mission outcome for a persona with delivered items raises SEVerdictInputMissing, and nothing is written (UC-F8-04 error flow 5). The mission outcomes and workaround friction recorded by the run (UC-F8-03) have no specified file format, so JudgeRun takes them in memory.
- Personas not approved are listed as provisional. Every persona given is judged.
- Out of scope, as TICKET.md lists only module/qa/verdict/, and left to T8.06 (reports and filed bugs): fingerprints, findings/<fingerprint>.json, the findings ledger and the BugReport records. This ticket writes only verdicts.json, at the Proposed path <run folder>/verdicts.json. No hscaffold qa judge command is built.
- The triage agent's prompts are ClassVars, as PersonaAgent's are, so no template is added under conf/templates/qa/ and conf/README.md is untouched.
- The container READMEs above the changed folders (src/hscaffold/README.md, src/hscaffold/model/README.md, src/hscaffold/module/README.md) are left to the run (TKT-29). No task owns a .graphify/ folder.
- HarnessConfig (src/hscaffold/model/core/config/harness/config/config.py, held by T6.08) is only imported, never changed. No task touches a file held by T5.26 or T6.08.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 4 | [K11](#k11), [K13](#k13), [K14](#k14) | 3 of 3 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K15](#k15) | 1 of 1 |
| 7 | [K16](#k16) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the judge enums, ScriptAttempt and ScriptRerun models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the TriageCandidate, TriageAnswer and TriageOutcome models | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the verdict errors, the script re-runs and the quarantine | 🧪 test-writer | none | [K10](#k10), [K15](#k15) |
| 1 | [K04](#k04) Tests of the triage decision tree on labelled sample failures | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the triage agent and the triage step | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of the persona verdict, release status and tally rules and of the verdict store | 🧪 test-writer | none | [K13](#k13), [K14](#k14) |
| 1 | [K07](#k07) Tests of the JudgeRun job and its factory | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K08](#k08) Judge enums, ScriptAttempt and ScriptRerun models | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10) |
| 3 | [K09](#k09) TriageCandidate, TriageAnswer and TriageOutcome models | 🐍 implementer | [K02](#k02), [K08](#k08) | [K11](#k11), [K13](#k13), [K16](#k16) |
| 3 | [K10](#k10) Verdict errors, the abstract ScriptRunner, the ScriptRerunner and the quarantine | 🐍 implementer | [K03](#k03), [K08](#k08) | [K11](#k11), [K13](#k13), [K14](#k14), [K12](#k12) |
| 4 | [K11](#k11) TriageTree: the deterministic decision tree and hard rules | 🐍 implementer | [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12) |
| 4 | [K13](#k13) Persona verdict, release status and tally rules | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10) | [K15](#k15) |
| 4 | [K14](#k14) VerdictStore: the byte-identical verdicts.json | 🐍 implementer | [K06](#k06), [K10](#k10) | [K15](#k15) |
| 5 | [K12](#k12) TriageAgent and TriageStep | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11) | [K15](#k15) |
| 6 | [K15](#k15) JudgeRun job and JudgeRunFactory | 🐍 implementer | [K03](#k03), [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16) |
| 7 | [K16](#k16) Update the READMEs of module/qa and model/module/qa for the verdicts | 📝 doc-writer | [K15](#k15), [K09](#k09) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the judge enums, ScriptAttempt and ScriptRerun models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the TriageCandidate, TriageAnswer and TriageOutcome models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the verdict errors, the script re-runs and the quarantine"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the triage decision tree on labelled sample failures"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the triage agent and the triage step"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the persona verdict, release status and tally rules and of the verdict store"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the JudgeRun job and its factory"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Judge enums, ScriptAttempt and ScriptRerun models"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>TriageCandidate, TriageAnswer and TriageOutcome models"]:::implementer
    K10["K10 · 🐍 implementer<br/>Verdict errors, the abstract ScriptRunner, the ScriptRerunner and the quarantine"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>TriageTree: the deterministic decision tree and hard rules"]:::implementer
    K13["K13 · 🐍 implementer<br/>Persona verdict, release status and tally rules"]:::implementer
    K14["K14 · 🐍 implementer<br/>VerdictStore: the byte-identical verdicts.json"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>TriageAgent and TriageStep"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>JudgeRun job and JudgeRunFactory"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>Update the READMEs of module/qa and model/module/qa for the verdicts"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K08 --> K09
  K03 --> K10
  K08 --> K10
  K04 --> K11
  K09 --> K11
  K10 --> K11
  K06 --> K13
  K09 --> K13
  K10 --> K13
  K06 --> K14
  K10 --> K14
  K05 --> K12
  K10 --> K12
  K11 --> K12
  K03 --> K15
  K07 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K15 --> K16
  K09 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the judge enums, ScriptAttempt and ScriptRerun models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/judge/test_enums.py`
- `tests/model/module/qa/judge/attempt/test_attempt.py`
- `tests/model/module/qa/judge/rerun/test_rerun.py`

**Done when:** `uv run ruff check tests/model/module/qa/judge` passes. `uv run pytest tests/model/module/qa/judge -n 2` fails only with ModuleNotFoundError for hscaffold.model.module.qa.judge.

**Brief:**

Write the tests, before the code, of the new models package hscaffold.model.module.qa.judge: its enums.py, ScriptAttempt (one play of a scenario script) and ScriptRerun (a failed script with every attempt and the re-run outcome). They hold what the judging of a run needs, as stated in UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, main flow step 2 and alternative flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md: 3 failures out of 3 is a real failure; a pass with a different business outcome is an intermittent bug; otherwise it is flaky). Placement follows docs/specs/03-technical/repository-layout.md and AGENT.md (D37, models in model/).

- test_enums.py: one TestEnums class checking the members and values of FindingSource, MissionOutcome, RerunOutcome and TriageStatus (values in kebab-case).
- test_attempt.py: TestScriptAttempt with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Parametrise the bad values per field, each asserting its own exception. Add the failed_then rule: required when passed is false, refused when passed is true.
- test_rerun.py: TestScriptRerun with the same six tests, plus the attempts/result mismatch and the outcome/status mismatch.
- Build ScriptResult (hscaffold.model.module.qa.verdict.result.result) as T8.01 defines it.
- Look at tests/model/module/qa/verdict/result/test_result.py for the style. Name tests as sentences. No __init__.py in tests/.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_&lt;field> validator (mode="before") raising its own exception. Every exception is raised as SEX("Invalid &lt;field>: {value!r}.", "Must be ..."), two positional strings, like the existing SEScriptResultInvalidId.

hscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):
- FindingSource: AGENT = "agent", SCRIPT = "script"
- MissionOutcome: BLOCKED = "blocked", FAILED = "failed", PARTLY = "partly", SUCCEEDED = "succeeded"
- RerunOutcome: FLAKY = "flaky", INTERMITTENT = "intermittent", REAL_FAILURE = "real-failure"
- TriageStatus: CLASSIFIED = "classified", TRIAGE_FAILED = "triage-failed"

hscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.
- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario
- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed
- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen
- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome
- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence
- @model_validator(mode="after") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch
hscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.

hscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.
- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult
- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts
- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome
- @model_validator(mode="after") def check_rerun(self) -> ScriptRerun:
  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.
  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.
hscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.

### <a id="k02"></a>K02: Tests of the TriageCandidate, TriageAnswer and TriageOutcome models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/judge/candidate/test_candidate.py`
- `tests/model/module/qa/judge/answer/test_answer.py`
- `tests/model/module/qa/judge/outcome/test_outcome.py`

**Done when:** `uv run ruff check tests/model/module/qa/judge` passes. `uv run pytest tests/model/module/qa/judge/candidate tests/model/module/qa/judge/answer tests/model/module/qa/judge/outcome -n 2` fails only with ModuleNotFoundError for the judge packages.

**Brief:**

Write the tests, before the code, of the three triage models of hscaffold.model.module.qa.judge:
- TriageCandidate: a failure or an agent finding sent to triage.
- TriageAnswer: the triage agent's answer.
- TriageOutcome: a classified, or triage-failed, finding.

They carry the rules of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, steps 3-5 and error flows 2-4) and BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug cites at least one specification ID and quotes it in at most 25 words, otherwise it is refused. Acceptance criterion 4 of TICKET.md says a bug answer with no specification line is refused. Kinds, severities and impacts are those of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), from hscaffold.model.module.qa.enums.

- Each file holds one Test&lt;Model> class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Parametrise the bad values per field, each asserting its own exception.
- Add one test per cross-field rule of the model validators below, including:
  - a bug answer with no spec-refs, no quote or no severity;
  - a spec ref that is a code path;
  - a quote of 26 words;
  - an unknown spec ID when the validation context gives the known IDs. Pass the context the way tests/model/module/qa/bug/test_bug.py does for BugReport.
- Look at tests/model/module/qa/bug/test_bug.py for the style. Name tests as sentences. No __init__.py in tests/.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT="agent", SCRIPT="script"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY="flaky", INTERMITTENT="intermittent", REAL_FAILURE="real-failure"), TriageStatus (CLASSIFIED="classified", TRIAGE_FAILED="triage-failed"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_&lt;field> validator (mode="before") raising its own exception. Every exception is raised with two positional strings ("Invalid &lt;field>: {value!r}.", "Must be ..."). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.

hscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.
- EVERY_PERSONA: ClassVar[str] = "*"
- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId
- source: FindingSource -> SETriageCandidateInvalidSource
- persona: str (SLUG_PATTERN or "*") -> SETriageCandidateInvalidPersona
- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario
- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs
- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity
- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced
- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent
- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence
- @model_validator(mode="after") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced
hscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.

hscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.
- QUOTE_WORDS_MAX: ClassVar[int] = 25
- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate
- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind
- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact
- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity
- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs
- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote
- @model_validator(mode="after") def check_answer(self, info: ValidationInfo) -> TriageAnswer:
  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.
  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.
hscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.

hscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.
- QUOTE_WORDS_MAX: ClassVar[int] = 25
- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate
- status: TriageStatus -> SETriageOutcomeInvalidStatus
- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind
- persona: str (SLUG_PATTERN or "*") -> SETriageOutcomeInvalidPersona
- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity
- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact
- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs
- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote
- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent
- @model_validator(mode="after") def check_outcome(self) -> TriageOutcome:
  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch
  - kind BUG with no severity -> SETriageOutcomeNoSeverity
  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited
  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact
  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent
hscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.

### <a id="k03"></a>K03: Tests of the verdict errors, the script re-runs and the quarantine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/stand_in_runner.py`
- `tests/module/qa/verdict/exception/test_verdict_errors.py`
- `tests/module/qa/verdict/rerun/test_rerun.py`
- `tests/module/qa/verdict/quarantine/test_quarantine.py`

**Done when:** `uv run ruff check tests/module/qa/verdict` passes. `uv run pytest tests/module/qa/verdict/exception tests/module/qa/verdict/rerun tests/module/qa/verdict/quarantine -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.

**Brief:**

Write the tests, before the code, of these parts of hscaffold.module.qa.verdict: its error family, the abstract ScriptRunner, the ScriptRerunner and the ScriptQuarantine.

The rules come from UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md: main flow step 2, alternative flow 1, error flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md, the examples table):
- a script that fails 3 times out of 3 on fresh restores is a real failure;
- one that passes on a re-run with a different business outcome is intermittent;
- one where only timing differs is flaky;
- a script flaky twice in five runs is quarantined.

This covers acceptance criterion 5 of docs/tickets/T8.05/TICKET.md.

1. stand_in_runner.py: write the ScriptedRunner stand-in below, a real subclass of ScriptRunner with no mock (unittest.mock is not used). K07's tests, written in the same wave, import it on the interface below: keep its signature exactly as pinned.
2. test_verdict_errors.py: TestVerdictErrors checks that every error subclasses SEVerdictError and SEQaError, that EXIT_CODE is ExitCode.FAILURE, and that the package re-exports them.
3. test_rerun.py: TestScriptRerunner covers:
   - outcome() on labelled attempt lists;
   - result() status, attempts, failed_then and evidence;
   - rerun() of a first failed attempt making exactly `retries` restores and plays: 3/3 gives REAL_FAILURE with ScriptStatus.FAIL and attempts 3; fail then pass with another outcome gives INTERMITTENT; fail then pass with the same outcome gives FLAKY;
   - retries=0;
   - reproduce() returning None on a pass and a full rerun on a failure;
   - SEVerdictRestoreFailed propagating.
4. test_quarantine.py: TestScriptQuarantine parametrises the histories.

Run coroutines through asyncio.run inside sync tests, with no async test (convention async-test). Name tests as sentences. No __init__.py.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums.RerunOutcome (FLAKY="flaky", INTERMITTENT="intermittent", REAL_FAILURE="real-failure");
- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];
- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.

ScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.

hscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:
- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)
- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess
- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored
- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool
- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer
- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written
Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX("&lt;cause>.", "&lt;action>.").

hscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.
- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.
- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.

hscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner
- RETRIES: ClassVar[int] = 2
- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)
- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.
- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.
- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.
- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.

hscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine
- FLAKY_RUNS: ClassVar[int] = 2
- WINDOW_RUNS: ClassVar[int] = 5
- def __init__(self, logger: Optional[Logger] = None) -> None
- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.

Test helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)
- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None
- attributes restores: int (restores made), played: List[str] (scenarios played, in order)
- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore
- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order

### <a id="k04"></a>K04: Tests of the triage decision tree on labelled sample failures

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/triage/tree/test_tree.py`

**Done when:** `uv run ruff check tests/module/qa/verdict/triage/tree` passes. `uv run pytest tests/module/qa/verdict/triage/tree -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.

**Brief:**

Write the tests, before the code, of TriageTree: the deterministic decision tree and hard rules that the engine applies around the triage agent's answer.

Sources:
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): the five ordered questions of the main flow, and error flows 3 and 4.
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): no script means usability, never a bug.
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug citing an item the manifest does not list is not yet delivered; a baseline rule is a usability issue.
- Kinds and severities: E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

This covers acceptance criteria 1 and 3 of docs/tickets/T8.05/TICKET.md.

TestTriageTree:
- A pytest.mark.parametrize table of labelled sample failures (candidate, answer, delivered IDs, expected kind) covering every branch below.
- A flaky script candidate goes to test-defect with no answer: before() returns it.
- before() returns None for a reproduced candidate and for an agent finding.
- An agent finding with no reproducing script that the agent answers "bug" becomes usability-issue, never bug.
- A bug answer citing only undelivered IDs becomes not-yet-delivered.
- A bug from a scenario takes the scenario's severity over the agent's.
- An intermittent candidate gives an intermittent bug.
- failed() gives an unclassified triage-failed outcome.
- The same inputs give equal outcomes twice.

Build TriageCandidate and TriageAnswer from their models. Name tests as sentences. No __init__.py.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).
- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or "*"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].
- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.
- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.

FindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.

hscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.
  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).
  - Any other candidate returns None, and the triage agent is asked.
- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.
  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.
  2. answer.kind is TEST_DEFECT: TEST_DEFECT.
  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.
  4. answer.kind is AMBIGUITY: AMBIGUITY.
  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.
  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.
  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.
- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.

### <a id="k05"></a>K05: Tests of the triage agent and the triage step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/triage/agent/test_agent.py`
- `tests/module/qa/verdict/triage/agent/stand_in_adapter.py`
- `tests/module/qa/verdict/triage/test_triage.py`

**Done when:** `uv run ruff check tests/module/qa/verdict/triage` passes. `uv run pytest tests/module/qa/verdict/triage/agent tests/module/qa/verdict/triage/test_triage.py -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.

**Brief:**

Write the tests, before the code, of TriageAgent, which starts the triage agent through the AI coding tool adapter, and of TriageStep, which classifies every candidate.

Sources:
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 4; error flow 2 (an invalid output is retried once with the errors, then recorded as triage-failed and left unclassified, never defaulting to a bug); error flow 3 (a bug with no specification citation is refused); and "AI involvement" (the agent reads evidence files only and never ran the test).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).

This covers acceptance criterion 4 of docs/tickets/T8.05/TICKET.md. TICKET.md's assumptions say no real agent is called: use a fixed fake.

1. stand_in_adapter.py: a stand-in AI tool adapter whose headless run prints a fixed structured answer. Build it on tests.engine.orchestrator.run.agent.stand_in_ai_tool.StandInAiToolAdapter, as tests/module/qa/scenario/agent/stand_in_adapter.py does. It can answer differently on its first and second runs, and it records each request.
2. test_agent.py: TestTriageAgent checks:
   - the request: read and search tools only, the run folder as worktree, the task id;
   - the prompt names the candidate and its evidence;
   - adapter_for raises SEVerdictToolMissing with no tool;
   - answer() accepts a valid bug answer;
   - answer() raises SEVerdictTriageInvalid for a bug answer with no spec-refs or quote, for a code path as spec ref, and for an answer naming another candidate;
   - ask() retries once with the refusal and returns the second valid answer;
   - ask() raises SEVerdictTriageInvalid after two refusals, with `attempts` equal to 2.
3. test_triage.py: TestTriageStep, using a TriageAgent on the stand-in adapter, checks:
   - a flaky script candidate is settled without asking the agent;
   - an invalid answer twice gives a triage-failed outcome (no kind, never a bug);
   - the outcomes come back sorted by candidate id.

Build a HarnessConfig as tests/module/qa/scenario/run/run/helpers.py does. Run coroutines through asyncio.run in sync tests. Name tests as sentences. No __init__.py.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.
- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.
- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.

It also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:
- __init__(logger=None)
- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None
- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome
- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None

It uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.

hscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.
- TASK_ID: ClassVar[str] = "qa-triage"
- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)
- TIMEOUT_S: ClassVar[int] = 1800
- ATTEMPTS_MAX: ClassVar[int] = 2
- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.
- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal
- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.
- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given
- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f"{TASK_ID}-{candidate.id}", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)
- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.
- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.

hscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.
- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())
- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.
  - When tree.before(candidate) is not None, that is the outcome.
  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).
  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.
  - Returns the outcomes sorted by candidate id.

### <a id="k06"></a>K06: Tests of the persona verdict, release status and tally rules and of the verdict store

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/rule/persona/test_persona.py`
- `tests/module/qa/verdict/rule/release/test_release.py`
- `tests/module/qa/verdict/rule/tally/test_tally.py`
- `tests/module/qa/verdict/store/test_store.py`

**Done when:** `uv run ruff check tests/module/qa/verdict/rule tests/module/qa/verdict/store` passes. `uv run pytest tests/module/qa/verdict/rule tests/module/qa/verdict/store -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.

**Brief:**

Write the tests, before the code, of the verdict rules of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, the rules table) and of the store of verdicts.json.

Sources:
- E-F8-03: the rules table, and "Where it is stored".
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): steps 6 and 7, alternative flows 3 and 4, error flow 5.
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): the same inputs give the same verdicts.
- The repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md.

This covers acceptance criteria 2, 6 and 7 of docs/tickets/T8.05/TICKET.md.

1. test_persona.py: TestPersonaVerdictRule covers:
   - not-applicable with no delivered item, even with no mission;
   - SEVerdictInputMissing for a missing mission;
   - not-usable for a failed or blocked mission, or for an S1 bug on a delivered item of the persona (or of "*");
   - an S1 bug on another persona's item leaves this persona usable;
   - usable-with-workarounds for workaround friction, an S2 bug or a partly mission;
   - usable otherwise.
2. test_release.py: TestReleaseStatusRule covers:
   - aborted;
   - blocked by an open S1 bug, or by a not-usable persona;
   - pass-with-findings;
   - a degraded run that would pass is pass-with-findings, never pass;
   - pass.
3. test_tally.py: TestVerdictTally covers counts by kind and rating, triage-failed left out, and "unrated" for the other kinds. Coverage counts only accepted scenarios on delivered items. The counts and the RunVerdict built from them must be accepted by RunVerdict.
4. test_store.py: TestVerdictStore covers:
   - dump() is sorted-key UTF-8 JSON with LF and a final newline;
   - write() writes verdicts.json and returns its path;
   - two writes of the same verdict give identical bytes, and the file is left untouched (its mtime does not change);
   - an unwritable folder raises SEVerdictUnwritable.

Build QaPersona, ReleaseManifest, QaScenario and RunVerdict from their T8.01 models, like the model tests in tests/model/module/qa/. Name tests as sentences. No __init__.py.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Uses these models:
- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED="blocked", FAILED="failed", PARTLY="partly", SUCCEEDED="succeeded". TriageStatus: CLASSIFIED, TRIAGE_FAILED.
- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or "*"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.
- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = "unrated"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).
- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.
- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).

A bug "on the delivered items of a persona" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or "*", and at least one of whose spec_refs is among the persona's delivered items.

hscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted
- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:
  - no delivered item: NOT_APPLICABLE (no mission needed);
  - mission None: raises SEVerdictInputMissing (no verdict is guessed);
  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;
  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;
  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.

hscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule
- def __init__(self, logger: Optional[Logger] = None) -> None
- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:
  - aborted: ABORTED;
  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;
  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;
  - degraded: PASS_WITH_FINDINGS, never PASS;
  - otherwise: PASS.

hscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally
- def __init__(self, logger: Optional[Logger] = None) -> None
- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.
- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.

hscaffold.module.qa.verdict.store.store: class VerdictStore
- FILE_NAME: ClassVar[str] = "verdicts.json"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final "\n", encoded as UTF-8 with LF line ends
- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.

### <a id="k07"></a>K07: Tests of the JudgeRun job and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/run/stand_in_agent.py`
- `tests/module/qa/verdict/run/run/conftest.py`
- `tests/module/qa/verdict/run/run/helpers.py`
- `tests/module/qa/verdict/run/run/test_judging.py`
- `tests/module/qa/verdict/run/run/test_determinism.py`
- `tests/module/qa/verdict/run/run/test_abort.py`
- `tests/module/qa/verdict/run/factory/test_factory.py`

**Done when:** `uv run ruff check tests/module/qa/verdict/run` passes. `uv run pytest tests/module/qa/verdict/run -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict, hscaffold.model.module.qa.judge or tests.module.qa.verdict.stand_in_runner.

**Brief:**

Write the tests, before the code, of JudgeRun, the AsyncRunnable that judges one recorded run from end to end, and of JudgeRunFactory.

Sources:
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): main flow 1-7, alternative flows 1, 3 and 4, error flows 1, 2 and 5.
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md).
- The repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md.

Together they check acceptance criteria 2, 3, 5, 6 and 7 of docs/tickets/T8.05/TICKET.md from end to end.

Use ScriptedRunner of tests/module/qa/verdict/stand_in_runner.py: another task of the same wave (K03) writes it, so it may not be in your worktree. Import it as `from tests.module.qa.verdict.stand_in_runner import ScriptedRunner` and use it only through the interface pinned below; do not create or change that file. Write CannedTriageAgent in tests/module/qa/verdict/run/stand_in_agent.py.

1. helpers.py and conftest.py: a RunRecord, personas, a manifest, scenarios, attempts and a HarnessConfig, in the style of tests/module/qa/scenario/run/run/helpers.py.
2. test_judging.py:
   - a script failing 3/3 is re-run twice, sent to triage and becomes a bug, so an S1 bug gives a blocked release and a not-usable persona;
   - an agent finding with no scenario is a usability-issue and never a bug;
   - a flaky script is a test defect, with no agent asked;
   - a quarantined script creates no finding but keeps its script result;
   - a degraded record is never pass;
   - a persona with no delivered item is not-applicable;
   - provisional lists the personas that are not approved;
   - verdicts.json is written in the folder.
3. test_determinism.py: two runs on the same inputs, in two folders, write byte-identical verdicts.json and equal RunVerdicts.
4. test_abort.py:
   - a runner that cannot restore gives release-status aborted and persona_verdicts {}, and the inputs are unchanged;
   - an aborted-env record gives aborted with no re-run;
   - a missing mission for an applicable persona raises SEVerdictInputMissing and writes no file;
   - an attempt of an unknown scenario raises SEVerdictInputMissing in initialize.
5. test_factory.py: TestJudgeRunFactory checks that create() returns a JudgeRun holding the inputs.

Run the job with asyncio.run(run.execute()) in sync tests. Name tests as sentences. One Test&lt;Subject> class per file. No __init__.py.

The code does not exist yet: the tests must fail only because the modules are missing.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).
- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.
- ScriptRerun (rerun.rerun): result, attempts, outcome.
- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.
- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.
- TriageOutcome (outcome.outcome).

The T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.

Module classes:
- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);
- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;
- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;
- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;
- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];
- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);
- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);
- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);
- VerdictStore (store.store): FILE_NAME = "verdicts.json", write(folder, verdict) -> Path.

Errors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.

hscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.
- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
  - attempts: the first attempt of each scenario, as played by the run.
  - findings: the persona agents' findings, with source AGENT.
  - missions: the mission outcome by persona id.
  - workarounds: the persona ids with workaround friction.
  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.
  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).
- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.
- async def run(self) -> None: does these steps.
  1. Takes the attempts in scenario order.
     - A passed attempt gives a ScriptResult with status PASS and attempts 1.
     - A failed attempt is await rerunner.rerun(attempt).
     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.
     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).
  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.
  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).
  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.
  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).
  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).
  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.
- async def close(self) -> None: releases nothing and is safe after a failed initialize.

hscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.

Test helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)
- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)
- attributes restores: int and played: List[str]
- restore() raises SEVerdictRestoreFailed when restorable is False
- play(scenario) returns the next attempt listed for that scenario

Test helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)
- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])
- attribute asked: List[str]
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none

### <a id="k08"></a>K08: Judge enums, ScriptAttempt and ScriptRerun models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/judge/__init__.py`
- `src/hscaffold/model/module/qa/judge/enums.py`
- `src/hscaffold/model/module/qa/judge/attempt/__init__.py`
- `src/hscaffold/model/module/qa/judge/attempt/attempt.py`
- `src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py`
- `src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py`
- `src/hscaffold/model/module/qa/judge/rerun/__init__.py`
- `src/hscaffold/model/module/qa/judge/rerun/rerun.py`
- `src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py`
- `src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/judge/test_enums.py tests/model/module/qa/judge/attempt tests/model/module/qa/judge/rerun -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/qa/judge` and `uv run mypy src/hscaffold/model/module/qa/judge` report nothing.

**Brief:**

Create the models package hscaffold.model.module.qa.judge: its enums.py, ScriptAttempt and ScriptRerun, with their grouped exceptions. These are the data holders of the script re-runs of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, step 2 and alternative flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).

Placement follows docs/specs/03-technical/repository-layout.md and AGENT.md:
- D37: Pydantic, importing only hscaffold.model and hscaffold.core.exception, no logging, no @classmethod;
- D38: kebab-case values;
- exceptions grouped in &lt;model>_exceptions.py, base first, with a sorted __all__ in exception/__init__.py;
- one class per file and Google docstrings.

Write them like ScriptResult in src/hscaffold/model/module/qa/verdict/result/result.py, and reuse the QaModel helpers. Make the K01 tests pass without changing them. If a test contradicts the interface, report it in blocked_by.

Interface (the tests and the code meet on it): Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_&lt;field> validator (mode="before") raising its own exception. Every exception is raised as SEX("Invalid &lt;field>: {value!r}.", "Must be ..."), two positional strings, like the existing SEScriptResultInvalidId.

hscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):
- FindingSource: AGENT = "agent", SCRIPT = "script"
- MissionOutcome: BLOCKED = "blocked", FAILED = "failed", PARTLY = "partly", SUCCEEDED = "succeeded"
- RerunOutcome: FLAKY = "flaky", INTERMITTENT = "intermittent", REAL_FAILURE = "real-failure"
- TriageStatus: CLASSIFIED = "classified", TRIAGE_FAILED = "triage-failed"

hscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.
- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario
- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed
- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen
- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome
- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence
- @model_validator(mode="after") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch
hscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.

hscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.
- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult
- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts
- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome
- @model_validator(mode="after") def check_rerun(self) -> ScriptRerun:
  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.
  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.
hscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.

### <a id="k09"></a>K09: TriageCandidate, TriageAnswer and TriageOutcome models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K11](#k11), [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/judge/candidate/__init__.py`
- `src/hscaffold/model/module/qa/judge/candidate/candidate.py`
- `src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py`
- `src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py`
- `src/hscaffold/model/module/qa/judge/answer/__init__.py`
- `src/hscaffold/model/module/qa/judge/answer/answer.py`
- `src/hscaffold/model/module/qa/judge/answer/exception/__init__.py`
- `src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py`
- `src/hscaffold/model/module/qa/judge/outcome/__init__.py`
- `src/hscaffold/model/module/qa/judge/outcome/outcome.py`
- `src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py`
- `src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/judge -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/qa/judge` and `uv run mypy src/hscaffold/model/module/qa/judge` report nothing.

**Brief:**

Create the three triage models of hscaffold.model.module.qa.judge, with their grouped exceptions:
- TriageCandidate: a failure or agent finding sent to triage.
- TriageAnswer: the triage agent's answer.
- TriageOutcome: a classified or triage-failed finding.

They carry the rules of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, steps 3-5 and error flows 2-4) and BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug cites a specification ID and quotes it in at most 25 words, or it is refused. Kinds, severities and impacts are those of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

Write them like BugReport in src/hscaffold/model/module/qa/bug/bug.py, which already has the quote, spec-ID and known-ID checks: reuse QaModel._spec_ids and _unknown_ids. Placement follows docs/specs/03-technical/repository-layout.md and AGENT.md (D37, D38, grouped exceptions, sorted __all__, Google docstrings, no logging). The enums come from K08's hscaffold.model.module.qa.judge.enums.

Make the K02 tests pass without changing them. If a test contradicts the interface, report it in blocked_by.

Interface (the tests and the code meet on it): Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT="agent", SCRIPT="script"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY="flaky", INTERMITTENT="intermittent", REAL_FAILURE="real-failure"), TriageStatus (CLASSIFIED="classified", TRIAGE_FAILED="triage-failed"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_&lt;field> validator (mode="before") raising its own exception. Every exception is raised with two positional strings ("Invalid &lt;field>: {value!r}.", "Must be ..."). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.

hscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.
- EVERY_PERSONA: ClassVar[str] = "*"
- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId
- source: FindingSource -> SETriageCandidateInvalidSource
- persona: str (SLUG_PATTERN or "*") -> SETriageCandidateInvalidPersona
- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario
- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs
- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity
- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced
- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent
- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence
- @model_validator(mode="after") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced
hscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.

hscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.
- QUOTE_WORDS_MAX: ClassVar[int] = 25
- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate
- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind
- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact
- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity
- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs
- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote
- @model_validator(mode="after") def check_answer(self, info: ValidationInfo) -> TriageAnswer:
  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.
  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.
hscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.

hscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.
- QUOTE_WORDS_MAX: ClassVar[int] = 25
- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate
- status: TriageStatus -> SETriageOutcomeInvalidStatus
- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind
- persona: str (SLUG_PATTERN or "*") -> SETriageOutcomeInvalidPersona
- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity
- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact
- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs
- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote
- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent
- @model_validator(mode="after") def check_outcome(self) -> TriageOutcome:
  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch
  - kind BUG with no severity -> SETriageOutcomeNoSeverity
  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited
  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact
  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent
hscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.

### <a id="k10"></a>K10: Verdict errors, the abstract ScriptRunner, the ScriptRerunner and the quarantine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K11](#k11), [K13](#k13), [K14](#k14), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/__init__.py`
- `src/hscaffold/module/qa/verdict/exception/__init__.py`
- `src/hscaffold/module/qa/verdict/exception/verdict_errors.py`
- `src/hscaffold/module/qa/verdict/runner/__init__.py`
- `src/hscaffold/module/qa/verdict/runner/runner.py`
- `src/hscaffold/module/qa/verdict/rerun/__init__.py`
- `src/hscaffold/module/qa/verdict/rerun/rerun.py`
- `src/hscaffold/module/qa/verdict/quarantine/__init__.py`
- `src/hscaffold/module/qa/verdict/quarantine/quarantine.py`

**Done when:** `uv run pytest tests/module/qa/verdict/exception tests/module/qa/verdict/rerun tests/module/qa/verdict/quarantine -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create the package hscaffold.module.qa.verdict with these parts:
- its error family (exception/verdict_errors.py);
- the abstract ScriptRunner, which restores the test environment and plays one scenario script;
- the ScriptRerunner, which applies the re-run rule;
- the ScriptQuarantine.

The rules come from UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md: step 2, alternative flow 1, error flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md: 3 failures out of 3 is a real failure, a different business outcome is an intermittent bug, otherwise flaky, and a script flaky twice in five runs is quarantined). The module sits in module/qa/verdict/ as docs/specs/03-technical/repository-layout.md places the QA module, and uses only engine, extension, core and model (D54).

Rules to follow:
- qa.retries and qa.quarantine-after are Proposed and not read from harness.yaml: use the ClassVars, and retries can be passed to the constructor.
- AGENT.md applies:
  - a logger stored by each class, never passed on;
  - DEBUG, INFO and WARNING where they apply, and ERROR just before each raise;
  - no `run` method (ScriptRunner plays, it is no Runnable) and no process started;
  - async methods after the sync ones;
  - Google docstrings and British English.
- Errors follow src/hscaffold/module/qa/scenario/exception/scenario_errors.py.

Make the K03 tests pass without changing them.

Note: the last path of `files` is src/hscaffold/module/qa/verdict/quarantine/quarantine.py.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums.RerunOutcome (FLAKY="flaky", INTERMITTENT="intermittent", REAL_FAILURE="real-failure");
- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];
- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.

ScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.

hscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:
- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)
- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess
- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored
- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool
- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer
- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written
Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX("&lt;cause>.", "&lt;action>.").

hscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.
- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.
- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.

hscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner
- RETRIES: ClassVar[int] = 2
- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)
- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.
- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.
- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.
- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.

hscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine
- FLAKY_RUNS: ClassVar[int] = 2
- WINDOW_RUNS: ClassVar[int] = 5
- def __init__(self, logger: Optional[Logger] = None) -> None
- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.

Test helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)
- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None
- attributes restores: int (restores made), played: List[str] (scenarios played, in order)
- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore
- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order

### <a id="k11"></a>K11: TriageTree: the deterministic decision tree and hard rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/triage/__init__.py`
- `src/hscaffold/module/qa/verdict/triage/tree/__init__.py`
- `src/hscaffold/module/qa/verdict/triage/tree/tree.py`

**Done when:** `uv run pytest tests/module/qa/verdict/triage/tree -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/triage` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create TriageTree. It is the decision tree that UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) gives in its five ordered questions, and it applies the hard rules to the triage agent's answer (error flows 3 and 4).

The rules it follows:
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): an agent finding no script reproduces is a usability issue, never a bug; a flaky script with the same outcome on every attempt is a test defect.
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): an item the manifest does not list is not yet delivered.
- The kinds come from E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

The class is pure and deterministic, and asks no agent. Branch with match/case on FindingKind where it reads well. Log at DEBUG the decision taken for each candidate (its id and kind, never a quote). Follow AGENT.md: logger stored, Google docstrings, no module-level code. The module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).

Make the K04 tests pass without changing them.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).
- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or "*"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].
- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.
- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.

FindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.

hscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.
  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).
  - Any other candidate returns None, and the triage agent is asked.
- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.
  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.
  2. answer.kind is TEST_DEFECT: TEST_DEFECT.
  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.
  4. answer.kind is AMBIGUITY: AMBIGUITY.
  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.
  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.
  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.
- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.

### <a id="k13"></a>K13: Persona verdict, release status and tally rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/rule/__init__.py`
- `src/hscaffold/module/qa/verdict/rule/persona/__init__.py`
- `src/hscaffold/module/qa/verdict/rule/persona/persona.py`
- `src/hscaffold/module/qa/verdict/rule/release/__init__.py`
- `src/hscaffold/module/qa/verdict/rule/release/release.py`
- `src/hscaffold/module/qa/verdict/rule/tally/__init__.py`
- `src/hscaffold/module/qa/verdict/rule/tally/tally.py`

**Done when:** `uv run pytest tests/module/qa/verdict/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/rule` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create PersonaVerdictRule, ReleaseStatusRule and VerdictTally. They compute the per-persona verdicts, the release status, the counts and the coverage by the rules of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, rules table).

The rules they follow:
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 6; alternative flow 3 (a degraded run is never pass); alternative flow 4 (no delivered item gives not-applicable); error flow 5 (a missing input is reported, never guessed).
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): the same inputs give the same verdicts.

Pure, deterministic code: iterate in sorted order, and use match/case on the enums. What it produces must be accepted by the T8.01 RunVerdict and VerdictModel validators (src/hscaffold/model/module/qa/verdict/model.py and verdict.py). Log the decision at DEBUG, and ERROR before raising SEVerdictInputMissing. Follow AGENT.md: logger stored, Google docstrings. The module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).

Make the K06 rule tests pass without changing them.

Interface (the tests and the code meet on it): Uses these models:
- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED="blocked", FAILED="failed", PARTLY="partly", SUCCEEDED="succeeded". TriageStatus: CLASSIFIED, TRIAGE_FAILED.
- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or "*"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.
- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = "unrated"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).
- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.
- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).

A bug "on the delivered items of a persona" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or "*", and at least one of whose spec_refs is among the persona's delivered items.

hscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted
- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:
  - no delivered item: NOT_APPLICABLE (no mission needed);
  - mission None: raises SEVerdictInputMissing (no verdict is guessed);
  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;
  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;
  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.

hscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule
- def __init__(self, logger: Optional[Logger] = None) -> None
- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:
  - aborted: ABORTED;
  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;
  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;
  - degraded: PASS_WITH_FINDINGS, never PASS;
  - otherwise: PASS.

hscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally
- def __init__(self, logger: Optional[Logger] = None) -> None
- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.
- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.

hscaffold.module.qa.verdict.store.store: class VerdictStore
- FILE_NAME: ClassVar[str] = "verdicts.json"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final "\n", encoded as UTF-8 with LF line ends
- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.

### <a id="k14"></a>K14: VerdictStore: the byte-identical verdicts.json

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/store/__init__.py`
- `src/hscaffold/module/qa/verdict/store/store.py`

**Done when:** `uv run pytest tests/module/qa/verdict/store -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/store` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create VerdictStore. It writes the verdict of a run to &lt;run folder>/verdicts.json, the Proposed path of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, "Where it is stored") and UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, step 7, "Files written").

The same verdict gives the same bytes on every system and every run (BR-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md; the repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md). A file with the same bytes is not rewritten.

Write it like ScenarioStore (src/hscaffold/module/qa/scenario/store/store.py):
- open files with encoding utf-8, or write bytes;
- log INFO for a write and DEBUG for an unchanged file;
- log ERROR before raising SEVerdictUnwritable from the OSError, logging type(error).__name__ only.

Follow AGENT.md. Make the K06 store tests pass without changing them.

Interface (the tests and the code meet on it): Uses these models:
- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED="blocked", FAILED="failed", PARTLY="partly", SUCCEEDED="succeeded". TriageStatus: CLASSIFIED, TRIAGE_FAILED.
- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or "*"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.
- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = "unrated"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).
- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.
- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).

A bug "on the delivered items of a persona" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or "*", and at least one of whose spec_refs is among the persona's delivered items.

hscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.
- def __init__(self, logger: Optional[Logger] = None) -> None
- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted
- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:
  - no delivered item: NOT_APPLICABLE (no mission needed);
  - mission None: raises SEVerdictInputMissing (no verdict is guessed);
  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;
  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;
  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.

hscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule
- def __init__(self, logger: Optional[Logger] = None) -> None
- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:
  - aborted: ABORTED;
  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;
  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;
  - degraded: PASS_WITH_FINDINGS, never PASS;
  - otherwise: PASS.

hscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally
- def __init__(self, logger: Optional[Logger] = None) -> None
- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.
- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.

hscaffold.module.qa.verdict.store.store: class VerdictStore
- FILE_NAME: ClassVar[str] = "verdicts.json"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final "\n", encoded as UTF-8 with LF line ends
- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.

### <a id="k12"></a>K12: TriageAgent and TriageStep

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10), [K11](#k11) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/triage/agent/__init__.py`
- `src/hscaffold/module/qa/verdict/triage/agent/agent.py`
- `src/hscaffold/module/qa/verdict/triage/triage.py`

**Done when:** `uv run pytest tests/module/qa/verdict/triage -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/triage` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create TriageAgent and TriageStep.
- TriageAgent starts the triage agent through the AI coding tool adapter. That agent ran no test and reads only the evidence files of the run folder, with read and search tools only.
- TriageStep classifies every candidate with the TriageTree, and asks the agent only where the tree needs it.

Sources:
- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 4; error flow 2 (an invalid output is retried once with the errors, then recorded as triage-failed and left unclassified, never a bug); error flow 3 (a bug with no specification citation is refused); and "AI involvement".
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- BR-F8-01 is respected through the read-only tools and the evidence folder.

Mirror ScenarioCompilerAgent (src/hscaffold/module/qa/scenario/agent/agent.py) for adapter_for, answer and ask, and PersonaAgent (src/hscaffold/module/qa/persona/agent/agent.py) for the ClassVar prompts, the retry and the read and search tools. No template file under conf/ is added.

Never log or quote the prompt or the answer, only the candidate id, the status and the refusal's exception class name. Follow AGENT.md: a logger stored, never passed (the TriageTree() built here gets none); async methods after sync ones; Google docstrings; ERROR before each raise.

Make the K05 tests pass without changing them.

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.
- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.
- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.

It also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:
- __init__(logger=None)
- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None
- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome
- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None

It uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.

hscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.
- TASK_ID: ClassVar[str] = "qa-triage"
- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)
- TIMEOUT_S: ClassVar[int] = 1800
- ATTEMPTS_MAX: ClassVar[int] = 2
- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.
- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal
- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.
- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given
- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f"{TASK_ID}-{candidate.id}", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)
- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.
- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.

hscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.
- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())
- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.
  - When tree.before(candidate) is not None, that is the outcome.
  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).
  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.
  - Returns the outcomes sorted by candidate id.

### <a id="k15"></a>K15: JudgeRun job and JudgeRunFactory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K03](#k03), [K07](#k07), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/run/__init__.py`
- `src/hscaffold/module/qa/verdict/run/run.py`
- `src/hscaffold/module/qa/verdict/run/factory/__init__.py`
- `src/hscaffold/module/qa/verdict/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/qa/verdict -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.

**Brief:**

Create JudgeRun, the AsyncRunnable that judges one recorded run of the fleet from end to end (UC-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, main flow 1-7, alternative flows 1, 3 and 4, error flows 1, 2 and 5). Also create JudgeRunFactory, the only place that builds it (AGENT.md, Lifecycle and factories).

The run does this:
- re-runs the failed scripts on fresh restores (BR-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md);
- reproduces the agent findings through their scenario script;
- sends the candidates to triage, where a bug cites its specification (BR-F8-03, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md);
- computes the persona verdicts and the release status (E-F8-03, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);
- writes verdicts.json.

It never changes its inputs. The same inputs give the same file (docs/specs/05-non-functional/reliability-and-repeatability.md).

Write it like ScenarioCompileRun and ScenarioCompileRunFactory (src/hscaffold/module/qa/scenario/run/). Follow AGENT.md:
- no logger passed to the classes it builds;
- INFO for what was done (how many re-runs, candidates and findings, the release status);
- WARNING for an abort;
- ERROR before each raise;
- async methods after sync ones;
- the module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).

Make the K07 tests pass without changing them (they use the stand-in runner of K03).

Interface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:
- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).
- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.
- ScriptRerun (rerun.rerun): result, attempts, outcome.
- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.
- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.
- TriageOutcome (outcome.outcome).

The T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.

Module classes:
- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);
- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;
- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;
- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;
- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];
- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);
- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);
- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);
- VerdictStore (store.store): FILE_NAME = "verdicts.json", write(folder, verdict) -> Path.

Errors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.

hscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.
- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
  - attempts: the first attempt of each scenario, as played by the run.
  - findings: the persona agents' findings, with source AGENT.
  - missions: the mission outcome by persona id.
  - workarounds: the persona ids with workaround friction.
  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.
  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).
- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.
- async def run(self) -> None: does these steps.
  1. Takes the attempts in scenario order.
     - A passed attempt gives a ScriptResult with status PASS and attempts 1.
     - A failed attempt is await rerunner.rerun(attempt).
     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.
     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).
  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.
  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).
  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.
  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).
  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).
  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.
- async def close(self) -> None: releases nothing and is safe after a failed initialize.

hscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.

Test helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)
- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)
- attributes restores: int and played: List[str]
- restore() raises SEVerdictRestoreFailed when restorable is False
- play(scenario) returns the next attempt listed for that scenario

Test helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)
- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])
- attribute asked: List[str]
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none

### <a id="k16"></a>K16: Update the READMEs of module/qa and model/module/qa for the verdicts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/model/module/qa/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.

**Brief:**

Update two READMEs to the shape of the readme skill (.claude/skills/readme/) and TKT-29: prose on how the code works, a Mermaid diagram, and the root README's header.

1. src/hscaffold/module/qa/README.md:
   - The status badge, the note and the tickets table now mark T8.05 as built.
   - Add a section on the deterministic verdicts. It covers:
     - the JudgeRun flow, as a Mermaid flowchart from UC-F8-04;
     - the ScriptRunner and ScriptRerunner re-run rule (3 out of 3, intermittent, flaky) and the quarantine (2 in 5);
     - the TriageTree decision tree and hard rules;
     - the TriageAgent's read-only run, its one retry and triage-failed;
     - the persona verdict and release status rules (degraded is never pass, an S1 bug means blocked);
     - the byte-identical verdicts.json.
   - Add a short Python example.
   - Add a "Proposed, not yet settled" list: qa.retries, qa.quarantine-after, the verdicts.json path, the hscaffold qa judge command not built, and fingerprints and findings files left to T8.06.
   - Update the Structure tree with verdict/ and its sub-folders, and the Related documentation list.
2. src/hscaffold/model/module/qa/README.md:
   - Add the new judge/ package: its enums, ScriptAttempt, ScriptRerun, TriageCandidate, TriageAnswer and TriageOutcome, what each holds, and its rules (a bug answer must cite a specification ID and a quote of at most 25 words).
   - Update its structure tree.

Describe only what the code does. Write in British English, with no em dash. Link the specification pages relative to each README:
- UC-F8-04: docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md
- BR-F8-02: docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md
- BR-F8-03: docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md
- E-F8-03: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md
- E-F8-04: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md
- docs/specs/03-technical/repository-layout.md

Do not draw, change or own any .graphify/ folder (TKT-29: graphs are drawn when the phase ends). The container READMEs (src/hscaffold/README.md, src/hscaffold/model/README.md, src/hscaffold/module/README.md) are not part of this task.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the judge enums, ScriptAttempt and ScriptRerun models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/judge/test_enums.py",
      "tests/model/module/qa/judge/attempt/test_attempt.py",
      "tests/model/module/qa/judge/rerun/test_rerun.py"
    ],
    "brief": "Write the tests, before the code, of the new models package hscaffold.model.module.qa.judge: its enums.py, ScriptAttempt (one play of a scenario script) and ScriptRerun (a failed script with every attempt and the re-run outcome). They hold what the judging of a run needs, as stated in UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, main flow step 2 and alternative flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md: 3 failures out of 3 is a real failure; a pass with a different business outcome is an intermittent bug; otherwise it is flaky). Placement follows docs/specs/03-technical/repository-layout.md and AGENT.md (D37, models in model/).\n\n- test_enums.py: one TestEnums class checking the members and values of FindingSource, MissionOutcome, RerunOutcome and TriageStatus (values in kebab-case).\n- test_attempt.py: TestScriptAttempt with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Parametrise the bad values per field, each asserting its own exception. Add the failed_then rule: required when passed is false, refused when passed is true.\n- test_rerun.py: TestScriptRerun with the same six tests, plus the attempts/result mismatch and the outcome/status mismatch.\n- Build ScriptResult (hscaffold.model.module.qa.verdict.result.result) as T8.01 defines it.\n- Look at tests/model/module/qa/verdict/result/test_result.py for the style. Name tests as sentences. No __init__.py in tests/.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised as SEX(\"Invalid <field>: {value!r}.\", \"Must be ...\"), two positional strings, like the existing SEScriptResultInvalidId.\n\nhscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):\n- FindingSource: AGENT = \"agent\", SCRIPT = \"script\"\n- MissionOutcome: BLOCKED = \"blocked\", FAILED = \"failed\", PARTLY = \"partly\", SUCCEEDED = \"succeeded\"\n- RerunOutcome: FLAKY = \"flaky\", INTERMITTENT = \"intermittent\", REAL_FAILURE = \"real-failure\"\n- TriageStatus: CLASSIFIED = \"classified\", TRIAGE_FAILED = \"triage-failed\"\n\nhscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.\n- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario\n- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed\n- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen\n- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence\n- @model_validator(mode=\"after\") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch\nhscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.\n\nhscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.\n- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult\n- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts\n- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome\n- @model_validator(mode=\"after\") def check_rerun(self) -> ScriptRerun:\n  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.\n  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.\nhscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.",
    "done_when": "`uv run ruff check tests/model/module/qa/judge` passes. `uv run pytest tests/model/module/qa/judge -n 2` fails only with ModuleNotFoundError for hscaffold.model.module.qa.judge.",
    "interface": "Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised as SEX(\"Invalid <field>: {value!r}.\", \"Must be ...\"), two positional strings, like the existing SEScriptResultInvalidId.\n\nhscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):\n- FindingSource: AGENT = \"agent\", SCRIPT = \"script\"\n- MissionOutcome: BLOCKED = \"blocked\", FAILED = \"failed\", PARTLY = \"partly\", SUCCEEDED = \"succeeded\"\n- RerunOutcome: FLAKY = \"flaky\", INTERMITTENT = \"intermittent\", REAL_FAILURE = \"real-failure\"\n- TriageStatus: CLASSIFIED = \"classified\", TRIAGE_FAILED = \"triage-failed\"\n\nhscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.\n- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario\n- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed\n- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen\n- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence\n- @model_validator(mode=\"after\") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch\nhscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.\n\nhscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.\n- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult\n- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts\n- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome\n- @model_validator(mode=\"after\") def check_rerun(self) -> ScriptRerun:\n  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.\n  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.\nhscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the TriageCandidate, TriageAnswer and TriageOutcome models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/judge/candidate/test_candidate.py",
      "tests/model/module/qa/judge/answer/test_answer.py",
      "tests/model/module/qa/judge/outcome/test_outcome.py"
    ],
    "brief": "Write the tests, before the code, of the three triage models of hscaffold.model.module.qa.judge:\n- TriageCandidate: a failure or an agent finding sent to triage.\n- TriageAnswer: the triage agent's answer.\n- TriageOutcome: a classified, or triage-failed, finding.\n\nThey carry the rules of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, steps 3-5 and error flows 2-4) and BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug cites at least one specification ID and quotes it in at most 25 words, otherwise it is refused. Acceptance criterion 4 of TICKET.md says a bug answer with no specification line is refused. Kinds, severities and impacts are those of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md), from hscaffold.model.module.qa.enums.\n\n- Each file holds one Test<Model> class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Parametrise the bad values per field, each asserting its own exception.\n- Add one test per cross-field rule of the model validators below, including:\n  - a bug answer with no spec-refs, no quote or no severity;\n  - a spec ref that is a code path;\n  - a quote of 26 words;\n  - an unknown spec ID when the validation context gives the known IDs. Pass the context the way tests/model/module/qa/bug/test_bug.py does for BugReport.\n- Look at tests/model/module/qa/bug/test_bug.py for the style. Name tests as sentences. No __init__.py in tests/.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT=\"agent\", SCRIPT=\"script\"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\"), TriageStatus (CLASSIFIED=\"classified\", TRIAGE_FAILED=\"triage-failed\"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised with two positional strings (\"Invalid <field>: {value!r}.\", \"Must be ...\"). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.\n\nhscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.\n- EVERY_PERSONA: ClassVar[str] = \"*\"\n- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId\n- source: FindingSource -> SETriageCandidateInvalidSource\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageCandidateInvalidPersona\n- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario\n- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs\n- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity\n- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced\n- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence\n- @model_validator(mode=\"after\") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced\nhscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.\n\nhscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate\n- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind\n- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact\n- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity\n- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote\n- @model_validator(mode=\"after\") def check_answer(self, info: ValidationInfo) -> TriageAnswer:\n  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.\n  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.\nhscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.\n\nhscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate\n- status: TriageStatus -> SETriageOutcomeInvalidStatus\n- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageOutcomeInvalidPersona\n- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity\n- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact\n- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote\n- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent\n- @model_validator(mode=\"after\") def check_outcome(self) -> TriageOutcome:\n  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch\n  - kind BUG with no severity -> SETriageOutcomeNoSeverity\n  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited\n  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact\n  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent\nhscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.",
    "done_when": "`uv run ruff check tests/model/module/qa/judge` passes. `uv run pytest tests/model/module/qa/judge/candidate tests/model/module/qa/judge/answer tests/model/module/qa/judge/outcome -n 2` fails only with ModuleNotFoundError for the judge packages.",
    "interface": "Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT=\"agent\", SCRIPT=\"script\"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\"), TriageStatus (CLASSIFIED=\"classified\", TRIAGE_FAILED=\"triage-failed\"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised with two positional strings (\"Invalid <field>: {value!r}.\", \"Must be ...\"). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.\n\nhscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.\n- EVERY_PERSONA: ClassVar[str] = \"*\"\n- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId\n- source: FindingSource -> SETriageCandidateInvalidSource\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageCandidateInvalidPersona\n- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario\n- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs\n- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity\n- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced\n- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence\n- @model_validator(mode=\"after\") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced\nhscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.\n\nhscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate\n- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind\n- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact\n- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity\n- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote\n- @model_validator(mode=\"after\") def check_answer(self, info: ValidationInfo) -> TriageAnswer:\n  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.\n  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.\nhscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.\n\nhscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate\n- status: TriageStatus -> SETriageOutcomeInvalidStatus\n- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageOutcomeInvalidPersona\n- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity\n- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact\n- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote\n- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent\n- @model_validator(mode=\"after\") def check_outcome(self) -> TriageOutcome:\n  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch\n  - kind BUG with no severity -> SETriageOutcomeNoSeverity\n  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited\n  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact\n  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent\nhscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the verdict errors, the script re-runs and the quarantine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/stand_in_runner.py",
      "tests/module/qa/verdict/exception/test_verdict_errors.py",
      "tests/module/qa/verdict/rerun/test_rerun.py",
      "tests/module/qa/verdict/quarantine/test_quarantine.py"
    ],
    "brief": "Write the tests, before the code, of these parts of hscaffold.module.qa.verdict: its error family, the abstract ScriptRunner, the ScriptRerunner and the ScriptQuarantine.\n\nThe rules come from UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md: main flow step 2, alternative flow 1, error flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md, the examples table):\n- a script that fails 3 times out of 3 on fresh restores is a real failure;\n- one that passes on a re-run with a different business outcome is intermittent;\n- one where only timing differs is flaky;\n- a script flaky twice in five runs is quarantined.\n\nThis covers acceptance criterion 5 of docs/tickets/T8.05/TICKET.md.\n\n1. stand_in_runner.py: write the ScriptedRunner stand-in below, a real subclass of ScriptRunner with no mock (unittest.mock is not used). K07's tests, written in the same wave, import it on the interface below: keep its signature exactly as pinned.\n2. test_verdict_errors.py: TestVerdictErrors checks that every error subclasses SEVerdictError and SEQaError, that EXIT_CODE is ExitCode.FAILURE, and that the package re-exports them.\n3. test_rerun.py: TestScriptRerunner covers:\n   - outcome() on labelled attempt lists;\n   - result() status, attempts, failed_then and evidence;\n   - rerun() of a first failed attempt making exactly `retries` restores and plays: 3/3 gives REAL_FAILURE with ScriptStatus.FAIL and attempts 3; fail then pass with another outcome gives INTERMITTENT; fail then pass with the same outcome gives FLAKY;\n   - retries=0;\n   - reproduce() returning None on a pass and a full rerun on a failure;\n   - SEVerdictRestoreFailed propagating.\n4. test_quarantine.py: TestScriptQuarantine parametrises the histories.\n\nRun coroutines through asyncio.run inside sync tests, with no async test (convention async-test). Name tests as sentences. No __init__.py.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums.RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\");\n- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];\n- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.\n\nScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.\n\nhscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:\n- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)\n- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess\n- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored\n- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool\n- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer\n- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX(\"<cause>.\", \"<action>.\").\n\nhscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.\n- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.\n- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.\n\nhscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner\n- RETRIES: ClassVar[int] = 2\n- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)\n- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.\n- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.\n- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.\n- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.\n\nhscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine\n- FLAKY_RUNS: ClassVar[int] = 2\n- WINDOW_RUNS: ClassVar[int] = 5\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)\n- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None\n- attributes restores: int (restores made), played: List[str] (scenarios played, in order)\n- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore\n- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order",
    "done_when": "`uv run ruff check tests/module/qa/verdict` passes. `uv run pytest tests/module/qa/verdict/exception tests/module/qa/verdict/rerun tests/module/qa/verdict/quarantine -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums.RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\");\n- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];\n- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.\n\nScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.\n\nhscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:\n- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)\n- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess\n- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored\n- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool\n- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer\n- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX(\"<cause>.\", \"<action>.\").\n\nhscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.\n- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.\n- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.\n\nhscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner\n- RETRIES: ClassVar[int] = 2\n- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)\n- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.\n- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.\n- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.\n- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.\n\nhscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine\n- FLAKY_RUNS: ClassVar[int] = 2\n- WINDOW_RUNS: ClassVar[int] = 5\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)\n- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None\n- attributes restores: int (restores made), played: List[str] (scenarios played, in order)\n- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore\n- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the triage decision tree on labelled sample failures",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/triage/tree/test_tree.py"
    ],
    "brief": "Write the tests, before the code, of TriageTree: the deterministic decision tree and hard rules that the engine applies around the triage agent's answer.\n\nSources:\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): the five ordered questions of the main flow, and error flows 3 and 4.\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): no script means usability, never a bug.\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug citing an item the manifest does not list is not yet delivered; a baseline rule is a usability issue.\n- Kinds and severities: E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).\n\nThis covers acceptance criteria 1 and 3 of docs/tickets/T8.05/TICKET.md.\n\nTestTriageTree:\n- A pytest.mark.parametrize table of labelled sample failures (candidate, answer, delivered IDs, expected kind) covering every branch below.\n- A flaky script candidate goes to test-defect with no answer: before() returns it.\n- before() returns None for a reproduced candidate and for an agent finding.\n- An agent finding with no reproducing script that the agent answers \"bug\" becomes usability-issue, never bug.\n- A bug answer citing only undelivered IDs becomes not-yet-delivered.\n- A bug from a scenario takes the scenario's severity over the agent's.\n- An intermittent candidate gives an intermittent bug.\n- failed() gives an unclassified triage-failed outcome.\n- The same inputs give equal outcomes twice.\n\nBuild TriageCandidate and TriageAnswer from their models. Name tests as sentences. No __init__.py.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or \"*\"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].\n- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.\n- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.\n\nFindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.\n\nhscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.\n  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).\n  - Any other candidate returns None, and the triage agent is asked.\n- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.\n  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.\n  2. answer.kind is TEST_DEFECT: TEST_DEFECT.\n  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.\n  4. answer.kind is AMBIGUITY: AMBIGUITY.\n  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.\n  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.\n  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.\n- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.",
    "done_when": "`uv run ruff check tests/module/qa/verdict/triage/tree` passes. `uv run pytest tests/module/qa/verdict/triage/tree -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or \"*\"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].\n- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.\n- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.\n\nFindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.\n\nhscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.\n  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).\n  - Any other candidate returns None, and the triage agent is asked.\n- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.\n  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.\n  2. answer.kind is TEST_DEFECT: TEST_DEFECT.\n  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.\n  4. answer.kind is AMBIGUITY: AMBIGUITY.\n  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.\n  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.\n  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.\n- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the triage agent and the triage step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/triage/agent/test_agent.py",
      "tests/module/qa/verdict/triage/agent/stand_in_adapter.py",
      "tests/module/qa/verdict/triage/test_triage.py"
    ],
    "brief": "Write the tests, before the code, of TriageAgent, which starts the triage agent through the AI coding tool adapter, and of TriageStep, which classifies every candidate.\n\nSources:\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 4; error flow 2 (an invalid output is retried once with the errors, then recorded as triage-failed and left unclassified, never defaulting to a bug); error flow 3 (a bug with no specification citation is refused); and \"AI involvement\" (the agent reads evidence files only and never ran the test).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n\nThis covers acceptance criterion 4 of docs/tickets/T8.05/TICKET.md. TICKET.md's assumptions say no real agent is called: use a fixed fake.\n\n1. stand_in_adapter.py: a stand-in AI tool adapter whose headless run prints a fixed structured answer. Build it on tests.engine.orchestrator.run.agent.stand_in_ai_tool.StandInAiToolAdapter, as tests/module/qa/scenario/agent/stand_in_adapter.py does. It can answer differently on its first and second runs, and it records each request.\n2. test_agent.py: TestTriageAgent checks:\n   - the request: read and search tools only, the run folder as worktree, the task id;\n   - the prompt names the candidate and its evidence;\n   - adapter_for raises SEVerdictToolMissing with no tool;\n   - answer() accepts a valid bug answer;\n   - answer() raises SEVerdictTriageInvalid for a bug answer with no spec-refs or quote, for a code path as spec ref, and for an answer naming another candidate;\n   - ask() retries once with the refusal and returns the second valid answer;\n   - ask() raises SEVerdictTriageInvalid after two refusals, with `attempts` equal to 2.\n3. test_triage.py: TestTriageStep, using a TriageAgent on the stand-in adapter, checks:\n   - a flaky script candidate is settled without asking the agent;\n   - an invalid answer twice gives a triage-failed outcome (no kind, never a bug);\n   - the outcomes come back sorted by candidate id.\n\nBuild a HarnessConfig as tests/module/qa/scenario/run/run/helpers.py does. Run coroutines through asyncio.run in sync tests. Name tests as sentences. No __init__.py.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.\n- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.\n- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.\n\nIt also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:\n- __init__(logger=None)\n- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None\n- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome\n- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None\n\nIt uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.\n\nhscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.\n- TASK_ID: ClassVar[str] = \"qa-triage\"\n- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)\n- TIMEOUT_S: ClassVar[int] = 1800\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.\n- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal\n- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.\n- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given\n- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f\"{TASK_ID}-{candidate.id}\", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)\n- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.\n- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.\n\nhscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.\n- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())\n- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.\n  - When tree.before(candidate) is not None, that is the outcome.\n  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).\n  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.\n  - Returns the outcomes sorted by candidate id.",
    "done_when": "`uv run ruff check tests/module/qa/verdict/triage` passes. `uv run pytest tests/module/qa/verdict/triage/agent tests/module/qa/verdict/triage/test_triage.py -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.\n- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.\n- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.\n\nIt also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:\n- __init__(logger=None)\n- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None\n- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome\n- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None\n\nIt uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.\n\nhscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.\n- TASK_ID: ClassVar[str] = \"qa-triage\"\n- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)\n- TIMEOUT_S: ClassVar[int] = 1800\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.\n- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal\n- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.\n- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given\n- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f\"{TASK_ID}-{candidate.id}\", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)\n- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.\n- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.\n\nhscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.\n- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())\n- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.\n  - When tree.before(candidate) is not None, that is the outcome.\n  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).\n  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.\n  - Returns the outcomes sorted by candidate id.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the persona verdict, release status and tally rules and of the verdict store",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/rule/persona/test_persona.py",
      "tests/module/qa/verdict/rule/release/test_release.py",
      "tests/module/qa/verdict/rule/tally/test_tally.py",
      "tests/module/qa/verdict/store/test_store.py"
    ],
    "brief": "Write the tests, before the code, of the verdict rules of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, the rules table) and of the store of verdicts.json.\n\nSources:\n- E-F8-03: the rules table, and \"Where it is stored\".\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): steps 6 and 7, alternative flows 3 and 4, error flow 5.\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): the same inputs give the same verdicts.\n- The repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md.\n\nThis covers acceptance criteria 2, 6 and 7 of docs/tickets/T8.05/TICKET.md.\n\n1. test_persona.py: TestPersonaVerdictRule covers:\n   - not-applicable with no delivered item, even with no mission;\n   - SEVerdictInputMissing for a missing mission;\n   - not-usable for a failed or blocked mission, or for an S1 bug on a delivered item of the persona (or of \"*\");\n   - an S1 bug on another persona's item leaves this persona usable;\n   - usable-with-workarounds for workaround friction, an S2 bug or a partly mission;\n   - usable otherwise.\n2. test_release.py: TestReleaseStatusRule covers:\n   - aborted;\n   - blocked by an open S1 bug, or by a not-usable persona;\n   - pass-with-findings;\n   - a degraded run that would pass is pass-with-findings, never pass;\n   - pass.\n3. test_tally.py: TestVerdictTally covers counts by kind and rating, triage-failed left out, and \"unrated\" for the other kinds. Coverage counts only accepted scenarios on delivered items. The counts and the RunVerdict built from them must be accepted by RunVerdict.\n4. test_store.py: TestVerdictStore covers:\n   - dump() is sorted-key UTF-8 JSON with LF and a final newline;\n   - write() writes verdicts.json and returns its path;\n   - two writes of the same verdict give identical bytes, and the file is left untouched (its mtime does not change);\n   - an unwritable folder raises SEVerdictUnwritable.\n\nBuild QaPersona, ReleaseManifest, QaScenario and RunVerdict from their T8.01 models, like the model tests in tests/model/module/qa/. Name tests as sentences. No __init__.py.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "done_when": "`uv run ruff check tests/module/qa/verdict/rule tests/module/qa/verdict/store` passes. `uv run pytest tests/module/qa/verdict/rule tests/module/qa/verdict/store -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict or hscaffold.model.module.qa.judge.",
    "interface": "Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the JudgeRun job and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/run/stand_in_agent.py",
      "tests/module/qa/verdict/run/run/conftest.py",
      "tests/module/qa/verdict/run/run/helpers.py",
      "tests/module/qa/verdict/run/run/test_judging.py",
      "tests/module/qa/verdict/run/run/test_determinism.py",
      "tests/module/qa/verdict/run/run/test_abort.py",
      "tests/module/qa/verdict/run/factory/test_factory.py"
    ],
    "brief": "Write the tests, before the code, of JudgeRun, the AsyncRunnable that judges one recorded run from end to end, and of JudgeRunFactory.\n\nSources:\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): main flow 1-7, alternative flows 1, 3 and 4, error flows 1, 2 and 5.\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md).\n- The repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md.\n\nTogether they check acceptance criteria 2, 3, 5, 6 and 7 of docs/tickets/T8.05/TICKET.md from end to end.\n\nUse ScriptedRunner of tests/module/qa/verdict/stand_in_runner.py: another task of the same wave (K03) writes it, so it may not be in your worktree. Import it as `from tests.module.qa.verdict.stand_in_runner import ScriptedRunner` and use it only through the interface pinned below; do not create or change that file. Write CannedTriageAgent in tests/module/qa/verdict/run/stand_in_agent.py.\n\n1. helpers.py and conftest.py: a RunRecord, personas, a manifest, scenarios, attempts and a HarnessConfig, in the style of tests/module/qa/scenario/run/run/helpers.py.\n2. test_judging.py:\n   - a script failing 3/3 is re-run twice, sent to triage and becomes a bug, so an S1 bug gives a blocked release and a not-usable persona;\n   - an agent finding with no scenario is a usability-issue and never a bug;\n   - a flaky script is a test defect, with no agent asked;\n   - a quarantined script creates no finding but keeps its script result;\n   - a degraded record is never pass;\n   - a persona with no delivered item is not-applicable;\n   - provisional lists the personas that are not approved;\n   - verdicts.json is written in the folder.\n3. test_determinism.py: two runs on the same inputs, in two folders, write byte-identical verdicts.json and equal RunVerdicts.\n4. test_abort.py:\n   - a runner that cannot restore gives release-status aborted and persona_verdicts {}, and the inputs are unchanged;\n   - an aborted-env record gives aborted with no re-run;\n   - a missing mission for an applicable persona raises SEVerdictInputMissing and writes no file;\n   - an attempt of an unknown scenario raises SEVerdictInputMissing in initialize.\n5. test_factory.py: TestJudgeRunFactory checks that create() returns a JudgeRun holding the inputs.\n\nRun the job with asyncio.run(run.execute()) in sync tests. Name tests as sentences. One Test<Subject> class per file. No __init__.py.\n\nThe code does not exist yet: the tests must fail only because the modules are missing.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.\n- ScriptRerun (rerun.rerun): result, attempts, outcome.\n- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.\n- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.\n- TriageOutcome (outcome.outcome).\n\nThe T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.\n\nModule classes:\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);\n- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;\n- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;\n- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;\n- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];\n- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);\n- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);\n- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);\n- VerdictStore (store.store): FILE_NAME = \"verdicts.json\", write(folder, verdict) -> Path.\n\nErrors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.\n\nhscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.\n- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n  - attempts: the first attempt of each scenario, as played by the run.\n  - findings: the persona agents' findings, with source AGENT.\n  - missions: the mission outcome by persona id.\n  - workarounds: the persona ids with workaround friction.\n  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.\n  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).\n- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.\n- async def run(self) -> None: does these steps.\n  1. Takes the attempts in scenario order.\n     - A passed attempt gives a ScriptResult with status PASS and attempts 1.\n     - A failed attempt is await rerunner.rerun(attempt).\n     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.\n     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).\n  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.\n  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).\n  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.\n  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).\n  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).\n  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.\n- async def close(self) -> None: releases nothing and is safe after a failed initialize.\n\nhscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)\n- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)\n- attributes restores: int and played: List[str]\n- restore() raises SEVerdictRestoreFailed when restorable is False\n- play(scenario) returns the next attempt listed for that scenario\n\nTest helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)\n- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])\n- attribute asked: List[str]\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none",
    "done_when": "`uv run ruff check tests/module/qa/verdict/run` passes. `uv run pytest tests/module/qa/verdict/run -n 2` fails only with ModuleNotFoundError for hscaffold.module.qa.verdict, hscaffold.model.module.qa.judge or tests.module.qa.verdict.stand_in_runner.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.\n- ScriptRerun (rerun.rerun): result, attempts, outcome.\n- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.\n- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.\n- TriageOutcome (outcome.outcome).\n\nThe T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.\n\nModule classes:\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);\n- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;\n- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;\n- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;\n- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];\n- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);\n- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);\n- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);\n- VerdictStore (store.store): FILE_NAME = \"verdicts.json\", write(folder, verdict) -> Path.\n\nErrors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.\n\nhscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.\n- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n  - attempts: the first attempt of each scenario, as played by the run.\n  - findings: the persona agents' findings, with source AGENT.\n  - missions: the mission outcome by persona id.\n  - workarounds: the persona ids with workaround friction.\n  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.\n  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).\n- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.\n- async def run(self) -> None: does these steps.\n  1. Takes the attempts in scenario order.\n     - A passed attempt gives a ScriptResult with status PASS and attempts 1.\n     - A failed attempt is await rerunner.rerun(attempt).\n     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.\n     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).\n  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.\n  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).\n  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.\n  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).\n  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).\n  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.\n- async def close(self) -> None: releases nothing and is safe after a failed initialize.\n\nhscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)\n- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)\n- attributes restores: int and played: List[str]\n- restore() raises SEVerdictRestoreFailed when restorable is False\n- play(scenario) returns the next attempt listed for that scenario\n\nTest helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)\n- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])\n- attribute asked: List[str]\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Judge enums, ScriptAttempt and ScriptRerun models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/qa/judge/__init__.py",
      "src/hscaffold/model/module/qa/judge/enums.py",
      "src/hscaffold/model/module/qa/judge/attempt/__init__.py",
      "src/hscaffold/model/module/qa/judge/attempt/attempt.py",
      "src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py",
      "src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py",
      "src/hscaffold/model/module/qa/judge/rerun/__init__.py",
      "src/hscaffold/model/module/qa/judge/rerun/rerun.py",
      "src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py",
      "src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py"
    ],
    "brief": "Create the models package hscaffold.model.module.qa.judge: its enums.py, ScriptAttempt and ScriptRerun, with their grouped exceptions. These are the data holders of the script re-runs of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, step 2 and alternative flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md).\n\nPlacement follows docs/specs/03-technical/repository-layout.md and AGENT.md:\n- D37: Pydantic, importing only hscaffold.model and hscaffold.core.exception, no logging, no @classmethod;\n- D38: kebab-case values;\n- exceptions grouped in <model>_exceptions.py, base first, with a sorted __all__ in exception/__init__.py;\n- one class per file and Google docstrings.\n\nWrite them like ScriptResult in src/hscaffold/model/module/qa/verdict/result/result.py, and reuse the QaModel helpers. Make the K01 tests pass without changing them. If a test contradicts the interface, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised as SEX(\"Invalid <field>: {value!r}.\", \"Must be ...\"), two positional strings, like the existing SEScriptResultInvalidId.\n\nhscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):\n- FindingSource: AGENT = \"agent\", SCRIPT = \"script\"\n- MissionOutcome: BLOCKED = \"blocked\", FAILED = \"failed\", PARTLY = \"partly\", SUCCEEDED = \"succeeded\"\n- RerunOutcome: FLAKY = \"flaky\", INTERMITTENT = \"intermittent\", REAL_FAILURE = \"real-failure\"\n- TriageStatus: CLASSIFIED = \"classified\", TRIAGE_FAILED = \"triage-failed\"\n\nhscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.\n- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario\n- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed\n- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen\n- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence\n- @model_validator(mode=\"after\") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch\nhscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.\n\nhscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.\n- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult\n- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts\n- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome\n- @model_validator(mode=\"after\") def check_rerun(self) -> ScriptRerun:\n  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.\n  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.\nhscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.",
    "done_when": "`uv run pytest tests/model/module/qa/judge/test_enums.py tests/model/module/qa/judge/attempt tests/model/module/qa/judge/rerun -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/qa/judge` and `uv run mypy src/hscaffold/model/module/qa/judge` report nothing.",
    "interface": "Package hscaffold.model.module.qa.judge (src/hscaffold/model/module/qa/judge/). Every model subclasses QaModel (hscaffold.model.module.qa.model.QaModel: extra forbid, kebab-case aliases, helpers _text, _matching, _texts, _spec_ids, _path, _link, _count, _member, _unknown_ids, constants NAME_PATTERN, SLUG_PATTERN, PATH_SEPARATOR). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised as SEX(\"Invalid <field>: {value!r}.\", \"Must be ...\"), two positional strings, like the existing SEScriptResultInvalidId.\n\nhscaffold.model.module.qa.judge.enums (@unique StrEnum, sorted by name):\n- FindingSource: AGENT = \"agent\", SCRIPT = \"script\"\n- MissionOutcome: BLOCKED = \"blocked\", FAILED = \"failed\", PARTLY = \"partly\", SUCCEEDED = \"succeeded\"\n- RerunOutcome: FLAKY = \"flaky\", INTERMITTENT = \"intermittent\", REAL_FAILURE = \"real-failure\"\n- TriageStatus: CLASSIFIED = \"classified\", TRIAGE_FAILED = \"triage-failed\"\n\nhscaffold.model.module.qa.judge.attempt.attempt: class ScriptAttempt(QaModel), one play of the script of one scenario.\n- scenario: str (required; matches NAME_PATTERN, stripped) -> SEScriptAttemptInvalidScenario\n- passed: bool (required; a bool only) -> SEScriptAttemptInvalidPassed\n- failed_then: Optional[int] = None (an int of at least 0; bool refused; None stays None) -> SEScriptAttemptInvalidFailedThen\n- outcome: str (required; a non-empty stripped string: the business outcome the script observed, compared between attempts) -> SEScriptAttemptInvalidOutcome\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SEScriptAttemptInvalidEvidence\n- @model_validator(mode=\"after\") def check_failed_then(self) -> ScriptAttempt: failed_then is required when passed is False and refused when passed is True -> SEScriptAttemptFailedThenMismatch\nhscaffold.model.module.qa.judge.attempt.exception re-exports, in a sorted __all__, the classes of attempt/exception/script_attempt_exceptions.py: SEInvalidScriptAttemptException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then SEScriptAttemptFailedThenMismatch, SEScriptAttemptInvalidEvidence, SEScriptAttemptInvalidFailedThen, SEScriptAttemptInvalidOutcome, SEScriptAttemptInvalidPassed, SEScriptAttemptInvalidScenario, each subclassing SEInvalidScriptAttemptException.\n\nhscaffold.model.module.qa.judge.rerun.rerun: class ScriptRerun(QaModel), a failed script and every attempt made of it.\n- result: ScriptResult (hscaffold.model.module.qa.verdict.result.result.ScriptResult, an instance or a mapping) -> SEScriptRerunInvalidResult\n- attempts: List[ScriptAttempt] (at least one; instances or mappings) -> SEScriptRerunInvalidAttempts\n- outcome: RerunOutcome (a member or its value) -> SEScriptRerunInvalidOutcome\n- @model_validator(mode=\"after\") def check_rerun(self) -> ScriptRerun:\n  - len(attempts) must equal result.attempts, and every attempt.scenario must equal result.id, else SEScriptRerunAttemptsMismatch.\n  - The outcome is REAL_FAILURE exactly when no attempt passed. REAL_FAILURE needs result.status ScriptStatus.FAIL, and FLAKY or INTERMITTENT need ScriptStatus.FLAKY (ScriptStatus from hscaffold.model.module.qa.verdict.enums). Else SEScriptRerunOutcomeMismatch.\nhscaffold.model.module.qa.judge.rerun.exception re-exports, in a sorted __all__, the classes of rerun/exception/script_rerun_exceptions.py: SEInvalidScriptRerunException(SEInvalidModelException) first, then SEScriptRerunAttemptsMismatch, SEScriptRerunInvalidAttempts, SEScriptRerunInvalidOutcome, SEScriptRerunInvalidResult, SEScriptRerunOutcomeMismatch, each subclassing SEInvalidScriptRerunException.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "TriageCandidate, TriageAnswer and TriageOutcome models",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/qa/judge/candidate/__init__.py",
      "src/hscaffold/model/module/qa/judge/candidate/candidate.py",
      "src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py",
      "src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py",
      "src/hscaffold/model/module/qa/judge/answer/__init__.py",
      "src/hscaffold/model/module/qa/judge/answer/answer.py",
      "src/hscaffold/model/module/qa/judge/answer/exception/__init__.py",
      "src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py",
      "src/hscaffold/model/module/qa/judge/outcome/__init__.py",
      "src/hscaffold/model/module/qa/judge/outcome/outcome.py",
      "src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py",
      "src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py"
    ],
    "brief": "Create the three triage models of hscaffold.model.module.qa.judge, with their grouped exceptions:\n- TriageCandidate: a failure or agent finding sent to triage.\n- TriageAnswer: the triage agent's answer.\n- TriageOutcome: a classified or triage-failed finding.\n\nThey carry the rules of UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, steps 3-5 and error flows 2-4) and BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): a bug cites a specification ID and quotes it in at most 25 words, or it is refused. Kinds, severities and impacts are those of E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).\n\nWrite them like BugReport in src/hscaffold/model/module/qa/bug/bug.py, which already has the quote, spec-ID and known-ID checks: reuse QaModel._spec_ids and _unknown_ids. Placement follows docs/specs/03-technical/repository-layout.md and AGENT.md (D37, D38, grouped exceptions, sorted __all__, Google docstrings, no logging). The enums come from K08's hscaffold.model.module.qa.judge.enums.\n\nMake the K02 tests pass without changing them. If a test contradicts the interface, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT=\"agent\", SCRIPT=\"script\"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\"), TriageStatus (CLASSIFIED=\"classified\", TRIAGE_FAILED=\"triage-failed\"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised with two positional strings (\"Invalid <field>: {value!r}.\", \"Must be ...\"). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.\n\nhscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.\n- EVERY_PERSONA: ClassVar[str] = \"*\"\n- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId\n- source: FindingSource -> SETriageCandidateInvalidSource\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageCandidateInvalidPersona\n- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario\n- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs\n- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity\n- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced\n- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence\n- @model_validator(mode=\"after\") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced\nhscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.\n\nhscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate\n- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind\n- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact\n- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity\n- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote\n- @model_validator(mode=\"after\") def check_answer(self, info: ValidationInfo) -> TriageAnswer:\n  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.\n  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.\nhscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.\n\nhscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate\n- status: TriageStatus -> SETriageOutcomeInvalidStatus\n- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageOutcomeInvalidPersona\n- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity\n- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact\n- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote\n- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent\n- @model_validator(mode=\"after\") def check_outcome(self) -> TriageOutcome:\n  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch\n  - kind BUG with no severity -> SETriageOutcomeNoSeverity\n  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited\n  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact\n  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent\nhscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.",
    "done_when": "`uv run pytest tests/model/module/qa/judge -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/qa/judge` and `uv run mypy src/hscaffold/model/module/qa/judge` report nothing.",
    "interface": "Built on hscaffold.model.module.qa.judge.enums (@unique StrEnum): FindingSource (AGENT=\"agent\", SCRIPT=\"script\"), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\"), TriageStatus (CLASSIFIED=\"classified\", TRIAGE_FAILED=\"triage-failed\"). Also on hscaffold.model.module.qa.enums (FindingKind, Impact, Severity) and QaModel (hscaffold.model.module.qa.model). Every field has a validate_<field> validator (mode=\"before\") raising its own exception. Every exception is raised with two positional strings (\"Invalid <field>: {value!r}.\", \"Must be ...\"). Each exception package re-exports its file's classes in a sorted __all__. Each base subclasses SEInvalidModelException (hscaffold.core.exception) and every other exception subclasses its base.\n\nhscaffold.model.module.qa.judge.candidate.candidate: class TriageCandidate(QaModel), one script failure or agent finding sent to triage.\n- EVERY_PERSONA: ClassVar[str] = \"*\"\n- id: str (NAME_PATTERN) -> SETriageCandidateInvalidId\n- source: FindingSource -> SETriageCandidateInvalidSource\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageCandidateInvalidPersona\n- scenario: Optional[str] = None (NAME_PATTERN; the scenario whose script reproduces it) -> SETriageCandidateInvalidScenario\n- spec_refs: List[str] = [] (specification IDs, as _spec_ids(value, 0); None becomes []) -> SETriageCandidateInvalidSpecRefs\n- severity: Optional[Severity] = None (the severity-if-failed of the scenario) -> SETriageCandidateInvalidSeverity\n- reproduced: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidReproduced\n- intermittent: bool = False (bool only; None becomes False) -> SETriageCandidateInvalidIntermittent\n- evidence: List[str] = [] (relative paths with /; None becomes []) -> SETriageCandidateInvalidEvidence\n- @model_validator(mode=\"after\") def check_candidate(self) -> TriageCandidate: reproduced with no scenario -> SETriageCandidateNoScenario; intermittent when not reproduced -> SETriageCandidateNotReproduced\nhscaffold.model.module.qa.judge.candidate.exception (file candidate/exception/triage_candidate_exceptions.py): SEInvalidTriageCandidateException first, then SETriageCandidateInvalidEvidence, SETriageCandidateInvalidId, SETriageCandidateInvalidIntermittent, SETriageCandidateInvalidPersona, SETriageCandidateInvalidReproduced, SETriageCandidateInvalidScenario, SETriageCandidateInvalidSeverity, SETriageCandidateInvalidSource, SETriageCandidateInvalidSpecRefs, SETriageCandidateNoScenario, SETriageCandidateNotReproduced.\n\nhscaffold.model.module.qa.judge.answer.answer: class TriageAnswer(QaModel), the triage agent's answer for one candidate.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageAnswerInvalidCandidate\n- kind: FindingKind (member or value) -> SETriageAnswerInvalidKind\n- impact: Impact (required for every kind) -> SETriageAnswerInvalidImpact\n- severity: Optional[Severity] = None -> SETriageAnswerInvalidSeverity\n- spec_refs: List[str] = [] (specification IDs without duplicate, as _spec_ids(value, 0); a file path or code reference is no ID and is refused; None becomes []) -> SETriageAnswerInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageAnswerInvalidQuote\n- @model_validator(mode=\"after\") def check_answer(self, info: ValidationInfo) -> TriageAnswer:\n  - For kind BUG: no severity -> SETriageAnswerNoSeverity, empty spec_refs -> SETriageAnswerNoSpecRefs, no quote -> SETriageAnswerNoQuote.\n  - For any kind: a spec ref the validation context does not know (QaModel._unknown_ids(spec_refs, info)) -> SETriageAnswerUnknownSpecRef.\nhscaffold.model.module.qa.judge.answer.exception (file answer/exception/triage_answer_exceptions.py): SEInvalidTriageAnswerException first, then SETriageAnswerInvalidCandidate, SETriageAnswerInvalidImpact, SETriageAnswerInvalidKind, SETriageAnswerInvalidQuote, SETriageAnswerInvalidSeverity, SETriageAnswerInvalidSpecRefs, SETriageAnswerNoQuote, SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs, SETriageAnswerUnknownSpecRef.\n\nhscaffold.model.module.qa.judge.outcome.outcome: class TriageOutcome(QaModel), one classified or unclassified finding.\n- QUOTE_WORDS_MAX: ClassVar[int] = 25\n- candidate: str (NAME_PATTERN) -> SETriageOutcomeInvalidCandidate\n- status: TriageStatus -> SETriageOutcomeInvalidStatus\n- kind: Optional[FindingKind] = None -> SETriageOutcomeInvalidKind\n- persona: str (SLUG_PATTERN or \"*\") -> SETriageOutcomeInvalidPersona\n- severity: Optional[Severity] = None -> SETriageOutcomeInvalidSeverity\n- impact: Optional[Impact] = None -> SETriageOutcomeInvalidImpact\n- spec_refs: List[str] = [] (specification IDs; None becomes []) -> SETriageOutcomeInvalidSpecRefs\n- quote: Optional[str] = None (non-empty, at most QUOTE_WORDS_MAX words) -> SETriageOutcomeInvalidQuote\n- intermittent: bool = False (bool only; None becomes False) -> SETriageOutcomeInvalidIntermittent\n- @model_validator(mode=\"after\") def check_outcome(self) -> TriageOutcome:\n  - CLASSIFIED with kind None, or TRIAGE_FAILED with a kind -> SETriageOutcomeKindMismatch\n  - kind BUG with no severity -> SETriageOutcomeNoSeverity\n  - kind BUG with no spec_refs or no quote -> SETriageOutcomeBugUncited\n  - kind USABILITY_ISSUE with no impact -> SETriageOutcomeNoImpact\n  - intermittent True on any kind but BUG -> SETriageOutcomeInvalidIntermittent\nhscaffold.model.module.qa.judge.outcome.exception (file outcome/exception/triage_outcome_exceptions.py): SEInvalidTriageOutcomeException first, then SETriageOutcomeBugUncited, SETriageOutcomeInvalidCandidate, SETriageOutcomeInvalidImpact, SETriageOutcomeInvalidIntermittent, SETriageOutcomeInvalidKind, SETriageOutcomeInvalidPersona, SETriageOutcomeInvalidQuote, SETriageOutcomeInvalidSeverity, SETriageOutcomeInvalidSpecRefs, SETriageOutcomeInvalidStatus, SETriageOutcomeKindMismatch, SETriageOutcomeNoImpact, SETriageOutcomeNoSeverity.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Verdict errors, the abstract ScriptRunner, the ScriptRerunner and the quarantine",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/__init__.py",
      "src/hscaffold/module/qa/verdict/exception/__init__.py",
      "src/hscaffold/module/qa/verdict/exception/verdict_errors.py",
      "src/hscaffold/module/qa/verdict/runner/__init__.py",
      "src/hscaffold/module/qa/verdict/runner/runner.py",
      "src/hscaffold/module/qa/verdict/rerun/__init__.py",
      "src/hscaffold/module/qa/verdict/rerun/rerun.py",
      "src/hscaffold/module/qa/verdict/quarantine/__init__.py",
      "src/hscaffold/module/qa/verdict/quarantine/quarantine.py"
    ],
    "brief": "Create the package hscaffold.module.qa.verdict with these parts:\n- its error family (exception/verdict_errors.py);\n- the abstract ScriptRunner, which restores the test environment and plays one scenario script;\n- the ScriptRerunner, which applies the re-run rule;\n- the ScriptQuarantine.\n\nThe rules come from UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md: step 2, alternative flow 1, error flow 1) and BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md: 3 failures out of 3 is a real failure, a different business outcome is an intermittent bug, otherwise flaky, and a script flaky twice in five runs is quarantined). The module sits in module/qa/verdict/ as docs/specs/03-technical/repository-layout.md places the QA module, and uses only engine, extension, core and model (D54).\n\nRules to follow:\n- qa.retries and qa.quarantine-after are Proposed and not read from harness.yaml: use the ClassVars, and retries can be passed to the constructor.\n- AGENT.md applies:\n  - a logger stored by each class, never passed on;\n  - DEBUG, INFO and WARNING where they apply, and ERROR just before each raise;\n  - no `run` method (ScriptRunner plays, it is no Runnable) and no process started;\n  - async methods after the sync ones;\n  - Google docstrings and British English.\n- Errors follow src/hscaffold/module/qa/scenario/exception/scenario_errors.py.\n\nMake the K03 tests pass without changing them.\n\nNote: the last path of `files` is src/hscaffold/module/qa/verdict/quarantine/quarantine.py.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums.RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\");\n- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];\n- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.\n\nScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.\n\nhscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:\n- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)\n- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess\n- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored\n- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool\n- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer\n- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX(\"<cause>.\", \"<action>.\").\n\nhscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.\n- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.\n- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.\n\nhscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner\n- RETRIES: ClassVar[int] = 2\n- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)\n- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.\n- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.\n- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.\n- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.\n\nhscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine\n- FLAKY_RUNS: ClassVar[int] = 2\n- WINDOW_RUNS: ClassVar[int] = 5\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)\n- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None\n- attributes restores: int (restores made), played: List[str] (scenarios played, in order)\n- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore\n- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order",
    "done_when": "`uv run pytest tests/module/qa/verdict/exception tests/module/qa/verdict/rerun tests/module/qa/verdict/quarantine -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums.RerunOutcome (FLAKY=\"flaky\", INTERMITTENT=\"intermittent\", REAL_FAILURE=\"real-failure\");\n- attempt.attempt.ScriptAttempt(QaModel) with fields scenario: str, passed: bool, failed_then: Optional[int] = None (required when passed is False, refused when True), outcome: str, evidence: List[str] = [];\n- rerun.rerun.ScriptRerun(QaModel) with fields result: ScriptResult, attempts: List[ScriptAttempt], outcome: RerunOutcome. len(attempts) == result.attempts, REAL_FAILURE exactly when no attempt passed and then status FAIL, otherwise status FLAKY.\n\nScriptResult is hscaffold.model.module.qa.verdict.result.result.ScriptResult (id, status: ScriptStatus, attempts, failed_then, evidence), and ScriptStatus (PASS, FAIL, FLAKY) is from hscaffold.model.module.qa.verdict.enums.\n\nhscaffold.module.qa.verdict.exception re-exports, in a sorted __all__, the classes of src/hscaffold/module/qa/verdict/exception/verdict_errors.py:\n- class SEVerdictError(SEQaError) (SEQaError from hscaffold.module.qa.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums)\n- class SEVerdictInputMissing(SEVerdictError): a verdict rule input is missing, and the engine does not guess\n- class SEVerdictRestoreFailed(SEVerdictError): the test environment cannot be restored\n- class SEVerdictToolMissing(SEVerdictError): no adapter was given and harness.yaml lists no AI tool\n- class SEVerdictTriageInvalid(SEVerdictError): the triage agent gave no valid answer\n- class SEVerdictUnwritable(SEVerdictError): verdicts.json cannot be written\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is raised as SEVerdictX(\"<cause>.\", \"<action>.\").\n\nhscaffold.module.qa.verdict.runner.runner: class ScriptRunner(ABC), plays the script of one scenario on the test environment.\n- @abstractmethod async def restore(self) -> None: restores the starting state. Raises SEVerdictRestoreFailed when it cannot.\n- @abstractmethod async def play(self, scenario: str) -> ScriptAttempt: plays the script of the scenario once.\n\nhscaffold.module.qa.verdict.rerun.rerun: class ScriptRerunner\n- RETRIES: ClassVar[int] = 2\n- def __init__(self, runner: ScriptRunner, retries: Optional[int] = None, logger: Optional[Logger] = None) -> None (retries None becomes RETRIES; attributes runner, retries, logger)\n- def outcome(self, attempts: Sequence[ScriptAttempt]) -> RerunOutcome: no attempt passed -> REAL_FAILURE; else more than one distinct `outcome` value among the attempts -> INTERMITTENT; else FLAKY.\n- def result(self, attempts: Sequence[ScriptAttempt]) -> ScriptResult: id is attempts[0].scenario and attempts is len(attempts). The status is FAIL when none passed (failed_then of the last attempt), FLAKY when some passed and some failed, and PASS when all passed (failed_then None). evidence is the sorted union of the attempts' evidence.\n- async def rerun(self, first: ScriptAttempt) -> ScriptRerun: `first` is a failed attempt. Then, `retries` times, it awaits runner.restore() and runner.play(first.scenario). It returns ScriptRerun(result=self.result(all), attempts=[first, *replays], outcome=self.outcome(all)). SEVerdictRestoreFailed from the runner propagates.\n- async def reproduce(self, scenario: str) -> Optional[ScriptRerun]: awaits runner.restore() and runner.play(scenario) once. A pass returns None (not reproduced). A failure returns await self.rerun(that attempt), so 1 + retries attempts.\n\nhscaffold.module.qa.verdict.quarantine.quarantine: class ScriptQuarantine\n- FLAKY_RUNS: ClassVar[int] = 2\n- WINDOW_RUNS: ClassVar[int] = 5\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def quarantined(self, history: Sequence[bool]) -> bool: history is oldest first, where True means the script was flaky in that run. True when the last WINDOW_RUNS entries hold at least FLAKY_RUNS True.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py: class ScriptedRunner(ScriptRunner)\n- def __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True) -> None\n- attributes restores: int (restores made), played: List[str] (scenarios played, in order)\n- async def restore(self) -> None: raises SEVerdictRestoreFailed when restorable is False, else counts the restore\n- async def play(self, scenario: str) -> ScriptAttempt: returns the next attempt listed for the scenario, in order",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "TriageTree: the deterministic decision tree and hard rules",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/triage/__init__.py",
      "src/hscaffold/module/qa/verdict/triage/tree/__init__.py",
      "src/hscaffold/module/qa/verdict/triage/tree/tree.py"
    ],
    "brief": "Create TriageTree. It is the decision tree that UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) gives in its five ordered questions, and it applies the hard rules to the triage agent's answer (error flows 3 and 4).\n\nThe rules it follows:\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): an agent finding no script reproduces is a usability issue, never a bug; a flaky script with the same outcome on every attempt is a test defect.\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md): an item the manifest does not list is not yet delivered.\n- The kinds come from E-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).\n\nThe class is pure and deterministic, and asks no agent. Branch with match/case on FindingKind where it reads well. Log at DEBUG the decision taken for each candidate (its id and kind, never a quote). Follow AGENT.md: logger stored, Google docstrings, no module-level code. The module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).\n\nMake the K04 tests pass without changing them.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or \"*\"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].\n- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.\n- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.\n\nFindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.\n\nhscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.\n  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).\n  - Any other candidate returns None, and the triage agent is asked.\n- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.\n  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.\n  2. answer.kind is TEST_DEFECT: TEST_DEFECT.\n  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.\n  4. answer.kind is AMBIGUITY: AMBIGUITY.\n  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.\n  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.\n  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.\n- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.",
    "done_when": "`uv run pytest tests/module/qa/verdict/triage/tree -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/triage` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT) and TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- candidate.candidate.TriageCandidate: id: str, source: FindingSource, persona: str (slug or \"*\"), scenario: Optional[str] = None, spec_refs: List[str] = [], severity: Optional[Severity] = None, reproduced: bool = False (needs a scenario), intermittent: bool = False (needs reproduced), evidence: List[str] = [].\n- answer.answer.TriageAnswer: candidate: str, kind: FindingKind, impact: Impact (required), severity: Optional[Severity] = None, spec_refs: List[str] = [], quote: Optional[str] = None. A BUG needs severity, spec_refs and quote.\n- outcome.outcome.TriageOutcome: candidate: str, status: TriageStatus, kind: Optional[FindingKind] = None, persona: str, severity: Optional[Severity] = None, impact: Optional[Impact] = None, spec_refs: List[str] = [], quote: Optional[str] = None, intermittent: bool = False. A BUG needs severity, spec_refs and quote; USABILITY_ISSUE needs impact; intermittent only on BUG.\n\nFindingKind, Impact and Severity are from hscaffold.model.module.qa.enums.\n\nhscaffold.module.qa.verdict.triage.tree.tree: class TriageTree, the deterministic decision tree of UC-F8-04 and the hard rules applied to the triage answer.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def before(self, candidate: TriageCandidate) -> Optional[TriageOutcome]: settles a candidate without the triage agent.\n  - A SCRIPT candidate that is not reproduced (flaky: its business outcome was the same on every attempt) returns TriageOutcome(candidate=candidate.id, status=CLASSIFIED, kind=TEST_DEFECT, persona=candidate.persona, spec_refs=candidate.spec_refs).\n  - Any other candidate returns None, and the triage agent is asked.\n- def apply(self, candidate: TriageCandidate, answer: TriageAnswer, delivered: Sequence[str]) -> TriageOutcome: applies these rules in order, and the first that matches decides.\n  1. The candidate is not reproduced (an agent finding no script reproduced): USABILITY_ISSUE, never a bug.\n  2. answer.kind is TEST_DEFECT: TEST_DEFECT.\n  3. answer.kind is NOT_YET_DELIVERED, or is BUG or AMBIGUITY and the cited IDs (answer.spec_refs, else candidate.spec_refs) are not empty and none is in `delivered`: NOT_YET_DELIVERED.\n  4. answer.kind is AMBIGUITY: AMBIGUITY.\n  5. answer.kind is USABILITY_ISSUE: USABILITY_ISSUE.\n  6. answer.kind is BUG: BUG, with severity candidate.severity when set and else answer.severity, and intermittent=candidate.intermittent.\n  Every outcome has candidate=candidate.id, status=CLASSIFIED, persona=candidate.persona, impact=answer.impact, and spec_refs and quote from the answer. severity is set only on BUG, and intermittent is False on every kind but BUG.\n- def failed(self, candidate: TriageCandidate) -> TriageOutcome: TriageOutcome(candidate=candidate.id, status=TRIAGE_FAILED, kind=None, persona=candidate.persona). It is unclassified and never a bug.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Persona verdict, release status and tally rules",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/rule/__init__.py",
      "src/hscaffold/module/qa/verdict/rule/persona/__init__.py",
      "src/hscaffold/module/qa/verdict/rule/persona/persona.py",
      "src/hscaffold/module/qa/verdict/rule/release/__init__.py",
      "src/hscaffold/module/qa/verdict/rule/release/release.py",
      "src/hscaffold/module/qa/verdict/rule/tally/__init__.py",
      "src/hscaffold/module/qa/verdict/rule/tally/tally.py"
    ],
    "brief": "Create PersonaVerdictRule, ReleaseStatusRule and VerdictTally. They compute the per-persona verdicts, the release status, the counts and the coverage by the rules of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, rules table).\n\nThe rules they follow:\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 6; alternative flow 3 (a degraded run is never pass); alternative flow 4 (no delivered item gives not-applicable); error flow 5 (a missing input is reported, never guessed).\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): the same inputs give the same verdicts.\n\nPure, deterministic code: iterate in sorted order, and use match/case on the enums. What it produces must be accepted by the T8.01 RunVerdict and VerdictModel validators (src/hscaffold/model/module/qa/verdict/model.py and verdict.py). Log the decision at DEBUG, and ERROR before raising SEVerdictInputMissing. Follow AGENT.md: logger stored, Google docstrings. The module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).\n\nMake the K06 rule tests pass without changing them.\n\nInterface (the tests and the code meet on it): Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "done_when": "`uv run pytest tests/module/qa/verdict/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/rule` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "VerdictStore: the byte-identical verdicts.json",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/store/__init__.py",
      "src/hscaffold/module/qa/verdict/store/store.py"
    ],
    "brief": "Create VerdictStore. It writes the verdict of a run to <run folder>/verdicts.json, the Proposed path of E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, \"Where it is stored\") and UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, step 7, \"Files written\").\n\nThe same verdict gives the same bytes on every system and every run (BR-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md; the repeatability budget of docs/specs/05-non-functional/reliability-and-repeatability.md). A file with the same bytes is not rewritten.\n\nWrite it like ScenarioStore (src/hscaffold/module/qa/scenario/store/store.py):\n- open files with encoding utf-8, or write bytes;\n- log INFO for a write and DEBUG for an unchanged file;\n- log ERROR before raising SEVerdictUnwritable from the OSError, logging type(error).__name__ only.\n\nFollow AGENT.md. Make the K06 store tests pass without changing them.\n\nInterface (the tests and the code meet on it): Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "done_when": "`uv run pytest tests/module/qa/verdict/store -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/store` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models:\n- hscaffold.model.module.qa.judge.enums.MissionOutcome: BLOCKED=\"blocked\", FAILED=\"failed\", PARTLY=\"partly\", SUCCEEDED=\"succeeded\". TriageStatus: CLASSIFIED, TRIAGE_FAILED.\n- hscaffold.model.module.qa.judge.outcome.outcome.TriageOutcome: candidate, status: TriageStatus, kind: Optional[FindingKind], persona (slug or \"*\"), severity: Optional[Severity], impact: Optional[Impact], spec_refs: List[str], quote: Optional[str], intermittent: bool.\n- The T8.01 models: QaPersona (hscaffold.model.module.qa.persona.persona: id, spec_refs, status: PersonaStatus), ReleaseManifest (hscaffold.model.module.qa.release.manifest.manifest: release, build, spec_checksum, delivers, later), QaScenario (hscaffold.model.module.qa.scenario.scenario: id, persona, spec_refs, status: ScenarioStatus), RunVerdict (hscaffold.model.module.qa.verdict.verdict) on VerdictModel (UNRATED = \"unrated\"), and VerdictCoverage (hscaffold.model.module.qa.verdict.coverage.coverage: covered, delivered).\n- The enums FindingKind, Impact, PersonaVerdict, ReleaseStatus and Severity of hscaffold.model.module.qa.enums.\n- The errors SEVerdictInputMissing and SEVerdictUnwritable of hscaffold.module.qa.verdict.exception (subclasses of SEVerdictError(SEQaError)).\n\nA bug \"on the delivered items of a persona\" is a TriageOutcome with status CLASSIFIED and kind BUG, whose persona is persona.id or \"*\", and at least one of whose spec_refs is among the persona's delivered items.\n\nhscaffold.module.qa.verdict.rule.persona.persona: class PersonaVerdictRule, the persona verdict rules of E-F8-03.\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def delivered(self, persona: QaPersona, manifest: ReleaseManifest) -> List[str]: the persona.spec_refs that manifest.delivers lists, sorted\n- def verdict(self, persona: QaPersona, manifest: ReleaseManifest, mission: Optional[MissionOutcome], workaround: bool, outcomes: Sequence[TriageOutcome]) -> PersonaVerdict: these rules, in order:\n  - no delivered item: NOT_APPLICABLE (no mission needed);\n  - mission None: raises SEVerdictInputMissing (no verdict is guessed);\n  - mission FAILED or BLOCKED, or an S1 bug on its delivered items: NOT_USABLE;\n  - mission SUCCEEDED, workaround False and no S2 bug on its delivered items: USABLE;\n  - otherwise (SUCCEEDED or PARTLY, with workaround friction or an S2 bug): USABLE_WITH_WORKAROUNDS.\n\nhscaffold.module.qa.verdict.rule.release.release: class ReleaseStatusRule\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def status(self, verdicts: Mapping[str, PersonaVerdict], outcomes: Sequence[TriageOutcome], degraded: bool, aborted: bool) -> ReleaseStatus: these rules, in order:\n  - aborted: ABORTED;\n  - a classified BUG of severity S1 (the tree leaves only bugs that cite a delivered item), or a NOT_USABLE verdict: BLOCKED;\n  - a USABLE_WITH_WORKAROUNDS verdict: PASS_WITH_FINDINGS;\n  - degraded: PASS_WITH_FINDINGS, never PASS;\n  - otherwise: PASS.\n\nhscaffold.module.qa.verdict.rule.tally.tally: class VerdictTally\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def counts(self, outcomes: Sequence[TriageOutcome]) -> Dict[FindingKind, Dict[str, int]]: counts CLASSIFIED outcomes only (TRIAGE_FAILED is left out), by kind, then by rating: the severity value for BUG, the impact value for USABILITY_ISSUE, VerdictModel.UNRATED for the other kinds. A kind with no finding is left out. Kinds and ratings are inserted in sorted order.\n- def coverage(self, scenarios: Sequence[QaScenario], manifest: ReleaseManifest) -> VerdictCoverage: delivered is the number of distinct manifest.delivers; covered is the number of those IDs cited in the spec_refs of at least one scenario with status ScenarioStatus.ACCEPTED.\n\nhscaffold.module.qa.verdict.store.store: class VerdictStore\n- FILE_NAME: ClassVar[str] = \"verdicts.json\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def dump(self, verdict: RunVerdict) -> bytes: json.dumps(verdict.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=True, indent=2, ensure_ascii=False) plus a final \"\\n\", encoded as UTF-8 with LF line ends\n- def write(self, folder: Path, verdict: RunVerdict) -> Path: writes folder / FILE_NAME, creating folder, and returns the path. A file with the same bytes is left untouched. Raises SEVerdictUnwritable (from error) on OSError.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "TriageAgent and TriageStep",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/triage/agent/__init__.py",
      "src/hscaffold/module/qa/verdict/triage/agent/agent.py",
      "src/hscaffold/module/qa/verdict/triage/triage.py"
    ],
    "brief": "Create TriageAgent and TriageStep.\n- TriageAgent starts the triage agent through the AI coding tool adapter. That agent ran no test and reads only the evidence files of the run folder, with read and search tools only.\n- TriageStep classifies every candidate with the TriageTree, and asks the agent only where the tree needs it.\n\nSources:\n- UC-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): step 4; error flow 2 (an invalid output is retried once with the errors, then recorded as triage-failed and left unclassified, never a bug); error flow 3 (a bug with no specification citation is refused); and \"AI involvement\".\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- BR-F8-01 is respected through the read-only tools and the evidence folder.\n\nMirror ScenarioCompilerAgent (src/hscaffold/module/qa/scenario/agent/agent.py) for adapter_for, answer and ask, and PersonaAgent (src/hscaffold/module/qa/persona/agent/agent.py) for the ClassVar prompts, the retry and the read and search tools. No template file under conf/ is added.\n\nNever log or quote the prompt or the answer, only the candidate id, the status and the refusal's exception class name. Follow AGENT.md: a logger stored, never passed (the TriageTree() built here gets none); async methods after sync ones; Google docstrings; ERROR before each raise.\n\nMake the K05 tests pass without changing them.\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.\n- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.\n- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.\n\nIt also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:\n- __init__(logger=None)\n- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None\n- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome\n- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None\n\nIt uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.\n\nhscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.\n- TASK_ID: ClassVar[str] = \"qa-triage\"\n- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)\n- TIMEOUT_S: ClassVar[int] = 1800\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.\n- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal\n- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.\n- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given\n- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f\"{TASK_ID}-{candidate.id}\", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)\n- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.\n- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.\n\nhscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.\n- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())\n- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.\n  - When tree.before(candidate) is not None, that is the outcome.\n  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).\n  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.\n  - Returns the outcomes sorted by candidate id.",
    "done_when": "`uv run pytest tests/module/qa/verdict/triage -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict/triage` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- TriageCandidate (candidate.candidate): id, source: FindingSource, persona, scenario: Optional[str], spec_refs, severity: Optional[Severity], reproduced: bool, intermittent: bool, evidence.\n- TriageAnswer (answer.answer): candidate, kind: FindingKind, impact: Impact (required), severity: Optional[Severity], spec_refs: List[str], quote: Optional[str]. A BUG needs severity, spec_refs and quote, else SETriageAnswerNoSeverity, SETriageAnswerNoSpecRefs or SETriageAnswerNoQuote, all subclasses of SEInvalidTriageAnswerException. An unknown spec ID in the validation context's known IDs raises SETriageAnswerUnknownSpecRef.\n- TriageOutcome (outcome.outcome): candidate, status: TriageStatus, kind: Optional[FindingKind], persona, severity, impact, spec_refs, quote, intermittent.\n\nIt also uses class TriageTree of hscaffold.module.qa.verdict.triage.tree.tree:\n- __init__(logger=None)\n- before(candidate) -> Optional[TriageOutcome]: test-defect for a SCRIPT candidate not reproduced, else None\n- apply(candidate, answer, delivered: Sequence[str]) -> TriageOutcome\n- failed(candidate) -> TriageOutcome: TRIAGE_FAILED, kind None\n\nIt uses these errors of hscaffold.module.qa.verdict.exception: SEVerdictError(SEQaError), SEVerdictToolMissing and SEVerdictTriageInvalid.\n\nhscaffold.module.qa.verdict.triage.agent.agent: class TriageAgent, which starts the triage agent, an agent that ran no test, on one candidate. It is written like hscaffold.module.qa.scenario.agent.agent.ScenarioCompilerAgent and hscaffold.module.qa.persona.agent.agent.PersonaAgent.\n- TASK_ID: ClassVar[str] = \"qa-triage\"\n- TIER: ClassVar[AgentTier] = AgentTier.MID (from hscaffold.model.extension.adapter.ai.run.enums)\n- TIMEOUT_S: ClassVar[int] = 1800\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- PROMPT: ClassVar[str]: filled with str.format from {candidate}, {source}, {persona}, {scenario}, {spec_refs} and {evidence}. It tells the agent to read only the evidence files of its working folder and never code, and to answer one structured result with the kebab-case keys candidate, kind, impact, severity, spec-refs and quote. A bug must cite a specification ID and quote its line in at most 25 words.\n- RETRY: ClassVar[str]: the same prompt plus an {error} placeholder naming the refusal\n- def __init__(self, folder: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None. folder is the run folder that holds the evidence files. lookup None becomes AdapterLookup() (hscaffold.extension.adapter.lookup.lookup). AiToolAdapter is from hscaffold.extension.adapter.ai.tool. Attributes: folder, adapter, lookup, attempts: int (runs made by the last ask, 0 before), logger.\n- def prompt(self, candidate: TriageCandidate, error: Optional[str] = None) -> str: PROMPT, or RETRY when error is given\n- def request(self, candidate: TriageCandidate, prompt: str) -> AgentRequest: AgentRequest(task_id=f\"{TASK_ID}-{candidate.id}\", tier=TIER, prompt=prompt, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S)\n- def adapter_for(self, config: HarnessConfig) -> AiToolAdapter: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT). Raises SEVerdictToolMissing when there is none.\n- def answer(self, result: Dict[str, JsonValue], candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: removes AgentRun.STATUS_KEY, then validates with TriageAnswer.model_validate, passing known_ids in the validation context as FleetContract.load does. Raises SEVerdictTriageInvalid (from error) when the model refuses it, a bug with no specification line included, or when answer.candidate != candidate.id. The answer is never logged.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: makes at most ATTEMPTS_MAX runs through AgentRunFactory(adapter, request).create() and await run.execute(). A run that is not AgentStatus.DONE, has no structured result, or is refused by answer() is retried once with RETRY, which names the refusal (the exception class name, never the answer). Raises SEVerdictTriageInvalid after the second refusal and SEVerdictToolMissing when there is no adapter.\n\nhscaffold.module.qa.verdict.triage.triage: class TriageStep, which classifies every candidate and asks the agent only when the tree needs it.\n- def __init__(self, agent: TriageAgent, tree: Optional[TriageTree] = None, logger: Optional[Logger] = None) -> None (tree None becomes TriageTree())\n- async def triage(self, config: HarnessConfig, candidates: Sequence[TriageCandidate], delivered: Sequence[str], known_ids: Optional[Sequence[str]] = None) -> List[TriageOutcome]: takes the candidates in id order, one at a time.\n  - When tree.before(candidate) is not None, that is the outcome.\n  - Otherwise it awaits agent.ask(config, candidate, known_ids), then calls tree.apply(candidate, answer, delivered).\n  - SEVerdictTriageInvalid gives tree.failed(candidate), logged at WARNING.\n  - Returns the outcomes sorted by candidate id.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "JudgeRun job and JudgeRunFactory",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/run/__init__.py",
      "src/hscaffold/module/qa/verdict/run/run.py",
      "src/hscaffold/module/qa/verdict/run/factory/__init__.py",
      "src/hscaffold/module/qa/verdict/run/factory/factory.py"
    ],
    "brief": "Create JudgeRun, the AsyncRunnable that judges one recorded run of the fleet from end to end (UC-F8-04, docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md, main flow 1-7, alternative flows 1, 3 and 4, error flows 1, 2 and 5). Also create JudgeRunFactory, the only place that builds it (AGENT.md, Lifecycle and factories).\n\nThe run does this:\n- re-runs the failed scripts on fresh restores (BR-F8-02, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md);\n- reproduces the agent findings through their scenario script;\n- sends the candidates to triage, where a bug cites its specification (BR-F8-03, docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md);\n- computes the persona verdicts and the release status (E-F8-03, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);\n- writes verdicts.json.\n\nIt never changes its inputs. The same inputs give the same file (docs/specs/05-non-functional/reliability-and-repeatability.md).\n\nWrite it like ScenarioCompileRun and ScenarioCompileRunFactory (src/hscaffold/module/qa/scenario/run/). Follow AGENT.md:\n- no logger passed to the classes it builds;\n- INFO for what was done (how many re-runs, candidates and findings, the release status);\n- WARNING for an abort;\n- ERROR before each raise;\n- async methods after sync ones;\n- the module sits in module/qa/verdict/ (docs/specs/03-technical/repository-layout.md).\n\nMake the K07 tests pass without changing them (they use the stand-in runner of K03).\n\nInterface (the tests and the code meet on it): Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.\n- ScriptRerun (rerun.rerun): result, attempts, outcome.\n- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.\n- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.\n- TriageOutcome (outcome.outcome).\n\nThe T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.\n\nModule classes:\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);\n- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;\n- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;\n- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;\n- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];\n- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);\n- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);\n- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);\n- VerdictStore (store.store): FILE_NAME = \"verdicts.json\", write(folder, verdict) -> Path.\n\nErrors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.\n\nhscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.\n- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n  - attempts: the first attempt of each scenario, as played by the run.\n  - findings: the persona agents' findings, with source AGENT.\n  - missions: the mission outcome by persona id.\n  - workarounds: the persona ids with workaround friction.\n  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.\n  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).\n- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.\n- async def run(self) -> None: does these steps.\n  1. Takes the attempts in scenario order.\n     - A passed attempt gives a ScriptResult with status PASS and attempts 1.\n     - A failed attempt is await rerunner.rerun(attempt).\n     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.\n     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).\n  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.\n  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).\n  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.\n  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).\n  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).\n  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.\n- async def close(self) -> None: releases nothing and is safe after a failed initialize.\n\nhscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)\n- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)\n- attributes restores: int and played: List[str]\n- restore() raises SEVerdictRestoreFailed when restorable is False\n- play(scenario) returns the next attempt listed for that scenario\n\nTest helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)\n- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])\n- attribute asked: List[str]\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none",
    "done_when": "`uv run pytest tests/module/qa/verdict -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` report nothing.",
    "interface": "Uses these models of hscaffold.model.module.qa.judge:\n- enums: FindingSource (AGENT, SCRIPT), MissionOutcome (BLOCKED, FAILED, PARTLY, SUCCEEDED), RerunOutcome (FLAKY, INTERMITTENT, REAL_FAILURE), TriageStatus (CLASSIFIED, TRIAGE_FAILED).\n- ScriptAttempt (attempt.attempt): scenario, passed, failed_then, outcome, evidence.\n- ScriptRerun (rerun.rerun): result, attempts, outcome.\n- TriageCandidate (candidate.candidate): id, source, persona, scenario, spec_refs, severity, reproduced, intermittent, evidence.\n- TriageAnswer (answer.answer): candidate, kind, impact, severity, spec_refs, quote.\n- TriageOutcome (outcome.outcome).\n\nThe T8.01, T8.03 and T8.04 models: RunRecord (hscaffold.model.module.qa.runner.run.record.record: run_id, run_key, status: RunStatus, degraded), RunStatus (hscaffold.model.module.qa.runner.enums: ABORTED_ENV, ABORTED_ISOLATION, COMPLETED, RUNNING), QaScenario, QaPersona, PersonaStatus, ReleaseManifest, ScriptResult and RunVerdict.\n\nModule classes:\n- ScriptRunner (hscaffold.module.qa.verdict.runner.runner; abstract async restore() and async play(scenario) -> ScriptAttempt);\n- ScriptRerunner(runner, retries=None, logger=None) (rerun.rerun): rerun(first) -> ScriptRerun, reproduce(scenario) -> Optional[ScriptRerun], RETRIES = 2;\n- ScriptQuarantine (quarantine.quarantine): quarantined(history: Sequence[bool]) -> bool, FLAKY_RUNS = 2, WINDOW_RUNS = 5;\n- TriageAgent(folder, adapter=None, lookup=None, logger=None) (triage.agent.agent): async ask(config, candidate, known_ids=None) -> TriageAnswer;\n- TriageStep(agent, tree=None, logger=None) (triage.triage): async triage(config, candidates, delivered, known_ids=None) -> List[TriageOutcome];\n- PersonaVerdictRule (rule.persona.persona): verdict(persona, manifest, mission, workaround, outcomes);\n- ReleaseStatusRule (rule.release.release): status(verdicts, outcomes, degraded, aborted);\n- VerdictTally (rule.tally.tally): counts(outcomes), coverage(scenarios, manifest);\n- VerdictStore (store.store): FILE_NAME = \"verdicts.json\", write(folder, verdict) -> Path.\n\nErrors of hscaffold.module.qa.verdict.exception: SEVerdictInputMissing, SEVerdictRestoreFailed, SEVerdictTriageInvalid, SEVerdictUnwritable.\n\nhscaffold.module.qa.verdict.run.run: class JudgeRun(AsyncRunnable) (AsyncRunnable from hscaffold.core.runnable.asynchronous). It judges one recorded run.\n- def __init__(self, config: HarnessConfig, record: RunRecord, folder: Path, attempts: Sequence[ScriptAttempt], findings: Sequence[TriageCandidate], scenarios: Sequence[QaScenario], personas: Sequence[QaPersona], manifest: ReleaseManifest, missions: Mapping[str, MissionOutcome], runner: ScriptRunner, workarounds: Sequence[str] = (), flaky_history: Optional[Mapping[str, Sequence[bool]]] = None, agent: Optional[TriageAgent] = None, retries: Optional[int] = None, known_ids: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n  - attempts: the first attempt of each scenario, as played by the run.\n  - findings: the persona agents' findings, with source AGENT.\n  - missions: the mission outcome by persona id.\n  - workarounds: the persona ids with workaround friction.\n  - flaky_history: by scenario id, oldest first, True meaning flaky in that run.\n  - Attributes after run: verdict: Optional[RunVerdict] (None before), outcomes: List[TriageOutcome], results: List[ScriptResult], path: Optional[Path] (the verdicts.json written).\n- async def initialize(self) -> None: builds the ScriptRerunner(runner, retries), the ScriptQuarantine, the TriageStep(agent or TriageAgent(folder)), the rules, the tally and the store. Raises SEVerdictInputMissing when an attempt names a scenario missing from `scenarios`.\n- async def run(self) -> None: does these steps.\n  1. Takes the attempts in scenario order.\n     - A passed attempt gives a ScriptResult with status PASS and attempts 1.\n     - A failed attempt is await rerunner.rerun(attempt).\n     - A scenario that ScriptQuarantine.quarantined(flaky_history[scenario]) quarantines keeps its result but gives no candidate.\n     - Every other failed scenario gives TriageCandidate(id=scenario.id, source=SCRIPT, persona=scenario.persona, scenario=scenario.id, spec_refs=scenario.spec_refs, severity=scenario.severity_if_failed, reproduced=outcome in (REAL_FAILURE, INTERMITTENT), intermittent=outcome is INTERMITTENT, evidence=result.evidence).\n  2. Each finding with a scenario is await rerunner.reproduce(scenario). It is reproduced when the rerun's outcome is REAL_FAILURE or INTERMITTENT, and intermittent when INTERMITTENT. A finding with no scenario stays not reproduced. The finding is updated with model_copy, and the inputs are never changed.\n  3. outcomes = await TriageStep.triage(config, candidates, manifest.delivers, known_ids).\n  4. persona_verdicts: PersonaVerdictRule.verdict(persona, manifest, missions.get(persona.id), persona.id in workarounds, outcomes) for each persona, sorted by id. SEVerdictInputMissing propagates and nothing is written. provisional lists the personas whose status is not PersonaStatus.APPROVED.\n  5. release_status = ReleaseStatusRule.status(verdicts, outcomes, record.degraded, aborted=False).\n  6. verdict = RunVerdict(run_id=record.run_id, run_key=record.run_key, script_results sorted by id, persona_verdicts, provisional, release_status, degraded=record.degraded, counts=VerdictTally.counts(outcomes), coverage=VerdictTally.coverage(scenarios, manifest)). path = VerdictStore.write(folder, verdict).\n  - Two cases abort the judging: a record with status ABORTED_ENV or ABORTED_ISOLATION, or SEVerdictRestoreFailed raised by the runner (logged at WARNING). Then there is no re-run and no triage. script_results come from the attempts as played (a failure is ScriptResult FAIL with attempts 1), outcomes is [], persona_verdicts is {}, provisional is [], counts is {}, release_status is ABORTED, and the verdict is still written.\n- async def close(self) -> None: releases nothing and is safe after a failed initialize.\n\nhscaffold.module.qa.verdict.run.factory.factory: class JudgeRunFactory(RunnableFactory[JudgeRun]) (RunnableFactory from hscaffold.core.runnable.factory.factory). Its __init__ takes the same parameters as JudgeRun, and def create(self) -> JudgeRun builds the run from them.\n\nTest helper tests/module/qa/verdict/stand_in_runner.py (from K03): class ScriptedRunner(ScriptRunner)\n- __init__(self, plays: Mapping[str, Sequence[ScriptAttempt]], restorable: bool = True)\n- attributes restores: int and played: List[str]\n- restore() raises SEVerdictRestoreFailed when restorable is False\n- play(scenario) returns the next attempt listed for that scenario\n\nTest helper tests/module/qa/verdict/run/stand_in_agent.py: class CannedTriageAgent(TriageAgent)\n- __init__(self, folder: Path, answers: Mapping[str, TriageAnswer])\n- attribute asked: List[str]\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer: records the candidate id, returns answers[candidate.id], and raises SEVerdictTriageInvalid when there is none",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "Update the READMEs of module/qa and model/module/qa for the verdicts",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/model/module/qa/README.md"
    ],
    "brief": "Update two READMEs to the shape of the readme skill (.claude/skills/readme/) and TKT-29: prose on how the code works, a Mermaid diagram, and the root README's header.\n\n1. src/hscaffold/module/qa/README.md:\n   - The status badge, the note and the tickets table now mark T8.05 as built.\n   - Add a section on the deterministic verdicts. It covers:\n     - the JudgeRun flow, as a Mermaid flowchart from UC-F8-04;\n     - the ScriptRunner and ScriptRerunner re-run rule (3 out of 3, intermittent, flaky) and the quarantine (2 in 5);\n     - the TriageTree decision tree and hard rules;\n     - the TriageAgent's read-only run, its one retry and triage-failed;\n     - the persona verdict and release status rules (degraded is never pass, an S1 bug means blocked);\n     - the byte-identical verdicts.json.\n   - Add a short Python example.\n   - Add a \"Proposed, not yet settled\" list: qa.retries, qa.quarantine-after, the verdicts.json path, the hscaffold qa judge command not built, and fingerprints and findings files left to T8.06.\n   - Update the Structure tree with verdict/ and its sub-folders, and the Related documentation list.\n2. src/hscaffold/model/module/qa/README.md:\n   - Add the new judge/ package: its enums, ScriptAttempt, ScriptRerun, TriageCandidate, TriageAnswer and TriageOutcome, what each holds, and its rules (a bug answer must cite a specification ID and a quote of at most 25 words).\n   - Update its structure tree.\n\nDescribe only what the code does. Write in British English, with no em dash. Link the specification pages relative to each README:\n- UC-F8-04: docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md\n- BR-F8-02: docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md\n- BR-F8-03: docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md\n- E-F8-03: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md\n- E-F8-04: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md\n- docs/specs/03-technical/repository-layout.md\n\nDo not draw, change or own any .graphify/ folder (TKT-29: graphs are drawn when the phase ends). The container READMEs (src/hscaffold/README.md, src/hscaffold/model/README.md, src/hscaffold/module/README.md) are not part of this task.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
