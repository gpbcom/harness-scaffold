from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.command.exception import (
    SEEnforcerCommandInvalidFileKey,
    SEEnforcerCommandInvalidFilePattern,
    SEEnforcerCommandInvalidLine,
    SEEnforcerCommandInvalidOutput,
    SEEnforcerCommandNoFileKey,
    SEEnforcerCommandNoFilePattern,
    SEInvalidEnforcerCommandException,
)


def _data() -> Dict[str, JsonValue]:
    return {
        "line": "eslint --format json {file}",
        "output": "json",
        "file-pattern": "^(?P<file>[^:]+):",
        "file-key": "filePath",
    }


class TestEnforcerCommand:
    def test_defaults(self) -> None:
        command = EnforcerCommand.model_validate({"line": "make check"})

        assert command.line == "make check"
        assert command.output is OutputFormat.EXIT_CODE
        assert command.file_pattern is None
        assert command.file_key is None

    def test_full_valid_construction(self) -> None:
        command = EnforcerCommand.model_validate(
            {"line": "  lint {file} ", "output": "line", "file-pattern": " ^(?P<file>.+): ", "file-key": " k "}
        )

        assert command.line == "lint {file}"
        assert command.output is OutputFormat.LINE
        assert command.file_pattern == " ^(?P<file>.+): "
        assert command.file_key == "k"

    def test_the_names_of_the_fields_are_accepted_too(self) -> None:
        command = EnforcerCommand(line="x", output=OutputFormat.JSON, file_key="path")

        assert command.file_key == "path"

    @pytest.mark.parametrize("field", ["output", "file-pattern", "file-key"])
    def test_none_becomes_the_default(self, field: str) -> None:
        command = EnforcerCommand.model_validate({"line": "make check", field: None})

        assert command.output is OutputFormat.EXIT_CODE
        assert command.file_pattern is None
        assert command.file_key is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("line", "", SEEnforcerCommandInvalidLine),
            ("line", "   ", SEEnforcerCommandInvalidLine),
            ("line", "a\nb", SEEnforcerCommandInvalidLine),
            ("line", 5, SEEnforcerCommandInvalidLine),
            ("line", True, SEEnforcerCommandInvalidLine),
            ("line", None, SEEnforcerCommandInvalidLine),
            ("line", "echo 'unclosed", SEEnforcerCommandInvalidLine),
            ("output", "xml", SEEnforcerCommandInvalidOutput),
            ("output", 5, SEEnforcerCommandInvalidOutput),
            ("output", True, SEEnforcerCommandInvalidOutput),
            ("file-pattern", "", SEEnforcerCommandInvalidFilePattern),
            ("file-pattern", "   ", SEEnforcerCommandInvalidFilePattern),
            ("file-pattern", 5, SEEnforcerCommandInvalidFilePattern),
            ("file-pattern", "(?P<file>", SEEnforcerCommandInvalidFilePattern),
            ("file-pattern", "^(.+):", SEEnforcerCommandInvalidFilePattern),
            ("file-pattern", "^(?P<name>.+):", SEEnforcerCommandInvalidFilePattern),
            ("file-key", "", SEEnforcerCommandInvalidFileKey),
            ("file-key", "   ", SEEnforcerCommandInvalidFileKey),
            ("file-key", 5, SEEnforcerCommandInvalidFileKey),
            ("file-key", True, SEEnforcerCommandInvalidFileKey),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            EnforcerCommand.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEEnforcerCommandInvalidFileKey,
            SEEnforcerCommandInvalidFilePattern,
            SEEnforcerCommandInvalidLine,
            SEEnforcerCommandInvalidOutput,
            SEEnforcerCommandNoFileKey,
            SEEnforcerCommandNoFilePattern,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcerCommandException)
        assert issubclass(SEInvalidEnforcerCommandException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            EnforcerCommand.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        command = EnforcerCommand.model_validate(_data())

        with pytest.raises(ValidationError):
            command.line = "other"

    def test_round_trip(self) -> None:
        command = EnforcerCommand.model_validate(_data())

        dumped = command.model_dump()

        assert dumped["file-pattern"] == "^(?P<file>[^:]+):"
        assert dumped["file-key"] == "filePath"
        assert EnforcerCommand.model_validate(dumped) == command
        assert EnforcerCommand.model_validate_json(command.model_dump_json()) == command

    def test_the_line_output_without_a_file_pattern_is_refused(self) -> None:
        with pytest.raises(SEEnforcerCommandNoFilePattern):
            EnforcerCommand.model_validate({"line": "lint", "output": "line"})

    def test_the_json_output_without_a_file_key_is_refused(self) -> None:
        with pytest.raises(SEEnforcerCommandNoFileKey):
            EnforcerCommand.model_validate({"line": "lint", "output": "json"})

    @pytest.mark.parametrize("output", ["exit-code", "sarif"])
    def test_other_outputs_need_no_locator(self, output: str) -> None:
        assert EnforcerCommand.model_validate({"line": "lint", "output": output}).output.value == output

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("eslint {file}", ["eslint", "src/a.js"]),
            ("eslint --path={file} --quiet", ["eslint", "--path=src/a.js", "--quiet"]),
            ("cp {file} {file}.bak", ["cp", "src/a.js", "src/a.js.bak"]),
            ("lint --name 'two words'", ["lint", "--name", "two words"]),
            ("make check", ["make", "check"]),
        ],
    )
    def test_arguments_replace_the_placeholder_and_append_nothing(self, line: str, expected: List[str]) -> None:
        assert EnforcerCommand(line=line).arguments("src/a.js") == expected
