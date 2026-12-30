from __future__ import annotations

# Standard library imports
import json
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.check.check import ClaimCheckResult
from hscaffold.model.engine.orchestrator.fix.check.exception import (
    SEClaimCheckResultInvalidOutput,
    SEClaimCheckResultInvalidPassed,
    SEInvalidClaimCheckResultException,
)


class TestClaimCheckResult:
    def test_defaults(self) -> None:
        result = ClaimCheckResult()

        assert result.passed is None
        assert result.output == ""

    def test_full_valid_construction(self) -> None:
        result = ClaimCheckResult(passed=False, output="  1 failed  ")

        assert result.passed is False
        assert result.output == "1 failed"

    @pytest.mark.parametrize("field", ["passed", "output"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert ClaimCheckResult.model_validate({field: None}) == ClaimCheckResult()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("passed", 1, SEClaimCheckResultInvalidPassed),
            ("passed", 0, SEClaimCheckResultInvalidPassed),
            ("passed", "true", SEClaimCheckResultInvalidPassed),
            ("passed", "", SEClaimCheckResultInvalidPassed),
            ("output", 5, SEClaimCheckResultInvalidOutput),
            ("output", True, SEClaimCheckResultInvalidOutput),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidClaimCheckResultException]
    ) -> None:
        with pytest.raises(exception):
            ClaimCheckResult.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ClaimCheckResult.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        result = ClaimCheckResult(passed=True, output="1 passed")

        assert json.loads(result.model_dump_json()) == {"passed": True, "output": "1 passed"}
        assert ClaimCheckResult.model_validate(result.model_dump()) == result
        assert ClaimCheckResult.model_validate_json(result.model_dump_json()) == result

    @pytest.mark.parametrize(("passed", "ran"), [(True, True), (False, True), (None, False)])
    def test_a_check_ran_when_it_passed_or_failed(self, passed: JsonValue, ran: bool) -> None:
        assert ClaimCheckResult.model_validate({"passed": passed}).ran is ran

    def test_a_result_is_frozen(self) -> None:
        result = ClaimCheckResult()

        with pytest.raises(ValidationError):
            result.passed = True

    def test_every_check_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidClaimCheckResultException, SEInvalidModelException)
        assert issubclass(SEClaimCheckResultInvalidOutput, SEInvalidClaimCheckResultException)
        assert issubclass(SEClaimCheckResultInvalidPassed, SEInvalidClaimCheckResultException)
