from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.run.check.exception import (
    SECheckRunInvalidAddress,
    SECheckRunInvalidName,
    SECheckRunInvalidRunAt,
    SECheckRunInvalidState,
)
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class TestCheckRun:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"name": "ci"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        check = CheckRun.model_validate(values)
        assert check.name == "ci"
        assert check.state == CheckState.PENDING
        assert check.address is None
        assert check.run_at is None

    def test_full_valid_construction(self) -> None:
        check = CheckRun.model_validate(
            {
                "name": "  ci ",
                "state": "success",
                "address": " https://example.com/run/1 ",
                "run_at": "2026-01-02T03:04:05",
            }
        )
        assert check.name == "ci"
        assert check.state == CheckState.SUCCESS
        assert check.address == "https://example.com/run/1"
        assert check.run_at == datetime(2026, 1, 2, 3, 4, 5)

    def test_a_state_member_and_a_datetime_are_accepted(self) -> None:
        check = CheckRun(name="ci", state=CheckState.FAILURE, run_at=datetime(2026, 1, 2))
        assert check.state == CheckState.FAILURE
        assert check.run_at == datetime(2026, 1, 2)

    @pytest.mark.parametrize(
        ("field", "default"),
        [("state", CheckState.PENDING), ("address", None), ("run_at", None)],
    )
    def test_none_becomes_the_default(
        self, values: Dict[str, JsonValue], field: str, default: Optional[CheckState]
    ) -> None:
        values[field] = None
        check = CheckRun.model_validate(values)
        assert getattr(check, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SECheckRunInvalidName),
            ("name", "", SECheckRunInvalidName),
            ("name", "   ", SECheckRunInvalidName),
            ("name", 3, SECheckRunInvalidName),
            ("state", "done", SECheckRunInvalidState),
            ("state", 3, SECheckRunInvalidState),
            ("address", "", SECheckRunInvalidAddress),
            ("address", "  ", SECheckRunInvalidAddress),
            ("address", 3, SECheckRunInvalidAddress),
            ("run_at", "yesterday", SECheckRunInvalidRunAt),
            ("run_at", 3, SECheckRunInvalidRunAt),
            ("run_at", "", SECheckRunInvalidRunAt),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            CheckRun.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            CheckRun.model_validate(values)

    def test_round_trip(self) -> None:
        check = CheckRun.model_validate(
            {"name": "ci", "state": "failure", "address": "https://example.com", "run_at": "2026-01-02T03:04:05"}
        )
        assert CheckRun.model_validate(check.model_dump(mode="json")) == check

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises((ValidationError, SECheckRunInvalidName)):
            CheckRun.model_validate({})
