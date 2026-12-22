from __future__ import annotations

# Standard library imports
import asyncio
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.enums import RerunOutcome
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.module.qa.verdict.exception import SEVerdictRestoreFailed
from hscaffold.module.qa.verdict.rerun.rerun import ScriptRerunner
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner


class TestScriptRerunner:
    SCENARIO = "checkout"

    def _failed(self, outcome: str = "out of stock", evidence: Optional[List[str]] = None) -> ScriptAttempt:
        return ScriptAttempt(
            scenario=self.SCENARIO, passed=False, failed_then=1, outcome=outcome, evidence=evidence or []
        )

    def _passed(self, outcome: str = "ok", evidence: Optional[List[str]] = None) -> ScriptAttempt:
        return ScriptAttempt(scenario=self.SCENARIO, passed=True, outcome=outcome, evidence=evidence or [])

    def test_the_default_retries_are_two(self) -> None:
        assert ScriptRerunner.RETRIES == 2
        assert ScriptRerunner(ScriptedRunner({})).retries == 2

    def test_given_retries_are_kept(self) -> None:
        assert ScriptRerunner(ScriptedRunner({}), retries=4).retries == 4

    def test_outcome_is_a_real_failure_when_no_attempt_passed(self) -> None:
        rerunner = ScriptRerunner(ScriptedRunner({}))

        assert rerunner.outcome([self._failed(), self._failed()]) == RerunOutcome.REAL_FAILURE

    def test_outcome_is_intermittent_when_the_business_outcome_differs(self) -> None:
        rerunner = ScriptRerunner(ScriptedRunner({}))

        assert rerunner.outcome([self._failed("out of stock"), self._passed("ok")]) == RerunOutcome.INTERMITTENT

    def test_outcome_is_flaky_when_only_the_timing_differs(self) -> None:
        rerunner = ScriptRerunner(ScriptedRunner({}))

        assert rerunner.outcome([self._failed("ok"), self._passed("ok")]) == RerunOutcome.FLAKY

    def test_result_of_failed_attempts_is_a_fail_with_the_last_failed_then(self) -> None:
        last = ScriptAttempt(scenario=self.SCENARIO, passed=False, failed_then=2, outcome="x")
        result = ScriptRerunner(ScriptedRunner({})).result([self._failed(), last])

        assert result.id == self.SCENARIO
        assert result.status == ScriptStatus.FAIL
        assert result.attempts == 2
        assert result.failed_then == 2

    def test_result_of_mixed_attempts_is_flaky(self) -> None:
        result = ScriptRerunner(ScriptedRunner({})).result([self._failed(), self._passed()])

        assert result.status == ScriptStatus.FLAKY
        assert result.attempts == 2

    def test_result_of_passed_attempts_is_a_pass_without_failed_then(self) -> None:
        result = ScriptRerunner(ScriptedRunner({})).result([self._passed(), self._passed()])

        assert result.status == ScriptStatus.PASS
        assert result.failed_then is None

    def test_result_evidence_is_the_sorted_union_of_the_attempts_evidence(self) -> None:
        attempts = [self._failed(evidence=["b.png", "a.png"]), self._passed(evidence=["a.png", "c.png"])]

        result = ScriptRerunner(ScriptedRunner({})).result(attempts)

        assert result.evidence == ["a.png", "b.png", "c.png"]

    def test_three_failures_out_of_three_are_a_real_failure(self) -> None:
        runner = ScriptedRunner({self.SCENARIO: [self._failed(), self._failed()]})

        rerun = asyncio.run(ScriptRerunner(runner).rerun(self._failed()))

        assert rerun.outcome == RerunOutcome.REAL_FAILURE
        assert rerun.result.status == ScriptStatus.FAIL
        assert rerun.result.attempts == 3
        assert len(rerun.attempts) == 3
        assert runner.restores == 2
        assert runner.played == [self.SCENARIO, self.SCENARIO]

    def test_a_pass_with_another_outcome_is_intermittent(self) -> None:
        runner = ScriptedRunner({self.SCENARIO: [self._passed("ok"), self._passed("ok")]})

        rerun = asyncio.run(ScriptRerunner(runner).rerun(self._failed("out of stock")))

        assert rerun.outcome == RerunOutcome.INTERMITTENT
        assert rerun.result.status == ScriptStatus.FLAKY

    def test_a_pass_with_the_same_outcome_is_flaky(self) -> None:
        runner = ScriptedRunner({self.SCENARIO: [self._passed("ok"), self._passed("ok")]})

        rerun = asyncio.run(ScriptRerunner(runner).rerun(self._failed("ok")))

        assert rerun.outcome == RerunOutcome.FLAKY
        assert rerun.result.status == ScriptStatus.FLAKY

    def test_the_first_attempt_leads_the_attempts(self) -> None:
        first = self._failed("first")
        runner = ScriptedRunner({self.SCENARIO: [self._failed("second"), self._failed("third")]})

        rerun = asyncio.run(ScriptRerunner(runner).rerun(first))

        assert [attempt.outcome for attempt in rerun.attempts] == ["first", "second", "third"]

    def test_with_no_retries_nothing_is_replayed(self) -> None:
        runner = ScriptedRunner({})

        rerun = asyncio.run(ScriptRerunner(runner, retries=0).rerun(self._failed()))

        assert runner.restores == 0
        assert runner.played == []
        assert rerun.result.attempts == 1
        assert rerun.outcome == RerunOutcome.REAL_FAILURE

    def test_reproduce_returns_none_when_the_script_passes(self) -> None:
        runner = ScriptedRunner({self.SCENARIO: [self._passed()]})

        assert asyncio.run(ScriptRerunner(runner).reproduce(self.SCENARIO)) is None
        assert runner.restores == 1
        assert runner.played == [self.SCENARIO]

    def test_reproduce_reruns_a_failure_in_full(self) -> None:
        runner = ScriptedRunner({self.SCENARIO: [self._failed(), self._failed(), self._failed()]})

        rerun = asyncio.run(ScriptRerunner(runner).reproduce(self.SCENARIO))

        assert rerun is not None
        assert rerun.outcome == RerunOutcome.REAL_FAILURE
        assert rerun.result.attempts == 3
        assert runner.restores == 3
        assert runner.played == [self.SCENARIO] * 3

    def test_a_restore_failure_propagates(self) -> None:
        runner = ScriptedRunner({}, restorable=False)

        with pytest.raises(SEVerdictRestoreFailed):
            asyncio.run(ScriptRerunner(runner).rerun(self._failed()))

    def test_a_restore_failure_propagates_from_reproduce(self) -> None:
        runner = ScriptedRunner({}, restorable=False)

        with pytest.raises(SEVerdictRestoreFailed):
            asyncio.run(ScriptRerunner(runner).reproduce(self.SCENARIO))
