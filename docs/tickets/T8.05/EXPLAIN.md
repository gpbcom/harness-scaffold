# 🎫 T8.05: Deterministic verdicts

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- It judges a finished QA run from scripts, not from an agent's opinion: a failed script is re-run on fresh restores, and the failure is called real, intermittent or flaky.
- It sorts each failure and each agent finding into a kind (bug, usability issue, ambiguity, not yet delivered, test defect) by a fixed decision tree. A separate triage agent is asked only the open questions, and hard rules overrule its answer.
- It turns the outcomes into a persona verdict, a release status and a tally, and writes `verdicts.json` with the same bytes for the same inputs.
- It builds no command: `hscaffold qa judge` is Proposed and the roadmap row builds none.

## 🏗️ How it works

1. **Data holders:** the judging data lives in a new model package: the enums [`enums.py`](../../../src/hscaffold/model/module/qa/judge/enums.py), then [`ScriptAttempt`](../../../src/hscaffold/model/module/qa/judge/attempt/attempt.py#L21), [`ScriptRerun`](../../../src/hscaffold/model/module/qa/judge/rerun/rerun.py#L26), [`TriageCandidate`](../../../src/hscaffold/model/module/qa/judge/candidate/candidate.py#L28), [`TriageAnswer`](../../../src/hscaffold/model/module/qa/judge/answer/answer.py#L26) and [`TriageOutcome`](../../../src/hscaffold/model/module/qa/judge/outcome/outcome.py#L30). Each field raises its own `SE` exception, and a bug answer with no specification line, quote or severity is refused here (BR-F8-03).
2. **Entry:** [`JudgeRunFactory.create`](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py#L106) builds a [`JudgeRun`](../../../src/hscaffold/module/qa/verdict/run/run.py#L37), an `AsyncRunnable`. [`initialize`](../../../src/hscaffold/module/qa/verdict/run/run.py#L292) builds the rerunner, quarantine, triage step, rules, tally and store.
3. **Abort check:** [`run`](../../../src/hscaffold/module/qa/verdict/run/run.py#L315) writes an aborted verdict ([`_aborted`](../../../src/hscaffold/module/qa/verdict/run/run.py#L184)) when the record is already aborted or a restore fails (`SEVerdictRestoreFailed`). Otherwise it calls [`_judge`](../../../src/hscaffold/module/qa/verdict/run/run.py#L250).
4. **Replay:** [`_replay`](../../../src/hscaffold/module/qa/verdict/run/run.py#L209) takes each failed attempt to [`ScriptRerunner.rerun`](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py#L93). It restores the environment through the abstract [`ScriptRunner`](../../../src/hscaffold/module/qa/verdict/runner/runner.py#L10) (`restore` at line 22, `play` at line 30) before each of `1 + retries` plays. [`outcome`](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py#L47) says real failure (none passed), intermittent (outcomes differ) or flaky.
5. **Quarantine:** [`ScriptQuarantine.quarantined`](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py#L35) counts flaky runs in the last window ([`FLAKY_RUNS` and `WINDOW_RUNS`](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py#L20)). A quarantined script keeps its result but makes no finding.
6. **Triage:** [`TriageStep.triage`](../../../src/hscaffold/module/qa/verdict/triage/triage.py#L44) takes candidates in id order. [`TriageTree.before`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py#L86) settles a flaky script as a test defect with no agent. Otherwise [`TriageAgent.ask`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L216) runs the agent through the AI tool adapter. An answer the model refuses gets one retry with the [`RETRY`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L66) prompt, then [`TriageTree.failed`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py#L136) records `triage-failed`, never a bug.
7. **Hard rules:** [`TriageTree.apply`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py#L107) overrules the agent: a candidate no script reproduced is a usability issue, and a bug or ambiguity that cites nothing in the manifest is not yet delivered.
8. **Rules:** [`PersonaVerdictRule.verdict`](../../../src/hscaffold/module/qa/verdict/rule/persona/persona.py#L78) gives each persona's verdict. [`ReleaseStatusRule.status`](../../../src/hscaffold/module/qa/verdict/rule/release/release.py#L32) gives the release status, with a degraded run never a pass and an S1 bug blocking. [`VerdictTally.counts`](../../../src/hscaffold/module/qa/verdict/rule/tally/tally.py#L58) and [`coverage`](../../../src/hscaffold/module/qa/verdict/rule/tally/tally.py#L78) count findings and coverage.
9. **Write:** [`VerdictStore.write`](../../../src/hscaffold/module/qa/verdict/store/store.py#L53) writes the bytes of [`dump`](../../../src/hscaffold/module/qa/verdict/store/store.py#L39) (sorted keys, UTF-8, LF) and leaves a file with the same bytes alone.

```mermaid
flowchart LR
    F[JudgeRunFactory] --> J[JudgeRun]
    J --> R[ScriptRerunner]
    R --> Q[ScriptQuarantine]
    J --> T[TriageStep]
    T --> A[TriageAgent]
    T --> TR[TriageTree]
    J --> RU[Persona, Release, Tally rules]
    J --> S[VerdictStore]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [23-24](../../../src/hscaffold/model/module/qa/README.md#L23), [62](../../../src/hscaffold/model/module/qa/README.md#L62), [257-277](../../../src/hscaffold/model/module/qa/README.md#L257), [282](../../../src/hscaffold/model/module/qa/README.md#L282), [315-320](../../../src/hscaffold/model/module/qa/README.md#L315) | +31 | −3 |
| [`src/hscaffold/model/module/qa/judge/__init__.py`](../../../src/hscaffold/model/module/qa/judge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/answer/__init__.py`](../../../src/hscaffold/model/module/qa/judge/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/answer/answer.py`](../../../src/hscaffold/model/module/qa/judge/answer/answer.py) | Added | [1-207](../../../src/hscaffold/model/module/qa/judge/answer/answer.py#L1) | +207 | −0 |
| [`src/hscaffold/model/module/qa/judge/answer/exception/__init__.py`](../../../src/hscaffold/model/module/qa/judge/answer/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/module/qa/judge/answer/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py`](../../../src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/module/qa/judge/attempt/__init__.py`](../../../src/hscaffold/model/module/qa/judge/attempt/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/attempt/attempt.py`](../../../src/hscaffold/model/module/qa/judge/attempt/attempt.py) | Added | [1-162](../../../src/hscaffold/model/module/qa/judge/attempt/attempt.py#L1) | +162 | −0 |
| [`src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py`](../../../src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py`](../../../src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/qa/judge/candidate/__init__.py`](../../../src/hscaffold/model/module/qa/judge/candidate/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/candidate/candidate.py`](../../../src/hscaffold/model/module/qa/judge/candidate/candidate.py) | Added | [1-270](../../../src/hscaffold/model/module/qa/judge/candidate/candidate.py#L1) | +270 | −0 |
| [`src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py`](../../../src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py`](../../../src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py) | Added | [1-51](../../../src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/qa/judge/enums.py`](../../../src/hscaffold/model/module/qa/judge/enums.py) | Added | [1-62](../../../src/hscaffold/model/module/qa/judge/enums.py#L1) | +62 | −0 |
| [`src/hscaffold/model/module/qa/judge/outcome/__init__.py`](../../../src/hscaffold/model/module/qa/judge/outcome/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py`](../../../src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py) | Added | [1-35](../../../src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py`](../../../src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py) | Added | [1-59](../../../src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py#L1) | +59 | −0 |
| [`src/hscaffold/model/module/qa/judge/outcome/outcome.py`](../../../src/hscaffold/model/module/qa/judge/outcome/outcome.py) | Added | [1-287](../../../src/hscaffold/model/module/qa/judge/outcome/outcome.py#L1) | +287 | −0 |
| [`src/hscaffold/model/module/qa/judge/rerun/__init__.py`](../../../src/hscaffold/model/module/qa/judge/rerun/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py`](../../../src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py`](../../../src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/judge/rerun/rerun.py`](../../../src/hscaffold/model/module/qa/judge/rerun/rerun.py) | Added | [1-150](../../../src/hscaffold/model/module/qa/judge/rerun/rerun.py#L1) | +150 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [8](../../../src/hscaffold/module/qa/README.md#L8), [20](../../../src/hscaffold/module/qa/README.md#L20), [24](../../../src/hscaffold/module/qa/README.md#L24), [29-32](../../../src/hscaffold/module/qa/README.md#L29), [41](../../../src/hscaffold/module/qa/README.md#L41), [61-63](../../../src/hscaffold/module/qa/README.md#L61), [72](../../../src/hscaffold/module/qa/README.md#L72), [113](../../../src/hscaffold/module/qa/README.md#L113), [128-129](../../../src/hscaffold/module/qa/README.md#L128), [226-318](../../../src/hscaffold/module/qa/README.md#L226), [613-628](../../../src/hscaffold/module/qa/README.md#L613), [658-661](../../../src/hscaffold/module/qa/README.md#L658) | +128 | −11 |
| [`src/hscaffold/module/qa/verdict/__init__.py`](../../../src/hscaffold/module/qa/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/exception/__init__.py`](../../../src/hscaffold/module/qa/verdict/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/module/qa/verdict/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/module/qa/verdict/exception/verdict_errors.py`](../../../src/hscaffold/module/qa/verdict/exception/verdict_errors.py) | Added | [1-68](../../../src/hscaffold/module/qa/verdict/exception/verdict_errors.py#L1) | +68 | −0 |
| [`src/hscaffold/module/qa/verdict/quarantine/__init__.py`](../../../src/hscaffold/module/qa/verdict/quarantine/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/quarantine/quarantine.py`](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py) | Added | [1-50](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py#L1) | +50 | −0 |
| [`src/hscaffold/module/qa/verdict/rerun/__init__.py`](../../../src/hscaffold/module/qa/verdict/rerun/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/rerun/rerun.py`](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py) | Added | [1-129](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py#L1) | +129 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/__init__.py`](../../../src/hscaffold/module/qa/verdict/rule/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/persona/__init__.py`](../../../src/hscaffold/module/qa/verdict/rule/persona/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/persona/persona.py`](../../../src/hscaffold/module/qa/verdict/rule/persona/persona.py) | Added | [1-127](../../../src/hscaffold/module/qa/verdict/rule/persona/persona.py#L1) | +127 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/release/__init__.py`](../../../src/hscaffold/module/qa/verdict/rule/release/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/release/release.py`](../../../src/hscaffold/module/qa/verdict/rule/release/release.py) | Added | [1-66](../../../src/hscaffold/module/qa/verdict/rule/release/release.py#L1) | +66 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/tally/__init__.py`](../../../src/hscaffold/module/qa/verdict/rule/tally/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/rule/tally/tally.py`](../../../src/hscaffold/module/qa/verdict/rule/tally/tally.py) | Added | [1-94](../../../src/hscaffold/module/qa/verdict/rule/tally/tally.py#L1) | +94 | −0 |
| [`src/hscaffold/module/qa/verdict/run/__init__.py`](../../../src/hscaffold/module/qa/verdict/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/run/factory/__init__.py`](../../../src/hscaffold/module/qa/verdict/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/run/factory/factory.py`](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py) | Added | [1-129](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py#L1) | +129 | −0 |
| [`src/hscaffold/module/qa/verdict/run/run.py`](../../../src/hscaffold/module/qa/verdict/run/run.py) | Added | [1-339](../../../src/hscaffold/module/qa/verdict/run/run.py#L1) | +339 | −0 |
| [`src/hscaffold/module/qa/verdict/runner/__init__.py`](../../../src/hscaffold/module/qa/verdict/runner/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/runner/runner.py`](../../../src/hscaffold/module/qa/verdict/runner/runner.py) | Added | [1-38](../../../src/hscaffold/module/qa/verdict/runner/runner.py#L1) | +38 | −0 |
| [`src/hscaffold/module/qa/verdict/store/__init__.py`](../../../src/hscaffold/module/qa/verdict/store/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/store/store.py`](../../../src/hscaffold/module/qa/verdict/store/store.py) | Added | [1-81](../../../src/hscaffold/module/qa/verdict/store/store.py#L1) | +81 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/__init__.py`](../../../src/hscaffold/module/qa/verdict/triage/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/agent/__init__.py`](../../../src/hscaffold/module/qa/verdict/triage/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/agent/agent.py`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py) | Added | [1-265](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L1) | +265 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/tree/__init__.py`](../../../src/hscaffold/module/qa/verdict/triage/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/tree/tree.py`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py) | Added | [1-148](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py#L1) | +148 | −0 |
| [`src/hscaffold/module/qa/verdict/triage/triage.py`](../../../src/hscaffold/module/qa/verdict/triage/triage.py) | Added | [1-80](../../../src/hscaffold/module/qa/verdict/triage/triage.py#L1) | +80 | −0 |
| [`tests/model/module/qa/judge/answer/test_answer.py`](../../../tests/model/module/qa/judge/answer/test_answer.py) | Added | [1-197](../../../tests/model/module/qa/judge/answer/test_answer.py#L1) | +197 | −0 |
| [`tests/model/module/qa/judge/attempt/test_attempt.py`](../../../tests/model/module/qa/judge/attempt/test_attempt.py) | Added | [1-145](../../../tests/model/module/qa/judge/attempt/test_attempt.py#L1) | +145 | −0 |
| [`tests/model/module/qa/judge/candidate/test_candidate.py`](../../../tests/model/module/qa/judge/candidate/test_candidate.py) | Added | [1-179](../../../tests/model/module/qa/judge/candidate/test_candidate.py#L1) | +179 | −0 |
| [`tests/model/module/qa/judge/outcome/test_outcome.py`](../../../tests/model/module/qa/judge/outcome/test_outcome.py) | Added | [1-205](../../../tests/model/module/qa/judge/outcome/test_outcome.py#L1) | +205 | −0 |
| [`tests/model/module/qa/judge/rerun/test_rerun.py`](../../../tests/model/module/qa/judge/rerun/test_rerun.py) | Added | [1-180](../../../tests/model/module/qa/judge/rerun/test_rerun.py#L1) | +180 | −0 |
| [`tests/model/module/qa/judge/test_enums.py`](../../../tests/model/module/qa/judge/test_enums.py) | Added | [1-43](../../../tests/model/module/qa/judge/test_enums.py#L1) | +43 | −0 |
| [`tests/module/qa/verdict/exception/test_verdict_errors.py`](../../../tests/module/qa/verdict/exception/test_verdict_errors.py) | Added | [1-59](../../../tests/module/qa/verdict/exception/test_verdict_errors.py#L1) | +59 | −0 |
| [`tests/module/qa/verdict/quarantine/test_quarantine.py`](../../../tests/module/qa/verdict/quarantine/test_quarantine.py) | Added | [1-33](../../../tests/module/qa/verdict/quarantine/test_quarantine.py#L1) | +33 | −0 |
| [`tests/module/qa/verdict/rerun/test_rerun.py`](../../../tests/module/qa/verdict/rerun/test_rerun.py) | Added | [1-154](../../../tests/module/qa/verdict/rerun/test_rerun.py#L1) | +154 | −0 |
| [`tests/module/qa/verdict/rule/persona/test_persona.py`](../../../tests/module/qa/verdict/rule/persona/test_persona.py) | Added | [1-118](../../../tests/module/qa/verdict/rule/persona/test_persona.py#L1) | +118 | −0 |
| [`tests/module/qa/verdict/rule/release/test_release.py`](../../../tests/module/qa/verdict/rule/release/test_release.py) | Added | [1-60](../../../tests/module/qa/verdict/rule/release/test_release.py#L1) | +60 | −0 |
| [`tests/module/qa/verdict/rule/tally/test_tally.py`](../../../tests/module/qa/verdict/rule/tally/test_tally.py) | Added | [1-128](../../../tests/module/qa/verdict/rule/tally/test_tally.py#L1) | +128 | −0 |
| [`tests/module/qa/verdict/run/factory/test_factory.py`](../../../tests/module/qa/verdict/run/factory/test_factory.py) | Added | [1-45](../../../tests/module/qa/verdict/run/factory/test_factory.py#L1) | +45 | −0 |
| [`tests/module/qa/verdict/run/run/conftest.py`](../../../tests/module/qa/verdict/run/run/conftest.py) | Added | [1-10](../../../tests/module/qa/verdict/run/run/conftest.py#L1) | +10 | −0 |
| [`tests/module/qa/verdict/run/run/helpers.py`](../../../tests/module/qa/verdict/run/run/helpers.py) | Added | [1-195](../../../tests/module/qa/verdict/run/run/helpers.py#L1) | +195 | −0 |
| [`tests/module/qa/verdict/run/run/test_abort.py`](../../../tests/module/qa/verdict/run/run/test_abort.py) | Added | [1-85](../../../tests/module/qa/verdict/run/run/test_abort.py#L1) | +85 | −0 |
| [`tests/module/qa/verdict/run/run/test_determinism.py`](../../../tests/module/qa/verdict/run/run/test_determinism.py) | Added | [1-42](../../../tests/module/qa/verdict/run/run/test_determinism.py#L1) | +42 | −0 |
| [`tests/module/qa/verdict/run/run/test_judging.py`](../../../tests/module/qa/verdict/run/run/test_judging.py) | Added | [1-152](../../../tests/module/qa/verdict/run/run/test_judging.py#L1) | +152 | −0 |
| [`tests/module/qa/verdict/run/stand_in_agent.py`](../../../tests/module/qa/verdict/run/stand_in_agent.py) | Added | [1-27](../../../tests/module/qa/verdict/run/stand_in_agent.py#L1) | +27 | −0 |
| [`tests/module/qa/verdict/stand_in_runner.py`](../../../tests/module/qa/verdict/stand_in_runner.py) | Added | [1-28](../../../tests/module/qa/verdict/stand_in_runner.py#L1) | +28 | −0 |
| [`tests/module/qa/verdict/store/test_store.py`](../../../tests/module/qa/verdict/store/test_store.py) | Added | [1-73](../../../tests/module/qa/verdict/store/test_store.py#L1) | +73 | −0 |
| [`tests/module/qa/verdict/triage/agent/stand_in_adapter.py`](../../../tests/module/qa/verdict/triage/agent/stand_in_adapter.py) | Added | [1-33](../../../tests/module/qa/verdict/triage/agent/stand_in_adapter.py#L1) | +33 | −0 |
| [`tests/module/qa/verdict/triage/agent/test_agent.py`](../../../tests/module/qa/verdict/triage/agent/test_agent.py) | Added | [1-134](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L1) | +134 | −0 |
| [`tests/module/qa/verdict/triage/test_triage.py`](../../../tests/module/qa/verdict/triage/test_triage.py) | Added | [1-74](../../../tests/module/qa/verdict/triage/test_triage.py#L1) | +74 | −0 |
| [`tests/module/qa/verdict/triage/tree/test_tree.py`](../../../tests/module/qa/verdict/triage/tree/test_tree.py) | Added | [1-151](../../../tests/module/qa/verdict/triage/tree/test_tree.py#L1) | +151 | −0 |
| **77 files** | | | **+5830** | **−14** |
<!-- /changes -->

- [`src/hscaffold/model/module/qa/judge/`](../../../src/hscaffold/model/module/qa/judge/enums.py): five models and four enums (`FindingSource`, `MissionOutcome`, `RerunOutcome`, `TriageStatus`), each model with its grouped exceptions. They hold the data E-F8-03 and E-F8-04 do not define, in `model/` as D37 asks.
- [`src/hscaffold/module/qa/verdict/rerun/rerun.py`](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py), [`quarantine/quarantine.py`](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py) and [`runner/runner.py`](../../../src/hscaffold/module/qa/verdict/runner/runner.py): re-running, classification, quarantine and the abstract runner (the contract's transport is not set).
- [`src/hscaffold/module/qa/verdict/triage/`](../../../src/hscaffold/module/qa/verdict/triage/triage.py): the tree ([`tree.py`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py)), the agent ([`agent.py`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py)) and the step that retries once.
- [`src/hscaffold/module/qa/verdict/rule/`](../../../src/hscaffold/module/qa/verdict/rule/persona/persona.py): persona verdict, release status and tally.
- [`src/hscaffold/module/qa/verdict/store/store.py`](../../../src/hscaffold/module/qa/verdict/store/store.py), [`run/run.py`](../../../src/hscaffold/module/qa/verdict/run/run.py), [`run/factory/factory.py`](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py) and [`exception/verdict_errors.py`](../../../src/hscaffold/module/qa/verdict/exception/verdict_errors.py): the writer, the runnable, its factory and the `SEVerdictError` family.
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) and [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md): the deterministic verdicts and the judging models, with an example that calls `ScriptQuarantine`.
- [`tests/model/module/qa/judge/`](../../../tests/model/module/qa/judge/test_enums.py) and [`tests/module/qa/verdict/`](../../../tests/module/qa/verdict/stand_in_runner.py): tests for every class, with a stand-in runner ([`stand_in_runner.py`](../../../tests/module/qa/verdict/stand_in_runner.py)), a stand-in agent ([`stand_in_agent.py`](../../../tests/module/qa/verdict/run/stand_in_agent.py)) and a stand-in adapter ([`stand_in_adapter.py`](../../../tests/module/qa/verdict/triage/agent/stand_in_adapter.py)), so no real agent is called.

## 🧪 How to test it

```bash
uv run pytest tests/model/module/qa/judge tests/module/qa/verdict -n 2
uv run ruff check src/hscaffold/module/qa src/hscaffold/model/module/qa tests/module/qa tests/model/module/qa
uv run mypy src/hscaffold
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 29396 passed, 38 skipped.
- [mypy](tests-evidences/mypy.txt): no issues found in 4390 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Verdict](tests-evidences/verdict.json): `passed: true`, with [onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [reused verdict](tests-evidences/reused-verdict.txt).
- [Plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- `qa.retries` (default 2) and `qa.quarantine-after` (flaky twice in five runs) are applied as the specifications write them. The `hscaffold qa judge` command is not built, because the roadmap row builds no command.
- The triage agent runs through the AI coding tool adapter. The tests use a fixed stand-in for it, so no real agent is called (TKT-8: the most conservative option).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | "Verdicts: proposed, not yet settled" says `verdicts.json` is a path "the specifications do not name". UC-F8-04 ("Files written") and E-F8-03 ("Where it is stored") both name `<qa.runs-dir>/<run-id>/verdicts.json` as a Proposed path. Say it is Proposed there, and add the missing comma in the status note: "scenario compiler, the isolated runner". Owner: K16. |
| [`src/hscaffold/module/qa/verdict/triage/tree/tree.py`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py) and [`tests/module/qa/verdict/triage/tree/test_tree.py`](../../../tests/module/qa/verdict/triage/tree/test_tree.py) | UC-F8-04 alternative flow 1 says a re-run whose business outcome differs between attempts "is a bug with intermittent: true". The tree leaves the kind of an intermittent candidate to the agent, so it can land as ambiguity or usability issue and lose its intermittence. Also, question 3 (is the item delivered?) comes before question 5, yet a reproduced usability-issue answer whose cited IDs are all undelivered is not routed to not-yet-delivered. Record the behaviour or the deviation as an assumption, or align the tree with a test. Owner: K11 and K04. |
| [`src/hscaffold/module/qa/verdict/store/store.py`](../../../src/hscaffold/module/qa/verdict/store/store.py) | `verdicts.json` is written in place with `write_bytes`, so a crash mid-write can leave a partial file. UC-F8-04 says a step that fails leaves the recorded results untouched. Consider a temporary file and an atomic replace. Owner: K14. |
