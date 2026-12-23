from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState


class TestEnums:
    def test_the_agent_line_states_are_pinned_in_order(self) -> None:
        assert [(state.name, state.value) for state in AgentLineState] == [
            ("RUNNING", "running"),
            ("WAITING", "waiting"),
            ("CAPPED", "capped"),
            ("DEADLOCKED", "deadlocked"),
            ("FAILED", "failed"),
            ("SILENT", "silent"),
            ("STOPPED", "stopped"),
        ]

    def test_every_value_is_kebab_case(self) -> None:
        assert all("_" not in state.value and state.value == state.value.lower() for state in AgentLineState)

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [state.value for state in AgentLineState]

        assert len(set(values)) == len(values)
        assert len(AgentLineState.__members__) == len(values)

    @pytest.mark.parametrize(
        ("value", "name"),
        [
            ("running", "RUNNING"),
            ("waiting", "WAITING"),
            ("capped", "CAPPED"),
            ("deadlocked", "DEADLOCKED"),
            ("failed", "FAILED"),
            ("silent", "SILENT"),
            ("stopped", "STOPPED"),
        ],
    )
    def test_a_member_is_built_from_its_value(self, value: str, name: str) -> None:
        assert AgentLineState(value).name == name

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="paused"):
            AgentLineState("paused")
