from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.exception import (
    SEAgentPackDuplicateKind,
    SEAgentPackInvalidAgents,
    SEAgentPackInvalidName,
)
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


def a_definition_data(kind: str, handoff: str = "The result.") -> Dict[str, JsonValue]:
    return {
        "kind": kind,
        "description": "Does one task. Use when the task is planned.",
        "tier": "mid",
        "tools": ["read"],
        "handoff": handoff,
        "instructions": "Do the task.",
    }


def a_pack(name: str, kinds: List[str], handoff: str = "The result.") -> AgentPack:
    return AgentPack.model_validate({"name": name, "agents": [a_definition_data(kind, handoff) for kind in kinds]})


class TestAgentPack:
    def test_defaults(self) -> None:
        assert AgentPack.model_fields["name"].is_required() is True
        assert AgentPack.model_fields["agents"].is_required() is True
        assert AgentPack.DEFAULT_NAME == "default"
        assert AgentPack.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"

    def test_full_valid_construction(self) -> None:
        planner = AgentDefinition.model_validate(a_definition_data("planner"))

        pack = AgentPack.model_validate({"name": "house-pack-2", "agents": [planner, a_definition_data("implementer")]})

        assert pack.name == "house-pack-2"
        assert pack.agents == [planner, AgentDefinition.model_validate(a_definition_data("implementer"))]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SEAgentPackInvalidName), ("agents", SEAgentPackInvalidAgents)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "default", "agents": [a_definition_data("planner")]}
        data[field] = None

        with pytest.raises(exception):
            AgentPack.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEAgentPackInvalidName),
            ("name", "Default", SEAgentPackInvalidName),
            ("name", "my_pack", SEAgentPackInvalidName),
            ("name", "-pack", SEAgentPackInvalidName),
            ("name", "pack-", SEAgentPackInvalidName),
            ("name", "my pack", SEAgentPackInvalidName),
            ("name", 5, SEAgentPackInvalidName),
            ("agents", "planner", SEAgentPackInvalidAgents),
            ("agents", 5, SEAgentPackInvalidAgents),
            ("agents", {}, SEAgentPackInvalidAgents),
            ("agents", [5], SEAgentPackInvalidAgents),
            ("agents", ["planner"], SEAgentPackInvalidAgents),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "default", "agents": [a_definition_data("planner")]}
        data[field] = value

        with pytest.raises(exception):
            AgentPack.model_validate(data)

    def test_a_duplicate_kind_is_refused(self) -> None:
        with pytest.raises(SEAgentPackDuplicateKind):
            a_pack("default", ["planner", "implementer", "planner"])

    def test_kinds_are_listed_in_the_order_of_the_agents(self) -> None:
        pack = a_pack("default", ["reviewer", "planner", "implementer"])

        assert pack.kinds == [AgentKind.REVIEWER, AgentKind.PLANNER, AgentKind.IMPLEMENTER]

    def test_agent_gives_the_definition_of_a_kind_or_none(self) -> None:
        pack = a_pack("default", ["planner", "implementer"])

        assert pack.agent(AgentKind.IMPLEMENTER) == pack.agents[1]
        assert pack.agent(AgentKind.REVIEWER) is None

    def test_replaced_by_keeps_the_name_and_the_order_and_ignores_kinds_it_lacks(self) -> None:
        pack = a_pack("default", ["planner", "implementer", "reviewer"])
        other = a_pack("house", ["reviewer", "test-writer", "planner"], "Replaced.")

        replaced = pack.replaced_by(other)

        assert replaced.name == "default"
        assert replaced.kinds == [AgentKind.PLANNER, AgentKind.IMPLEMENTER, AgentKind.REVIEWER]
        assert replaced.agents == [other.agents[2], pack.agents[1], other.agents[0]]

    def test_replaced_by_leaves_both_packs_unchanged(self) -> None:
        pack = a_pack("default", ["planner"])
        other = a_pack("house", ["planner"], "Replaced.")

        pack.replaced_by(other)

        assert pack == a_pack("default", ["planner"])
        assert other == a_pack("house", ["planner"], "Replaced.")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            AgentPack.model_validate({"name": "default", "agents": [], "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        pack = a_pack("default", ["planner"])

        with pytest.raises(ValidationError):
            pack.name = "other"

    def test_round_trip(self) -> None:
        pack = a_pack("default", ["planner", "implementer"])

        assert AgentPack.model_validate(pack.model_dump()) == pack
        assert AgentPack.model_validate_json(pack.model_dump_json()) == pack
