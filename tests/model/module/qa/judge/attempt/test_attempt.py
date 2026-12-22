from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.attempt.exception import (
    SEInvalidScriptAttemptException,
    SEScriptAttemptFailedThenMismatch,
    SEScriptAttemptInvalidEvidence,
    SEScriptAttemptInvalidFailedThen,
    SEScriptAttemptInvalidOutcome,
    SEScriptAttemptInvalidPassed,
    SEScriptAttemptInvalidScenario,
)


def an_attempt(**changes: JsonValue) -> ScriptAttempt:
    data: Dict[str, JsonValue] = {"scenario": "sc-login", "passed": True, "outcome": "logged-in"}
    data.update(changes)
    return ScriptAttempt.model_validate(data)


class TestScriptAttempt:
    def test_defaults(self) -> None:
        attempt = an_attempt()
        assert (attempt.failed_then, attempt.evidence) == (None, [])

    def test_full_valid_construction(self) -> None:
        attempt = ScriptAttempt(
            scenario="sc-login",
            passed=False,
            failed_then=1,
            outcome="error-page",
            evidence=["runs/a/shot.png"],
        )
        assert (attempt.scenario, attempt.passed, attempt.failed_then, attempt.outcome, attempt.evidence) == (
            "sc-login",
            False,
            1,
            "error-page",
            ["runs/a/shot.png"],
        )

    def test_none_becomes_the_default(self) -> None:
        attempt = an_attempt(evidence=None, failed_then=None)
        assert (attempt.evidence, attempt.failed_then) == ([], None)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("scenario", SEScriptAttemptInvalidScenario),
            ("passed", SEScriptAttemptInvalidPassed),
            ("outcome", SEScriptAttemptInvalidOutcome),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_attempt(**{field: None})

    @pytest.mark.parametrize("field", ["scenario", "passed", "outcome"])
    def test_a_missing_key_is_located_at_its_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"scenario": "sc-login", "passed": True, "outcome": "logged-in"}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ScriptAttempt.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("scenario", "", SEScriptAttemptInvalidScenario),
            ("scenario", "has space", SEScriptAttemptInvalidScenario),
            ("scenario", 3, SEScriptAttemptInvalidScenario),
            ("passed", "true", SEScriptAttemptInvalidPassed),
            ("passed", 1, SEScriptAttemptInvalidPassed),
            ("passed", 0, SEScriptAttemptInvalidPassed),
            ("outcome", "", SEScriptAttemptInvalidOutcome),
            ("outcome", "   ", SEScriptAttemptInvalidOutcome),
            ("outcome", 3, SEScriptAttemptInvalidOutcome),
            ("failed_then", -1, SEScriptAttemptInvalidFailedThen),
            ("failed_then", True, SEScriptAttemptInvalidFailedThen),
            ("failed_then", "1", SEScriptAttemptInvalidFailedThen),
            ("evidence", "a/b.png", SEScriptAttemptInvalidEvidence),
            ("evidence", [""], SEScriptAttemptInvalidEvidence),
            ("evidence", ["a\\b.png"], SEScriptAttemptInvalidEvidence),
            ("evidence", ["/a/b.png"], SEScriptAttemptInvalidEvidence),
            ("evidence", ["a/../b.png"], SEScriptAttemptInvalidEvidence),
            ("evidence", [3], SEScriptAttemptInvalidEvidence),
            ("failed_then", 1, SEScriptAttemptFailedThenMismatch),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_attempt(**{field: bad})

    def test_the_scenario_and_the_outcome_are_stripped(self) -> None:
        attempt = an_attempt(scenario=" sc-login ", outcome="  logged-in  ")
        assert (attempt.scenario, attempt.outcome) == ("sc-login", "logged-in")

    def test_a_failed_attempt_needs_the_then_that_failed(self) -> None:
        with pytest.raises(SEScriptAttemptFailedThenMismatch):
            an_attempt(passed=False)

    def test_a_failed_attempt_with_its_then_is_valid(self) -> None:
        assert an_attempt(passed=False, failed_then=0).failed_then == 0

    def test_a_passed_attempt_refuses_a_then(self) -> None:
        with pytest.raises(SEScriptAttemptFailedThenMismatch):
            an_attempt(passed=True, failed_then=0)

    def test_the_failed_then_key_is_read_in_kebab_case(self) -> None:
        assert an_attempt(passed=False, **{"failed-then": 2}).failed_then == 2

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_attempt(colour="red")

    @pytest.mark.parametrize(
        "exception",
        [
            SEScriptAttemptFailedThenMismatch,
            SEScriptAttemptInvalidEvidence,
            SEScriptAttemptInvalidFailedThen,
            SEScriptAttemptInvalidOutcome,
            SEScriptAttemptInvalidPassed,
            SEScriptAttemptInvalidScenario,
        ],
    )
    def test_each_attempt_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScriptAttemptException)
        assert issubclass(SEInvalidScriptAttemptException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        attempt = an_attempt(passed=False, failed_then=2, evidence=["a/b.png"])
        dumped = attempt.model_dump(by_alias=True)
        assert "failed-then" in dumped
        assert ScriptAttempt.model_validate(dumped) == attempt
        assert ScriptAttempt.model_validate_json(attempt.model_dump_json(by_alias=True)) == attempt
