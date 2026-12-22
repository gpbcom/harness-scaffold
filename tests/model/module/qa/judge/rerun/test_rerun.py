from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.enums import RerunOutcome
from hscaffold.model.module.qa.judge.rerun.exception import (
    SEInvalidScriptRerunException,
    SEScriptRerunAttemptsMismatch,
    SEScriptRerunInvalidAttempts,
    SEScriptRerunInvalidOutcome,
    SEScriptRerunInvalidResult,
    SEScriptRerunOutcomeMismatch,
)
from hscaffold.model.module.qa.judge.rerun.rerun import ScriptRerun
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.result import ScriptResult


def a_failed_result(**changes: JsonValue) -> JsonValue:
    data: Dict[str, JsonValue] = {"id": "sc-login", "status": "fail", "attempts": 3, "failed-then": 0}
    data.update(changes)
    return data


def a_flaky_result(**changes: JsonValue) -> JsonValue:
    data: Dict[str, JsonValue] = {"id": "sc-login", "status": "flaky", "attempts": 3}
    data.update(changes)
    return data


def some_attempts(*passed: bool) -> List[JsonValue]:
    attempts: List[JsonValue] = []
    for did_pass in passed:
        attempt: Dict[str, JsonValue] = {"scenario": "sc-login", "passed": did_pass, "outcome": "logged-in"}
        if not did_pass:
            attempt["failed-then"] = 0
        attempts.append(attempt)
    return attempts


def a_rerun(**changes: JsonValue) -> ScriptRerun:
    data: Dict[str, JsonValue] = {
        "result": a_failed_result(),
        "attempts": some_attempts(False, False, False),
        "outcome": "real-failure",
    }
    data.update(changes)
    return ScriptRerun.model_validate(data)


class TestScriptRerun:
    def test_defaults(self) -> None:
        rerun = a_rerun()
        assert (len(rerun.attempts), rerun.outcome) == (3, RerunOutcome.REAL_FAILURE)

    def test_full_valid_construction(self) -> None:
        result = ScriptResult(id="sc-login", status=ScriptStatus.FLAKY, attempts=2)
        attempts = [
            ScriptAttempt(scenario="sc-login", passed=False, failed_then=0, outcome="error"),
            ScriptAttempt(scenario="sc-login", passed=True, outcome="logged-in"),
        ]
        rerun = ScriptRerun(result=result, attempts=attempts, outcome=RerunOutcome.FLAKY)
        assert (rerun.result, rerun.attempts, rerun.outcome) == (result, attempts, RerunOutcome.FLAKY)

    def test_mappings_become_models_and_none_has_no_default(self) -> None:
        rerun = a_rerun()
        assert isinstance(rerun.result, ScriptResult)
        assert all(isinstance(attempt, ScriptAttempt) for attempt in rerun.attempts)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("result", SEScriptRerunInvalidResult),
            ("attempts", SEScriptRerunInvalidAttempts),
            ("outcome", SEScriptRerunInvalidOutcome),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_rerun(**{field: None})

    @pytest.mark.parametrize("field", ["result", "attempts", "outcome"])
    def test_a_missing_key_is_located_at_its_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "result": a_failed_result(),
            "attempts": some_attempts(False, False, False),
            "outcome": "real-failure",
        }
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ScriptRerun.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("result", "sc-login", SEScriptRerunInvalidResult),
            ("result", 3, SEScriptRerunInvalidResult),
            ("result", {"id": "has space", "status": "fail", "attempts": 3}, SEScriptRerunInvalidResult),
            ("attempts", [], SEScriptRerunInvalidAttempts),
            ("attempts", "none", SEScriptRerunInvalidAttempts),
            ("attempts", [3], SEScriptRerunInvalidAttempts),
            ("attempts", [{"scenario": "sc-login"}], SEScriptRerunInvalidAttempts),
            ("outcome", "unknown", SEScriptRerunInvalidOutcome),
            ("outcome", "", SEScriptRerunInvalidOutcome),
            ("outcome", 3, SEScriptRerunInvalidOutcome),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_rerun(**{field: bad})

    def test_a_flaky_rerun_is_valid(self) -> None:
        rerun = a_rerun(result=a_flaky_result(), attempts=some_attempts(False, True, True), outcome="flaky")
        assert rerun.outcome is RerunOutcome.FLAKY

    def test_an_intermittent_rerun_is_valid(self) -> None:
        rerun = a_rerun(result=a_flaky_result(), attempts=some_attempts(False, True, True), outcome="intermittent")
        assert rerun.outcome is RerunOutcome.INTERMITTENT

    @pytest.mark.parametrize("count", [1, 2, 4])
    def test_a_number_of_attempts_that_differs_from_the_result_is_refused(self, count: int) -> None:
        with pytest.raises(SEScriptRerunAttemptsMismatch):
            a_rerun(attempts=some_attempts(*([False] * count)))

    def test_an_attempt_of_another_scenario_is_refused(self) -> None:
        attempts = some_attempts(False, False, False)
        attempts[1] = {"scenario": "sc-other", "passed": False, "outcome": "x", "failed-then": 0}
        with pytest.raises(SEScriptRerunAttemptsMismatch):
            a_rerun(attempts=attempts)

    @pytest.mark.parametrize("outcome", ["flaky", "intermittent"])
    def test_a_rerun_without_a_pass_cannot_be_flaky_or_intermittent(self, outcome: str) -> None:
        with pytest.raises(SEScriptRerunOutcomeMismatch):
            a_rerun(result=a_flaky_result(), outcome=outcome)

    def test_a_rerun_with_a_pass_cannot_be_a_real_failure(self) -> None:
        with pytest.raises(SEScriptRerunOutcomeMismatch):
            a_rerun(result=a_flaky_result(), attempts=some_attempts(False, True, False), outcome="real-failure")

    @pytest.mark.parametrize("outcome", ["flaky", "intermittent"])
    def test_a_flaky_outcome_needs_a_flaky_result(self, outcome: str) -> None:
        with pytest.raises(SEScriptRerunOutcomeMismatch):
            a_rerun(attempts=some_attempts(False, True, True), outcome=outcome)

    def test_a_real_failure_needs_a_failed_result(self) -> None:
        with pytest.raises(SEScriptRerunOutcomeMismatch):
            a_rerun(result=a_flaky_result())

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_rerun(colour="red")

    @pytest.mark.parametrize(
        "exception",
        [
            SEScriptRerunAttemptsMismatch,
            SEScriptRerunInvalidAttempts,
            SEScriptRerunInvalidOutcome,
            SEScriptRerunInvalidResult,
            SEScriptRerunOutcomeMismatch,
        ],
    )
    def test_each_rerun_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScriptRerunException)
        assert issubclass(SEInvalidScriptRerunException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        rerun = a_rerun(result=a_flaky_result(), attempts=some_attempts(False, True, True), outcome="flaky")
        dumped = rerun.model_dump(by_alias=True)
        assert ScriptRerun.model_validate(dumped) == rerun
        assert ScriptRerun.model_validate_json(rerun.model_dump_json(by_alias=True)) == rerun
