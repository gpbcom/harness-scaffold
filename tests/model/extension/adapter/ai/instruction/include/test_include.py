from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.include.exception import (
    SEInstructionIncludeInvalidLine,
    SEInstructionIncludeInvalidTarget,
)
from hscaffold.model.extension.adapter.ai.instruction.include.include import InstructionInclude


class TestInstructionInclude:
    def test_defaults(self) -> None:
        include = InstructionInclude(line=2, target="AGENT.md")

        assert include.line == 2
        assert include.target == "AGENT.md"
        assert InstructionInclude.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        include = InstructionInclude.model_validate({"line": 1, "target": "  ~/rules/AGENT.md  "})

        assert include.line == 1
        assert include.target == "~/rules/AGENT.md"

    @pytest.mark.parametrize("target", ["docs/AGENT.md", "/etc/AGENT.md", "~/AGENT.md", "../AGENT.md"])
    def test_a_relative_absolute_or_home_target_is_accepted(self, target: str) -> None:
        assert InstructionInclude(line=1, target=target).target == target

    @pytest.mark.parametrize("key", ["line", "target"])
    def test_none_is_refused_as_both_fields_are_required(self, key: str) -> None:
        data: Dict[str, JsonValue] = {"line": 1, "target": "a.md", key: None}
        exception = SEInstructionIncludeInvalidLine if key == "line" else SEInstructionIncludeInvalidTarget

        with pytest.raises(exception):
            InstructionInclude.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("line", 0, SEInstructionIncludeInvalidLine),
            ("line", -3, SEInstructionIncludeInvalidLine),
            ("line", True, SEInstructionIncludeInvalidLine),
            ("line", "1", SEInstructionIncludeInvalidLine),
            ("line", 1.5, SEInstructionIncludeInvalidLine),
            ("target", "", SEInstructionIncludeInvalidTarget),
            ("target", "   ", SEInstructionIncludeInvalidTarget),
            ("target", 5, SEInstructionIncludeInvalidTarget),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"line": 1, "target": "a.md"}
        data[field] = value

        with pytest.raises(exception):
            InstructionInclude.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            InstructionInclude.model_validate({"line": 1, "target": "a.md", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        include = InstructionInclude(line=1, target="a.md")

        with pytest.raises(ValidationError):
            include.line = 2

    def test_round_trip(self) -> None:
        include = InstructionInclude(line=4, target="~/a.md")

        assert InstructionInclude.model_validate(include.model_dump(by_alias=True)) == include
        assert InstructionInclude.model_validate_json(include.model_dump_json()) == include
