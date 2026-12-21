from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.exception import (
    SEInvalidToolInstructionException,
    SEToolInstructionInvalidEnforcers,
    SEToolInstructionInvalidKind,
    SEToolInstructionInvalidLineEnd,
    SEToolInstructionInvalidLineStart,
    SEToolInstructionInvalidPath,
    SEToolInstructionInvalidReadBy,
    SEToolInstructionInvalidText,
)
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction


def valid() -> Dict[str, JsonValue]:
    return {"path": "CLAUDE.md", "read-by": "claude-code", "line-start": 3, "line-end": 5, "text": "Never push."}


class TestToolInstruction:
    def test_defaults(self) -> None:
        instruction = ToolInstruction.model_validate(valid())

        assert instruction.path == "CLAUDE.md"
        assert instruction.read_by == "claude-code"
        assert instruction.kind == InstructionKind.RULE
        assert instruction.line_start == 3
        assert instruction.line_end == 5
        assert instruction.text == "Never push."
        assert instruction.enforcers == []
        assert ToolInstruction.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        instruction = ToolInstruction.model_validate(
            {
                "path": "  docs/AGENT.md  ",
                "read_by": "  claude-code ",
                "kind": " context ",
                "line_start": 1,
                "line_end": 1,
                "text": "  A paragraph.  ",
                "enforcers": (" ruff ", "mypy"),
            }
        )

        assert instruction.path == "docs/AGENT.md"
        assert instruction.read_by == "claude-code"
        assert instruction.kind == InstructionKind.CONTEXT
        assert instruction.text == "A paragraph."
        assert instruction.enforcers == ["ruff", "mypy"]

    def test_the_keys_are_kebab_case_and_the_snake_case_names_are_accepted(self) -> None:
        instruction = ToolInstruction.model_validate(valid())
        dumped = instruction.model_dump(by_alias=True)

        assert {"read-by", "line-start", "line-end"} <= set(dumped)
        assert ToolInstruction(path="a.md", read_by="x", line_start=1, line_end=2, text="t").read_by == "x"

    def test_a_kind_member_is_accepted(self) -> None:
        data = valid()
        data["kind"] = InstructionKind.CONTEXT

        assert ToolInstruction.model_validate(data).kind == InstructionKind.CONTEXT

    def test_a_text_holding_a_secret_is_accepted(self) -> None:
        data = valid()
        data["text"] = "Use the token ghp_abcdefghijklmnopqrstuvwxyz0123456789."

        assert ToolInstruction.model_validate(data).text.startswith("Use the token")

    def test_a_single_line_instruction_is_accepted(self) -> None:
        data = valid()
        data["line-end"] = 3

        assert ToolInstruction.model_validate(data).line_end == 3

    @pytest.mark.parametrize("key", ["kind", "enforcers"])
    def test_none_becomes_the_default(self, key: str) -> None:
        data = valid()
        data[key] = None

        assert ToolInstruction.model_validate(data) == ToolInstruction.model_validate(valid())

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEToolInstructionInvalidPath),
            ("path", "   ", SEToolInstructionInvalidPath),
            ("path", "/etc/AGENT.md", SEToolInstructionInvalidPath),
            ("path", "../AGENT.md", SEToolInstructionInvalidPath),
            ("path", "docs/../AGENT.md", SEToolInstructionInvalidPath),
            ("path", "docs\\AGENT.md", SEToolInstructionInvalidPath),
            ("path", ".", SEToolInstructionInvalidPath),
            ("path", 5, SEToolInstructionInvalidPath),
            ("path", None, SEToolInstructionInvalidPath),
            ("read-by", "", SEToolInstructionInvalidReadBy),
            ("read-by", "  ", SEToolInstructionInvalidReadBy),
            ("read-by", 5, SEToolInstructionInvalidReadBy),
            ("read-by", None, SEToolInstructionInvalidReadBy),
            ("kind", "poem", SEToolInstructionInvalidKind),
            ("kind", "", SEToolInstructionInvalidKind),
            ("kind", 5, SEToolInstructionInvalidKind),
            ("line-start", 0, SEToolInstructionInvalidLineStart),
            ("line-start", -1, SEToolInstructionInvalidLineStart),
            ("line-start", True, SEToolInstructionInvalidLineStart),
            ("line-start", "1", SEToolInstructionInvalidLineStart),
            ("line-start", None, SEToolInstructionInvalidLineStart),
            ("line-end", 0, SEToolInstructionInvalidLineEnd),
            ("line-end", True, SEToolInstructionInvalidLineEnd),
            ("line-end", "5", SEToolInstructionInvalidLineEnd),
            ("line-end", 2, SEToolInstructionInvalidLineEnd),
            ("text", "", SEToolInstructionInvalidText),
            ("text", "   ", SEToolInstructionInvalidText),
            ("text", 5, SEToolInstructionInvalidText),
            ("text", None, SEToolInstructionInvalidText),
            ("enforcers", "ruff", SEToolInstructionInvalidEnforcers),
            ("enforcers", [""], SEToolInstructionInvalidEnforcers),
            ("enforcers", ["ruff", "  "], SEToolInstructionInvalidEnforcers),
            ("enforcers", [5], SEToolInstructionInvalidEnforcers),
            ("enforcers", 5, SEToolInstructionInvalidEnforcers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid()
        data[field] = value

        with pytest.raises(exception):
            ToolInstruction.model_validate(data)

    def test_every_refusal_is_an_invalid_tool_instruction_exception(self) -> None:
        data = valid()
        data["line-end"] = 1

        with pytest.raises(SEInvalidToolInstructionException):
            ToolInstruction.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ToolInstruction.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        instruction = ToolInstruction.model_validate(valid())

        with pytest.raises(ValidationError):
            instruction.text = "other"

    def test_round_trip(self) -> None:
        instruction = ToolInstruction.model_validate({**valid(), "kind": "context", "enforcers": ["ruff"]})

        assert ToolInstruction.model_validate(instruction.model_dump(by_alias=True)) == instruction
        assert ToolInstruction.model_validate_json(instruction.model_dump_json()) == instruction
