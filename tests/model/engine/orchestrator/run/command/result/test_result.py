from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.command.enums import FixedCommandStatus
from hscaffold.model.engine.orchestrator.run.command.result.exception import (
    SEFixedCommandResultInvalidArgv,
    SEFixedCommandResultInvalidExitCode,
    SEFixedCommandResultInvalidOutput,
    SEInvalidFixedCommandResultException,
)
from hscaffold.model.engine.orchestrator.run.command.result.result import FixedCommandResult


class TestFixedCommandResult:
    def test_defaults(self) -> None:
        result = FixedCommandResult(argv=["ruff"], exit_code=0)

        assert result.argv == ["ruff"]
        assert result.exit_code == 0
        assert result.output == ""

    def test_full_valid_construction(self) -> None:
        result = FixedCommandResult(argv=["pytest", "-q", ""], exit_code=1, output="  1 failed\n")

        assert result.argv == ["pytest", "-q", ""]
        assert result.exit_code == 1
        assert result.output == "  1 failed\n"

    def test_none_becomes_the_default(self) -> None:
        result = FixedCommandResult.model_validate({"argv": ["ruff"], "exit-code": 0, "output": None})

        assert result.output == ""

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("argv", [], SEFixedCommandResultInvalidArgv),
            ("argv", "ruff check", SEFixedCommandResultInvalidArgv),
            ("argv", ["ruff", 5], SEFixedCommandResultInvalidArgv),
            ("argv", ["ruff", None], SEFixedCommandResultInvalidArgv),
            ("argv", ["  ", "check"], SEFixedCommandResultInvalidArgv),
            ("argv", ["", "check"], SEFixedCommandResultInvalidArgv),
            ("exit-code", True, SEFixedCommandResultInvalidExitCode),
            ("exit-code", "1", SEFixedCommandResultInvalidExitCode),
            ("exit-code", 1.5, SEFixedCommandResultInvalidExitCode),
            ("output", 5, SEFixedCommandResultInvalidOutput),
            ("output", ["a"], SEFixedCommandResultInvalidOutput),
            ("output", True, SEFixedCommandResultInvalidOutput),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"argv": ["ruff"], "exit-code": 0}
        data[field] = value

        with pytest.raises(exception):
            FixedCommandResult.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEFixedCommandResultInvalidArgv,
            SEFixedCommandResultInvalidExitCode,
            SEFixedCommandResultInvalidOutput,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFixedCommandResultException)
        assert issubclass(SEInvalidFixedCommandResultException, SEInvalidModelException)

    def test_a_missing_required_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            FixedCommandResult.model_validate({"argv": ["ruff"]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FixedCommandResult.model_validate({"argv": ["ruff"], "exit-code": 0, "colour": "red"})

    def test_round_trip(self) -> None:
        result = FixedCommandResult(argv=["pytest", "a b"], exit_code=2, output="out\n")

        assert FixedCommandResult.model_validate(result.model_dump()) == result
        assert FixedCommandResult.model_validate_json(result.model_dump_json()) == result

    def test_an_exit_code_of_zero_is_done(self) -> None:
        assert FixedCommandResult(argv=["ruff"], exit_code=0).status is FixedCommandStatus.DONE

    @pytest.mark.parametrize("exit_code", [1, 2, -9])
    def test_a_non_zero_exit_code_is_failed(self, exit_code: int) -> None:
        assert FixedCommandResult(argv=["ruff"], exit_code=exit_code).status is FixedCommandStatus.FAILED

    def test_the_status_is_not_written_by_model_dump(self) -> None:
        dumped = FixedCommandResult(argv=["ruff"], exit_code=1).model_dump()

        assert "status" not in dumped

    def test_model_dump_writes_the_kebab_case_key(self) -> None:
        dumped = FixedCommandResult(argv=["ruff"], exit_code=1).model_dump()

        assert dumped["exit-code"] == 1
        assert "exit_code" not in dumped

    @pytest.mark.parametrize("key", ["exit_code", "exit-code"])
    def test_both_the_snake_case_and_kebab_case_keys_are_accepted(self, key: str) -> None:
        data: Dict[str, JsonValue] = {"argv": ["ruff"], key: 3}

        assert FixedCommandResult.model_validate(data).exit_code == 3

    def test_argv_items_are_kept_as_given(self) -> None:
        result = FixedCommandResult(argv=["git", " a b ", ""], exit_code=0)

        assert result.argv == ["git", " a b ", ""]

    def test_the_output_is_kept_as_given(self) -> None:
        result = FixedCommandResult(argv=["ruff"], exit_code=0, output="   text\n")

        assert result.output == "   text\n"

    def test_the_model_is_frozen(self) -> None:
        result = FixedCommandResult(argv=["ruff"], exit_code=0)

        with pytest.raises(ValidationError):
            result.exit_code = 1
