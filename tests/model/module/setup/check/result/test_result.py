from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.exception import (
    SECheckResultInvalidDetail,
    SECheckResultInvalidName,
    SECheckResultInvalidRequired,
    SECheckResultInvalidStatus,
    SEInvalidCheckResultException,
)
from hscaffold.model.module.setup.check.result.result import CheckResult


class TestCheckResult:
    def test_defaults(self) -> None:
        result = CheckResult.model_validate({"name": "git", "status": "ok"})
        assert result.status is CheckStatus.OK
        assert result.detail == ""
        assert result.required is True

    def test_full_valid_construction(self) -> None:
        result = CheckResult(name=" uv ", status=CheckStatus.WARN, detail=" old version ", required=False)
        assert result.name == "uv"
        assert result.status is CheckStatus.WARN
        assert result.detail == "old version"
        assert result.required is False

    def test_none_becomes_the_default(self) -> None:
        result = CheckResult.model_validate({"name": "git", "status": "fail", "detail": None, "required": None})
        assert result.detail == ""
        assert result.required is True

    @pytest.mark.parametrize("name", ["git", " git ", "python 3.13"])
    def test_a_good_name_is_accepted(self, name: str) -> None:
        assert CheckResult.model_validate({"name": name, "status": "ok"}).name == name.strip()

    @pytest.mark.parametrize("status", ["fail", "ok", "warn", CheckStatus.FAIL])
    def test_a_good_status_is_accepted(self, status: str) -> None:
        assert CheckResult.model_validate({"name": "git", "status": status}).status == CheckStatus(status)

    @pytest.mark.parametrize("detail", ["", "  ", "found 2.4", " padded "])
    def test_a_good_detail_is_accepted(self, detail: str) -> None:
        assert CheckResult.model_validate({"name": "git", "status": "ok", "detail": detail}).detail == detail.strip()

    @pytest.mark.parametrize("required", [True, False])
    def test_a_good_required_is_accepted(self, required: bool) -> None:
        assert CheckResult.model_validate({"name": "git", "status": "ok", "required": required}).required is required

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("name", "", SECheckResultInvalidName),
            ("name", "   ", SECheckResultInvalidName),
            ("name", None, SECheckResultInvalidName),
            ("name", 5, SECheckResultInvalidName),
            ("status", "error", SECheckResultInvalidStatus),
            ("status", "OK", SECheckResultInvalidStatus),
            ("status", None, SECheckResultInvalidStatus),
            ("status", True, SECheckResultInvalidStatus),
            ("detail", 5, SECheckResultInvalidDetail),
            ("detail", ["a"], SECheckResultInvalidDetail),
            ("required", 1, SECheckResultInvalidRequired),
            ("required", "yes", SECheckResultInvalidRequired),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"name": "git", "status": "ok"}
        data[field] = value
        with pytest.raises(error):
            CheckResult.model_validate(data)

    def test_a_bad_value_is_an_invalid_check_result_exception(self) -> None:
        with pytest.raises(SEInvalidCheckResultException):
            CheckResult.model_validate({"name": "", "status": "ok"})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CheckResult.model_validate({"name": "git", "status": "ok", "extra": 1})

    def test_a_result_is_frozen(self) -> None:
        result = CheckResult(name="git", status=CheckStatus.OK)
        with pytest.raises(ValidationError):
            result.name = "other"

    def test_round_trip(self) -> None:
        result = CheckResult(name="git", status=CheckStatus.WARN, detail="old", required=False)
        assert CheckResult.model_validate(result.model_dump()) == result
        assert CheckResult.model_validate_json(result.model_dump_json()) == result
