from __future__ import annotations

# First-party imports
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause


class TestEnums:
    def test_the_causes_have_their_pinned_members_and_values(self) -> None:
        assert {member.name: member.value for member in AgentEndCause} == {
            "NO_ANSWER": "no-answer",
            "OUT_OF_CONTEXT": "out-of-context",
            "TURN_LIMIT": "turn-limit",
        }

    def test_every_value_is_kebab_case(self) -> None:
        assert all("_" not in member.value and member.value == member.value.lower() for member in AgentEndCause)

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values = [member.value for member in AgentEndCause]
        assert len(values) == len(set(values))
        assert AgentEndCause.__members__ == {member.name: member for member in AgentEndCause}

    def test_the_members_are_sorted_by_name(self) -> None:
        names = [member.name for member in AgentEndCause]
        assert names == sorted(names)
