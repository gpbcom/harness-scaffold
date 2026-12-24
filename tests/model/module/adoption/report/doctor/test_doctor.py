from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.report.doctor.doctor import ReportDoctor
from hscaffold.model.module.adoption.report.doctor.exception import (
    SEInvalidReportDoctorException,
    SEReportDoctorInvalidFailing,
    SEReportDoctorInvalidPassed,
    SEReportDoctorInvalidProblems,
    SEReportDoctorInvalidWarnings,
)

FAILING = "hooks: Run hscaffold doctor again."


class TestReportDoctor:
    def valid(self) -> Dict[str, JsonValue]:
        return {"passed": True}

    def test_defaults(self) -> None:
        doctor = ReportDoctor.model_validate(self.valid())

        assert doctor.passed is True
        assert doctor.problems == 0
        assert doctor.warnings == 0
        assert doctor.failing == []
        assert ReportDoctor.PROBLEMS_MIN == 0
        assert ReportDoctor.WARNINGS_MIN == 0

    def test_full_valid_construction(self) -> None:
        doctor = ReportDoctor.model_validate(
            {"passed": False, "problems": 1, "warnings": 2, "failing": [f"  {FAILING}  "]}
        )

        assert doctor.passed is False
        assert doctor.problems == 1
        assert doctor.warnings == 2
        assert doctor.failing == [FAILING]

    def test_a_passed_run_may_have_warnings(self) -> None:
        assert ReportDoctor.model_validate({"passed": True, "warnings": 3}).warnings == 3

    @pytest.mark.parametrize("field", ["problems", "warnings", "failing"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        reference = ReportDoctor.model_validate(data)
        data[field] = None

        assert ReportDoctor.model_validate(data) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("passed", None, SEReportDoctorInvalidPassed),
            ("passed", "", SEReportDoctorInvalidPassed),
            ("passed", "yes", SEReportDoctorInvalidPassed),
            ("passed", 1, SEReportDoctorInvalidPassed),
            ("problems", -1, SEReportDoctorInvalidProblems),
            ("problems", True, SEReportDoctorInvalidProblems),
            ("problems", "many", SEReportDoctorInvalidProblems),
            ("warnings", -1, SEReportDoctorInvalidWarnings),
            ("warnings", False, SEReportDoctorInvalidWarnings),
            ("warnings", 1.5, SEReportDoctorInvalidWarnings),
            ("failing", FAILING, SEReportDoctorInvalidFailing),
            ("failing", [""], SEReportDoctorInvalidFailing),
            ("failing", ["   "], SEReportDoctorInvalidFailing),
            ("failing", [5], SEReportDoctorInvalidFailing),
            ("problems", 1, SEReportDoctorInvalidPassed),
            ("failing", [FAILING], SEReportDoctorInvalidPassed),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception) as caught:
            ReportDoctor.model_validate(data)

        assert isinstance(caught.value, SEInvalidReportDoctorException)

    def test_a_missing_passed_key_is_a_validation_error_naming_it(self) -> None:
        with pytest.raises(ValidationError, match="passed"):
            ReportDoctor.model_validate({})

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ReportDoctor.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        doctor = ReportDoctor.model_validate(self.valid())

        with pytest.raises(ValidationError):
            doctor.passed = False

    def test_round_trip(self) -> None:
        data: Dict[str, JsonValue] = {"passed": False, "problems": 1, "warnings": 0, "failing": [FAILING]}
        doctor = ReportDoctor.model_validate(data)

        written = doctor.model_dump(by_alias=True)

        assert written == data
        assert ReportDoctor.model_validate(written) == doctor
        assert ReportDoctor.model_validate_json(doctor.model_dump_json(by_alias=True)) == doctor
