from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.definition.exception import (
    SEAgentDefinitionInvalidDescription,
    SEAgentDefinitionInvalidHandoff,
    SEAgentDefinitionInvalidInstructions,
    SEAgentDefinitionInvalidKind,
    SEAgentDefinitionInvalidTier,
    SEAgentDefinitionInvalidTools,
    SEAgentDefinitionWritingTools,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool


def a_definition_data() -> Dict[str, JsonValue]:
    return {
        "kind": "implementer",
        "description": "Implements one code task. Use when a plan names a code task.",
        "tier": "mid",
        "tools": ["read", "search", "edit"],
        "handoff": "The files changed and the checks run.",
        "instructions": "Write the code the task asks for.",
    }


def a_description_of(length: int) -> str:
    start = "Plans a ticket. Use when "
    return start + "a" * (length - len(start) - 1) + "."


class TestAgentDefinition:
    def test_defaults(self) -> None:
        required = ["kind", "description", "tier", "handoff", "instructions"]

        assert [AgentDefinition.model_fields[name].is_required() for name in required] == [True] * len(required)
        assert AgentDefinition.USE_WHEN == "Use when"
        assert AgentDefinition.DESCRIPTION_MAX == 1536
        assert frozenset({AgentKind.PLANNER, AgentKind.REVIEWER}) == AgentDefinition.READ_ONLY_KINDS
        assert frozenset({AgentTool.READ, AgentTool.SEARCH}) == AgentDefinition.READING_TOOLS

    def test_full_valid_construction(self) -> None:
        data = a_definition_data()
        data["handoff"] = "  The files changed.  "
        data["instructions"] = "\nWrite the code.\n"

        definition = AgentDefinition.model_validate(data)

        assert definition.kind == AgentKind.IMPLEMENTER
        assert definition.description == "Implements one code task. Use when a plan names a code task."
        assert definition.tier == AgentTier.MID
        assert definition.tools == [AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT]
        assert definition.handoff == "The files changed."
        assert definition.instructions == "Write the code."

    def test_none_becomes_the_default(self) -> None:
        data = a_definition_data()
        data["tools"] = None

        assert AgentDefinition.model_validate(data).tools == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", None, SEAgentDefinitionInvalidKind),
            ("kind", "painter", SEAgentDefinitionInvalidKind),
            ("kind", 5, SEAgentDefinitionInvalidKind),
            ("description", None, SEAgentDefinitionInvalidDescription),
            ("description", 5, SEAgentDefinitionInvalidDescription),
            ("description", "", SEAgentDefinitionInvalidDescription),
            ("description", "   ", SEAgentDefinitionInvalidDescription),
            ("tier", None, SEAgentDefinitionInvalidTier),
            ("tier", "opus", SEAgentDefinitionInvalidTier),
            ("tier", 5, SEAgentDefinitionInvalidTier),
            ("tools", "read", SEAgentDefinitionInvalidTools),
            ("tools", 5, SEAgentDefinitionInvalidTools),
            ("tools", ["fly"], SEAgentDefinitionInvalidTools),
            ("tools", [5], SEAgentDefinitionInvalidTools),
            ("tools", ["read", "read"], SEAgentDefinitionInvalidTools),
            ("handoff", None, SEAgentDefinitionInvalidHandoff),
            ("handoff", "", SEAgentDefinitionInvalidHandoff),
            ("handoff", "  ", SEAgentDefinitionInvalidHandoff),
            ("handoff", 5, SEAgentDefinitionInvalidHandoff),
            ("instructions", None, SEAgentDefinitionInvalidInstructions),
            ("instructions", "", SEAgentDefinitionInvalidInstructions),
            ("instructions", " \n ", SEAgentDefinitionInvalidInstructions),
            ("instructions", 5, SEAgentDefinitionInvalidInstructions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_definition_data()
        data[field] = value

        with pytest.raises(exception):
            AgentDefinition.model_validate(data)

    @pytest.mark.parametrize(
        "description",
        [
            "Implements one code task.",
            "Use when a plan names a code task.",
            "Implements one code task, use when a plan names it.",
            "Implements one code task. It is what we Use when we code.",
        ],
    )
    def test_a_description_without_a_use_when_sentence_is_refused(self, description: str) -> None:
        data = a_definition_data()
        data["description"] = description

        with pytest.raises(SEAgentDefinitionInvalidDescription):
            AgentDefinition.model_validate(data)

    def test_a_description_of_the_longest_length_is_accepted(self) -> None:
        data = a_definition_data()
        data["description"] = a_description_of(1536)

        assert len(AgentDefinition.model_validate(data).description) == 1536

    def test_a_description_longer_than_the_bound_is_refused(self) -> None:
        data = a_definition_data()
        data["description"] = a_description_of(1537)

        with pytest.raises(SEAgentDefinitionInvalidDescription):
            AgentDefinition.model_validate(data)

    @pytest.mark.parametrize("kind", ["planner", "reviewer"])
    @pytest.mark.parametrize("tool", ["edit", "write", "shell"])
    def test_a_planner_or_a_reviewer_with_a_writing_tool_is_refused(self, kind: str, tool: str) -> None:
        data = a_definition_data()
        data["kind"] = kind
        data["tools"] = ["read", tool]

        with pytest.raises(SEAgentDefinitionWritingTools):
            AgentDefinition.model_validate(data)

    @pytest.mark.parametrize("kind", ["planner", "reviewer"])
    def test_a_planner_or_a_reviewer_may_read_and_search(self, kind: str) -> None:
        data = a_definition_data()
        data["kind"] = kind
        data["tools"] = ["read", "search"]

        assert AgentDefinition.model_validate(data).is_read_only is True

    @pytest.mark.parametrize(
        ("tools", "read_only"),
        [
            ([], True),
            (["read"], True),
            (["search", "read"], True),
            (["read", "edit"], False),
            (["write"], False),
            (["shell"], False),
        ],
    )
    def test_is_read_only_only_when_every_tool_reads(self, tools: List[str], read_only: bool) -> None:
        data = a_definition_data()
        data["tools"] = list(tools)

        assert AgentDefinition.model_validate(data).is_read_only is read_only

    def test_rejects_unknown_keys(self) -> None:
        data = a_definition_data()
        data["model"] = "some-model"

        with pytest.raises(ValidationError):
            AgentDefinition.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        definition = AgentDefinition.model_validate(a_definition_data())

        with pytest.raises(ValidationError):
            definition.handoff = "Other."

    def test_round_trip(self) -> None:
        definition = AgentDefinition.model_validate(a_definition_data())

        assert AgentDefinition.model_validate(definition.model_dump()) == definition
        assert AgentDefinition.model_validate_json(definition.model_dump_json()) == definition
