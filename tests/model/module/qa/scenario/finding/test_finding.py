from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.scenario.finding.exception import (
    SEInvalidScenarioFindingException,
    SEScenarioFindingInvalidKind,
    SEScenarioFindingInvalidQuestion,
    SEScenarioFindingInvalidScenarios,
    SEScenarioFindingInvalidSpecId,
)
from hscaffold.model.module.qa.scenario.finding.finding import ScenarioFinding


def a_finding_data() -> Dict[str, JsonValue]:
    return {
        "kind": "ambiguity",
        "spec-id": "UC-A1-04",
        "scenarios": ["SC-1.4-TECH-0042"],
        "question": "Is a closed order refused for every user?",
    }


def a_finding(**changes: JsonValue) -> ScenarioFinding:
    data = a_finding_data()
    data.update(changes)
    return ScenarioFinding.model_validate(data)


class TestScenarioFinding:
    def test_defaults(self) -> None:
        data = a_finding_data()
        del data["scenarios"]
        assert ScenarioFinding.model_validate(data).scenarios == []

    def test_full_valid_construction(self) -> None:
        finding = ScenarioFinding(
            kind=FindingKind.AMBIGUITY,
            spec_id="UC-A1-04",
            scenarios=["SC-2", "SC-1"],
            question=" Is a closed order refused? ",
        )
        assert finding.kind == FindingKind.AMBIGUITY
        assert finding.spec_id == "UC-A1-04"
        assert finding.scenarios == ["SC-1", "SC-2"]
        assert finding.question == "Is a closed order refused?"

    def test_none_becomes_the_default(self) -> None:
        assert a_finding(scenarios=None).scenarios == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "not-a-kind", SEScenarioFindingInvalidKind),
            ("kind", 3, SEScenarioFindingInvalidKind),
            ("kind", None, SEScenarioFindingInvalidKind),
            ("spec-id", "not an id", SEScenarioFindingInvalidSpecId),
            ("spec-id", "", SEScenarioFindingInvalidSpecId),
            ("spec-id", 3, SEScenarioFindingInvalidSpecId),
            ("spec-id", None, SEScenarioFindingInvalidSpecId),
            ("scenarios", "SC-1", SEScenarioFindingInvalidScenarios),
            ("scenarios", ["has space"], SEScenarioFindingInvalidScenarios),
            ("scenarios", ["SC-1", "SC-1"], SEScenarioFindingInvalidScenarios),
            ("scenarios", [3], SEScenarioFindingInvalidScenarios),
            ("question", "", SEScenarioFindingInvalidQuestion),
            ("question", "   ", SEScenarioFindingInvalidQuestion),
            ("question", 3, SEScenarioFindingInvalidQuestion),
            ("question", None, SEScenarioFindingInvalidQuestion),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    def test_the_scenario_ids_come_back_sorted(self) -> None:
        assert a_finding(scenarios=["SC-3", "SC-1", "SC-2"]).scenarios == ["SC-1", "SC-2", "SC-3"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().question = "Another?"

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioFindingInvalidKind,
            SEScenarioFindingInvalidQuestion,
            SEScenarioFindingInvalidScenarios,
            SEScenarioFindingInvalidSpecId,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScenarioFindingException)
        assert issubclass(SEInvalidScenarioFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_finding()
        dumped = finding.model_dump(by_alias=True)
        assert "spec-id" in dumped
        assert ScenarioFinding.model_validate(dumped) == finding
        assert ScenarioFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
