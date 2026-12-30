from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind


class TestEnums:
    def test_shaping_input_kind_has_its_members_with_kebab_case_values(self) -> None:
        assert {member.name: member.value for member in ShapingInputKind} == {
            "AGENT_PACK": "agent-pack",
            "CATALOGUE": "catalogue",
            "OVERRIDE": "override",
            "PERSONAL_VARIANT": "personal-variant",
            "WORKFLOW_PACK": "workflow-pack",
        }

    def test_shaping_input_kind_is_a_str_enum(self) -> None:
        assert issubclass(ShapingInputKind, StrEnum)

    def test_shaping_input_kind_values_are_unique(self) -> None:
        values = [member.value for member in ShapingInputKind]
        assert len(values) == len(set(values))

    def test_shaping_input_kind_values_hold_no_underscore(self) -> None:
        assert all("_" not in member.value for member in ShapingInputKind)
