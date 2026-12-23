from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome


class TestEnums:
    def test_application_shot_outcome_members_and_values(self) -> None:
        assert {member.name: member.value for member in ApplicationShotOutcome} == {
            "FAILED": "failed",
            "NOT_CAPTURED": "not-captured",
            "NOT_REACHED": "not-reached",
            "REFUSED": "refused",
            "TAKEN": "taken",
            "UNCHANGED": "unchanged",
        }

    def test_application_shot_outcome_values_are_unique(self) -> None:
        values = [member.value for member in ApplicationShotOutcome.__members__.values()]
        assert len(set(values)) == len(values)

    @pytest.mark.parametrize("outcome", list(ApplicationShotOutcome))
    def test_no_application_shot_outcome_value_holds_an_underscore(self, outcome: ApplicationShotOutcome) -> None:
        assert "_" not in outcome.value
