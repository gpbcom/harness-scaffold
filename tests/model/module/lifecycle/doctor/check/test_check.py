from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.check.exception import (
    SEDoctorCheckInvalidDetail,
    SEDoctorCheckInvalidFix,
    SEDoctorCheckInvalidSection,
    SEDoctorCheckInvalidStatus,
    SEDoctorCheckInvalidSubject,
    SEInvalidDoctorCheckException,
)

Values = Dict[str, Optional[JsonValue]]


class TestDoctorCheck:
    @pytest.fixture
    def values(self) -> Values:
        return {"section": "drift", "status": "ok", "subject": "claude-code", "detail": "in sync"}

    def test_defaults(self, values: Values) -> None:
        check = DoctorCheck.model_validate(values)
        assert check.fix is None
        assert DoctorCheck.model_fields["section"].is_required()
        assert DoctorCheck.model_fields["status"].is_required()
        assert DoctorCheck.model_fields["subject"].is_required()
        assert DoctorCheck.model_fields["detail"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        values.update({"status": "warn", "subject": " overrides ", "detail": " one stale ", "fix": " hs update "})
        check = DoctorCheck.model_validate(values)
        assert check.section is CheckSection.DRIFT
        assert check.status is CheckStatus.WARN
        assert check.subject == "overrides"
        assert check.detail == "one stale"
        assert check.fix == "hs update"

    def test_members_are_accepted_as_well_as_values(self, values: Values) -> None:
        values.update({"section": CheckSection.BOTH_SCOPES, "status": CheckStatus.INFO})
        check = DoctorCheck.model_validate(values)
        assert check.section is CheckSection.BOTH_SCOPES
        assert check.status is CheckStatus.INFO

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["fix"] = None
        assert DoctorCheck.model_validate(values).fix is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("section", "storage", SEDoctorCheckInvalidSection),
            ("section", None, SEDoctorCheckInvalidSection),
            ("section", 3, SEDoctorCheckInvalidSection),
            ("status", "FAIL!", SEDoctorCheckInvalidStatus),
            ("status", None, SEDoctorCheckInvalidStatus),
            ("status", True, SEDoctorCheckInvalidStatus),
            ("subject", "", SEDoctorCheckInvalidSubject),
            ("subject", "   ", SEDoctorCheckInvalidSubject),
            ("subject", None, SEDoctorCheckInvalidSubject),
            ("subject", 4, SEDoctorCheckInvalidSubject),
            ("detail", "", SEDoctorCheckInvalidDetail),
            ("detail", "  ", SEDoctorCheckInvalidDetail),
            ("detail", None, SEDoctorCheckInvalidDetail),
            ("detail", False, SEDoctorCheckInvalidDetail),
            ("fix", "", SEDoctorCheckInvalidFix),
            ("fix", "   ", SEDoctorCheckInvalidFix),
            ("fix", 5, SEDoctorCheckInvalidFix),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: Optional[JsonValue], exception: Type[SEInvalidDoctorCheckException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            DoctorCheck.model_validate(values)

    def test_every_exception_is_a_doctor_check_exception(self) -> None:
        for exception in (
            SEDoctorCheckInvalidDetail,
            SEDoctorCheckInvalidFix,
            SEDoctorCheckInvalidSection,
            SEDoctorCheckInvalidStatus,
            SEDoctorCheckInvalidSubject,
        ):
            assert issubclass(exception, SEInvalidDoctorCheckException)

    def test_an_error_carries_a_cause_and_an_action(self, values: Values) -> None:
        values["detail"] = ""
        with pytest.raises(SEDoctorCheckInvalidDetail) as caught:
            DoctorCheck.model_validate(values)
        assert caught.value.cause
        assert caught.value.action

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            DoctorCheck.model_validate(values)

    def test_a_check_is_frozen(self, values: Values) -> None:
        check = DoctorCheck.model_validate(values)
        with pytest.raises(ValidationError):
            check.detail = "changed"

    def test_round_trip(self, values: Values) -> None:
        values["fix"] = "hs update"
        check = DoctorCheck.model_validate(values)
        assert DoctorCheck.model_validate(check.model_dump(mode="json")) == check
