from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.exception import (
    SEInvalidScriptResultException,
    SEScriptResultFailedThenMismatch,
    SEScriptResultInvalidAttempts,
    SEScriptResultInvalidEvidence,
    SEScriptResultInvalidFailedThen,
    SEScriptResultInvalidId,
    SEScriptResultInvalidStatus,
)
from hscaffold.model.module.qa.verdict.result.result import ScriptResult


def a_result(**changes: JsonValue) -> ScriptResult:
    data: Dict[str, JsonValue] = {"id": "sc-login", "status": "pass", "attempts": 1}
    data.update(changes)
    return ScriptResult.model_validate(data)


class TestScriptResult:
    def test_defaults(self) -> None:
        result = a_result()
        assert (result.failed_then, result.evidence) == (None, [])

    @pytest.mark.parametrize("field", ["id", "status", "attempts"])
    def test_a_missing_key_is_located_at_the_kebab_case_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"id": "sc-login", "status": "pass", "attempts": 1}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ScriptResult.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        result = ScriptResult(
            id="sc-login",
            status=ScriptStatus.FAIL,
            attempts=2,
            failed_then=1,
            evidence=["runs/a/shot.png"],
        )
        assert (result.id, result.status, result.attempts, result.failed_then, result.evidence) == (
            "sc-login",
            ScriptStatus.FAIL,
            2,
            1,
            ["runs/a/shot.png"],
        )

    def test_the_failed_then_key_is_read_in_kebab_case(self) -> None:
        assert a_result(status="fail", **{"failed-then": 0}).failed_then == 0

    def test_none_becomes_the_default(self) -> None:
        result = a_result(evidence=None, failed_then=None)
        assert (result.evidence, result.failed_then) == ([], None)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEScriptResultInvalidId),
            ("status", SEScriptResultInvalidStatus),
            ("attempts", SEScriptResultInvalidAttempts),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_result(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SEScriptResultInvalidId),
            ("id", "has space", SEScriptResultInvalidId),
            ("id", 3, SEScriptResultInvalidId),
            ("status", "unknown", SEScriptResultInvalidStatus),
            ("status", "", SEScriptResultInvalidStatus),
            ("status", 3, SEScriptResultInvalidStatus),
            ("attempts", 0, SEScriptResultInvalidAttempts),
            ("attempts", -1, SEScriptResultInvalidAttempts),
            ("attempts", True, SEScriptResultInvalidAttempts),
            ("attempts", "2", SEScriptResultInvalidAttempts),
            ("failed_then", -1, SEScriptResultInvalidFailedThen),
            ("failed_then", True, SEScriptResultInvalidFailedThen),
            ("failed_then", "1", SEScriptResultInvalidFailedThen),
            ("evidence", "a/b.png", SEScriptResultInvalidEvidence),
            ("evidence", [""], SEScriptResultInvalidEvidence),
            ("evidence", ["a\\b.png"], SEScriptResultInvalidEvidence),
            ("evidence", ["/a/b.png"], SEScriptResultInvalidEvidence),
            ("evidence", ["a/../b.png"], SEScriptResultInvalidEvidence),
            ("evidence", [3], SEScriptResultInvalidEvidence),
            ("failed_then", 1, SEScriptResultFailedThenMismatch),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_result(**{field: bad})

    def test_a_failed_script_needs_the_then_that_failed(self) -> None:
        with pytest.raises(SEScriptResultFailedThenMismatch):
            a_result(status="fail")

    def test_a_failed_script_with_its_then_is_valid(self) -> None:
        assert a_result(status="fail", failed_then=0).failed_then == 0

    def test_a_flaky_script_needs_no_then(self) -> None:
        assert a_result(status="flaky", attempts=3).failed_then is None

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEScriptResultFailedThenMismatch) as caught:
            a_result(status="fail")
        assert "failed-then" in str(caught.value)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_result(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_result().attempts = 2

    @pytest.mark.parametrize(
        "exception",
        [
            SEScriptResultFailedThenMismatch,
            SEScriptResultInvalidAttempts,
            SEScriptResultInvalidEvidence,
            SEScriptResultInvalidFailedThen,
            SEScriptResultInvalidId,
            SEScriptResultInvalidStatus,
        ],
    )
    def test_each_result_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScriptResultException)
        assert issubclass(SEInvalidScriptResultException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = a_result(status="fail", failed_then=2, evidence=["a/b.png"])
        dumped = result.model_dump(by_alias=True)
        assert "failed-then" in dumped
        assert ScriptResult.model_validate(dumped) == result
        assert ScriptResult.model_validate_json(result.model_dump_json(by_alias=True)) == result
