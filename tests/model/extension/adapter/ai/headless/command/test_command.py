from __future__ import annotations

from typing import Dict, List, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.headless.command.exception import (
    SEHeadlessCommandInvalidArguments,
    SEHeadlessCommandInvalidEnvironment,
    SEHeadlessCommandInvalidStdinText,
    SEHeadlessCommandInvalidWorkingFolder,
)
from hscaffold.model.extension.adapter.ai.headless.command.variable.variable import EnvironmentVariable


class TestHeadlessCommand:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"arguments": ["claude", "-p"], "working_folder": "/work/project"}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        command = HeadlessCommand.model_validate(values)
        assert command.environment == []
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
        assert command.environment == [
            EnvironmentVariable(name="CLAUDE_MODE", value="fast"),
            EnvironmentVariable(name="EMPTY", value=""),
        ]
        assert command.working_folder == "/work/project"
        assert command.stdin_text == "  keep me \n"

    def test_arguments_with_spaces_are_kept_as_given(self, values: Dict[str, JsonValue]) -> None:
        values["arguments"] = ["tool", "a b", " c "]
        assert HeadlessCommand.model_validate(values).arguments == ["tool", "a b", " c "]

    @pytest.mark.parametrize(("field", "default"), [("environment", []), ("stdin_text", "")])
    def test_none_becomes_the_default(
        self, values: Dict[str, JsonValue], field: str, default: Union[List[EnvironmentVariable], str]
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
            ("environment", "A=B", SEHeadlessCommandInvalidEnvironment),
            ("environment", 3, SEHeadlessCommandInvalidEnvironment),
            ("environment", [{"name": "A=B", "value": "x"}], SEHeadlessCommandInvalidEnvironment),
            ("environment", [{"name": "", "value": "x"}], SEHeadlessCommandInvalidEnvironment),
            ("environment", [{"name": "A", "value": 1}], SEHeadlessCommandInvalidEnvironment),
            ("environment", [{"name": "A"}], SEHeadlessCommandInvalidEnvironment),
            ("environment", [{"name": "A", "value": "x", "colour": "red"}], SEHeadlessCommandInvalidEnvironment),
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

    def test_an_environment_mapping_is_read_into_variables_in_its_order(self, values: Dict[str, JsonValue]) -> None:
        values["environment"] = {"ZED": "1", "ABLE": "a=b"}
        command = HeadlessCommand.model_validate(values)
        assert command.environment == [
            EnvironmentVariable(name="ZED", value="1"),
            EnvironmentVariable(name="ABLE", value="a=b"),
        ]

    @pytest.mark.parametrize(
        "environment",
        [
            [EnvironmentVariable(name="A", value="b")],
            [{"name": "A", "value": "b"}],
        ],
    )
    def test_a_list_of_variables_or_of_their_mappings_is_accepted(
        self, values: Dict[str, JsonValue], environment: List[EnvironmentVariable]
    ) -> None:
        command = HeadlessCommand.model_validate({**values, "environment": environment})
        assert command.environment == [EnvironmentVariable(name="A", value="b")]

    @pytest.mark.parametrize("environment", [{}, {"ZED": "1", "ABLE": ""}])
    def test_the_environment_is_written_back_as_the_mapping_it_was(
        self, values: Dict[str, JsonValue], environment: Dict[str, str]
    ) -> None:
        command = HeadlessCommand.model_validate({**values, "environment": environment})
        for dumped in (command.model_dump(), command.model_dump(mode="json", by_alias=True)):
            assert list(dumped["environment"].items()) == list(environment.items())

    @pytest.mark.parametrize(
        "environment",
        [
            [{"name": "A", "value": "1"}, {"name": "A", "value": "2"}],
            [EnvironmentVariable(name="A", value="1"), EnvironmentVariable(name="A", value="1")],
        ],
    )
    def test_a_variable_name_given_twice_is_refused(
        self, values: Dict[str, JsonValue], environment: List[EnvironmentVariable]
    ) -> None:
        with pytest.raises(SEHeadlessCommandInvalidEnvironment):
            HeadlessCommand.model_validate({**values, "environment": environment})

    @pytest.mark.parametrize("missing", ["arguments", "working_folder"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            HeadlessCommand.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        command = HeadlessCommand.model_validate(values)
        with pytest.raises(ValidationError):
            command.stdin_text = "x"
