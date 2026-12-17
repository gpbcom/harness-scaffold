from __future__ import annotations

from typing import Dict, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.headless.command.exception import (
    SEHeadlessCommandInvalidArguments,
    SEHeadlessCommandInvalidEnvironment,
    SEHeadlessCommandInvalidStdinText,
    SEHeadlessCommandInvalidWorkingFolder,
)


class TestHeadlessCommand:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"arguments": ["claude", "-p"], "working_folder": "/work/project"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        command = HeadlessCommand.model_validate(values)
        assert command.environment == {}
        assert command.stdin_text == ""

    def test_full_valid_construction(self) -> None:
        command = HeadlessCommand.model_validate(
            {
                "arguments": ["claude", "--prompt", "  two words  "],
                "environment": {"CLAUDE_MODE": "fast", "EMPTY": ""},
                "working_folder": "  /work/project  ",
                "stdin_text": "  keep me \n",
            }
        )
        assert command.arguments == ["claude", "--prompt", "  two words  "]
        assert command.environment == {"CLAUDE_MODE": "fast", "EMPTY": ""}
        assert command.working_folder == "/work/project"
        assert command.stdin_text == "  keep me \n"

    def test_arguments_with_spaces_are_kept_as_given(self, values: Dict[str, JsonValue]) -> None:
        values["arguments"] = ["tool", "a b", " c "]
        assert HeadlessCommand.model_validate(values).arguments == ["tool", "a b", " c "]

    @pytest.mark.parametrize(("field", "default"), [("environment", {}), ("stdin_text", "")])
    def test_none_becomes_the_default(
        self, values: Dict[str, JsonValue], field: str, default: Union[Dict[str, str], str]
    ) -> None:
        values[field] = None
        command = HeadlessCommand.model_validate(values)
        assert getattr(command, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("arguments", [], SEHeadlessCommandInvalidArguments),
            ("arguments", None, SEHeadlessCommandInvalidArguments),
            ("arguments", "claude -p", SEHeadlessCommandInvalidArguments),
            ("arguments", ["claude", ""], SEHeadlessCommandInvalidArguments),
            ("arguments", ["claude", 3], SEHeadlessCommandInvalidArguments),
            ("arguments", [True], SEHeadlessCommandInvalidArguments),
            ("environment", {"A=B": "x"}, SEHeadlessCommandInvalidEnvironment),
            ("environment", {"": "x"}, SEHeadlessCommandInvalidEnvironment),
            ("environment", {"A": 1}, SEHeadlessCommandInvalidEnvironment),
            ("environment", {"A": None}, SEHeadlessCommandInvalidEnvironment),
            ("environment", ["A=B"], SEHeadlessCommandInvalidEnvironment),
            ("working_folder", "", SEHeadlessCommandInvalidWorkingFolder),
            ("working_folder", "   ", SEHeadlessCommandInvalidWorkingFolder),
            ("working_folder", None, SEHeadlessCommandInvalidWorkingFolder),
            ("working_folder", 3, SEHeadlessCommandInvalidWorkingFolder),
            ("working_folder", True, SEHeadlessCommandInvalidWorkingFolder),
            ("stdin_text", 3, SEHeadlessCommandInvalidStdinText),
            ("stdin_text", True, SEHeadlessCommandInvalidStdinText),
            ("stdin_text", ["x"], SEHeadlessCommandInvalidStdinText),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            HeadlessCommand.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            HeadlessCommand.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values["environment"] = {"A": "b"}
        values["stdin_text"] = " text\n"
        command = HeadlessCommand.model_validate(values)
        assert HeadlessCommand.model_validate(command.model_dump()) == command

    @pytest.mark.parametrize("missing", ["arguments", "working_folder"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            HeadlessCommand.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        command = HeadlessCommand.model_validate(values)
        with pytest.raises(ValidationError):
            command.stdin_text = "x"
