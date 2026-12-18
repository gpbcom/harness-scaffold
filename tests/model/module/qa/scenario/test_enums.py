from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Set, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.scenario.enums import ScenarioKind, ScenarioOracle, ScenarioStatus


class TestEnums:
    def test_the_kinds_have_their_values(self) -> None:
        assert ScenarioKind.RULE.value == "rule"
        assert ScenarioKind.JOURNEY.value == "journey"
        assert ScenarioKind.UX.value == "ux"
        assert ScenarioKind.UPGRADE.value == "upgrade"

    def test_the_oracles_have_their_values(self) -> None:
        assert ScenarioOracle.EXACT.value == "exact"
        assert ScenarioOracle.INVARIANT.value == "invariant"
        assert ScenarioOracle.STATE.value == "state"
        assert ScenarioOracle.PERMISSION.value == "permission"
        assert ScenarioOracle.DOCUMENT.value == "document"
        assert ScenarioOracle.JUDGE.value == "judge"

    def test_the_statuses_have_their_values(self) -> None:
        assert ScenarioStatus.DRAFT.value == "draft"
        assert ScenarioStatus.CANDIDATE.value == "candidate"
        assert ScenarioStatus.ACCEPTED.value == "accepted"
        assert ScenarioStatus.RETIRED.value == "retired"

    @pytest.mark.parametrize(
        ("enum", "values"),
        [
            (ScenarioKind, {"rule", "journey", "ux", "upgrade"}),
            (ScenarioOracle, {"exact", "invariant", "state", "permission", "document", "judge"}),
            (ScenarioStatus, {"draft", "candidate", "accepted", "retired"}),
        ],
    )
    def test_each_enum_has_exactly_its_pinned_members(self, enum: Type[StrEnum], values: Set[str]) -> None:
        assert {member.value for member in enum} == values
        assert len(enum.__members__) == len(values)

    def test_a_member_is_built_from_its_value(self) -> None:
        assert ScenarioKind("ux") is ScenarioKind.UX
        assert ScenarioOracle("judge") is ScenarioOracle.JUDGE
        assert ScenarioStatus("accepted") is ScenarioStatus.ACCEPTED

    def test_a_member_equals_its_value_string(self) -> None:
        assert ScenarioStatus.DRAFT == "draft"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="manual"):
            ScenarioKind("manual")
