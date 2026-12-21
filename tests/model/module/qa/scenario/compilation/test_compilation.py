from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.scenario.compilation.compilation import ScenarioCompilation
from hscaffold.model.module.qa.scenario.compilation.exception import (
    SEInvalidScenarioCompilationException,
    SEScenarioCompilationFailedExceeded,
    SEScenarioCompilationInvalidAttempted,
    SEScenarioCompilationInvalidFailed,
    SEScenarioCompilationInvalidFindings,
    SEScenarioCompilationInvalidKept,
    SEScenarioCompilationInvalidNotYetDelivered,
    SEScenarioCompilationInvalidRelease,
    SEScenarioCompilationInvalidWritten,
)
from hscaffold.model.module.qa.scenario.finding.finding import ScenarioFinding


def a_finding_data() -> Dict[str, JsonValue]:
    return {
        "kind": "ambiguity",
        "spec-id": "UC-A1-04",
        "scenarios": ["SC-1.4-TECH-0042"],
        "question": "Is a closed order refused for every user?",
    }


def a_compilation(extra: Optional[Dict[str, JsonValue]] = None, **changes: JsonValue) -> ScenarioCompilation:
    data: Dict[str, JsonValue] = {"release": "1.4", "attempted": 4}
    data.update(extra or {})
    data.update(changes)
    return ScenarioCompilation.model_validate(data)


class TestScenarioCompilation:
    def test_defaults(self) -> None:
        compilation = ScenarioCompilation.model_validate({"release": "1.4"})
        assert compilation.attempted == 0
        assert compilation.written == []
        assert compilation.kept == []
        assert compilation.failed == []
        assert compilation.not_yet_delivered == []
        assert compilation.findings == []

    def test_full_valid_construction(self) -> None:
        compilation = ScenarioCompilation(
            release="1.4",
            attempted=4,
            written=["SC-2", "SC-1"],
            kept=["SC-9"],
            failed=["UC-A1-05"],
            not_yet_delivered=["UC-A1-06"],
            findings=[ScenarioFinding.model_validate(a_finding_data())],
        )
        assert compilation.release == "1.4"
        assert compilation.attempted == 4
        assert compilation.written == ["SC-1", "SC-2"]
        assert compilation.kept == ["SC-9"]
        assert compilation.failed == ["UC-A1-05"]
        assert compilation.not_yet_delivered == ["UC-A1-06"]
        assert compilation.findings[0].kind == FindingKind.AMBIGUITY

    @pytest.mark.parametrize("field", ["attempted", "written", "kept", "failed", "not-yet-delivered", "findings"])
    def test_none_becomes_the_default(self, field: str) -> None:
        compilation = a_compilation({field: None})
        assert compilation.attempted == (0 if field == "attempted" else 4)
        assert compilation.written == []
        assert compilation.findings == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("release", "", SEScenarioCompilationInvalidRelease),
            ("release", "1 4", SEScenarioCompilationInvalidRelease),
            ("release", 3, SEScenarioCompilationInvalidRelease),
            ("release", None, SEScenarioCompilationInvalidRelease),
            ("attempted", -1, SEScenarioCompilationInvalidAttempted),
            ("attempted", True, SEScenarioCompilationInvalidAttempted),
            ("attempted", "4", SEScenarioCompilationInvalidAttempted),
            ("attempted", 1.5, SEScenarioCompilationInvalidAttempted),
            ("written", "SC-1", SEScenarioCompilationInvalidWritten),
            ("written", ["has space"], SEScenarioCompilationInvalidWritten),
            ("written", ["SC-1", "SC-1"], SEScenarioCompilationInvalidWritten),
            ("written", [3], SEScenarioCompilationInvalidWritten),
            ("kept", "SC-1", SEScenarioCompilationInvalidKept),
            ("kept", ["has space"], SEScenarioCompilationInvalidKept),
            ("kept", ["SC-1", "SC-1"], SEScenarioCompilationInvalidKept),
            ("failed", "UC-A1-04", SEScenarioCompilationInvalidFailed),
            ("failed", ["not an id"], SEScenarioCompilationInvalidFailed),
            ("failed", ["UC-A1-04", "UC-A1-04"], SEScenarioCompilationInvalidFailed),
            ("not-yet-delivered", "UC-A1-04", SEScenarioCompilationInvalidNotYetDelivered),
            ("not-yet-delivered", ["not an id"], SEScenarioCompilationInvalidNotYetDelivered),
            ("not-yet-delivered", ["UC-A1-04", "UC-A1-04"], SEScenarioCompilationInvalidNotYetDelivered),
            ("findings", "ambiguity", SEScenarioCompilationInvalidFindings),
            ("findings", [3], SEScenarioCompilationInvalidFindings),
            ("findings", [{"kind": "ambiguity"}], SEScenarioCompilationInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_compilation({field: bad})

    def test_more_failed_ids_than_attempted_items_are_refused(self) -> None:
        with pytest.raises(SEScenarioCompilationFailedExceeded):
            a_compilation(attempted=1, failed=["UC-A1-04", "UC-A1-05"])

    def test_as_many_failed_ids_as_attempted_items_are_valid(self) -> None:
        assert a_compilation(attempted=2, failed=["UC-A1-04", "UC-A1-05"]).failed == ["UC-A1-04", "UC-A1-05"]

    def test_the_id_lists_come_back_sorted(self) -> None:
        compilation = a_compilation(
            written=["SC-3", "SC-1"],
            kept=["SC-6", "SC-5"],
            failed=["UC-A1-06", "UC-A1-05"],
            extra={"not-yet-delivered": ["UC-B1-02", "UC-B1-01"]},
        )
        assert compilation.written == ["SC-1", "SC-3"]
        assert compilation.kept == ["SC-5", "SC-6"]
        assert compilation.failed == ["UC-A1-05", "UC-A1-06"]
        assert compilation.not_yet_delivered == ["UC-B1-01", "UC-B1-02"]

    def test_the_failure_percentage_is_zero_for_no_attempt(self) -> None:
        assert a_compilation(attempted=0).failure_pct == 0.0

    def test_the_failure_percentage_of_one_failed_in_four_is_twenty_five(self) -> None:
        assert a_compilation(attempted=4, failed=["UC-A1-04"]).failure_pct == 25.0

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_compilation(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_compilation().attempted = 5

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioCompilationFailedExceeded,
            SEScenarioCompilationInvalidAttempted,
            SEScenarioCompilationInvalidFailed,
            SEScenarioCompilationInvalidFindings,
            SEScenarioCompilationInvalidKept,
            SEScenarioCompilationInvalidNotYetDelivered,
            SEScenarioCompilationInvalidRelease,
            SEScenarioCompilationInvalidWritten,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScenarioCompilationException)
        assert issubclass(SEInvalidScenarioCompilationException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        compilation = a_compilation(
            written=["SC-1"],
            failed=["UC-A1-05"],
            extra={"not-yet-delivered": ["UC-A1-06"], "findings": [a_finding_data()]},
        )
        dumped = compilation.model_dump(by_alias=True)
        assert "not-yet-delivered" in dumped
        assert ScenarioCompilation.model_validate(dumped) == compilation
        assert ScenarioCompilation.model_validate_json(compilation.model_dump_json(by_alias=True)) == compilation
