from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.hook.answer.answer import HookAnswer
from hscaffold.model.extension.adapter.ai.hook.answer.exception import (
    SEHookAnswerInvalidExitCode,
    SEHookAnswerInvalidStderr,
    SEHookAnswerInvalidStdout,
    SEInvalidHookAnswerException,
)


def valid_data() -> Dict[str, JsonValue]:
    return {"exit_code": 2, "stdout": "out", "stderr": "err"}


class TestHookAnswer:
    def test_defaults(self) -> None:
        answer = HookAnswer()

        assert answer.exit_code == 0
        assert answer.stdout == ""
        assert answer.stderr == ""
        assert HookAnswer.EXIT_CODE_MIN == 0
        assert HookAnswer.EXIT_CODE_MAX == 255

    def test_full_valid_construction(self) -> None:
        answer = HookAnswer(exit_code=2, stdout="blocked", stderr="Not allowed.")

        assert answer.exit_code == 2
        assert answer.stdout == "blocked"
        assert answer.stderr == "Not allowed."

    @pytest.mark.parametrize("exit_code", [0, 255])
    def test_the_bounds_of_the_exit_code_are_accepted(self, exit_code: int) -> None:
        assert HookAnswer(exit_code=exit_code).exit_code == exit_code

    def test_none_becomes_the_default(self) -> None:
        answer = HookAnswer.model_validate({"exit_code": None, "stdout": None, "stderr": None})

        assert answer == HookAnswer()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("exit_code", True, SEHookAnswerInvalidExitCode),
            ("exit_code", False, SEHookAnswerInvalidExitCode),
            ("exit_code", "0", SEHookAnswerInvalidExitCode),
            ("exit_code", 1.5, SEHookAnswerInvalidExitCode),
            ("exit_code", -1, SEHookAnswerInvalidExitCode),
            ("exit_code", 256, SEHookAnswerInvalidExitCode),
            ("stdout", 5, SEHookAnswerInvalidStdout),
            ("stdout", True, SEHookAnswerInvalidStdout),
            ("stdout", ["a"], SEHookAnswerInvalidStdout),
            ("stderr", 5, SEHookAnswerInvalidStderr),
            ("stderr", False, SEHookAnswerInvalidStderr),
            ("stderr", {"a": 1}, SEHookAnswerInvalidStderr),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception) as raised:
            HookAnswer.model_validate(data)
        assert isinstance(raised.value, SEInvalidHookAnswerException)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidHookAnswerException, SEInvalidModelException)
        for exception in (SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr, SEHookAnswerInvalidStdout):
            assert issubclass(exception, SEInvalidHookAnswerException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            HookAnswer.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        answer = HookAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.exit_code = 0

    def test_round_trip(self) -> None:
        answer = HookAnswer.model_validate(valid_data())

        assert HookAnswer.model_validate(answer.model_dump()) == answer
        assert HookAnswer.model_validate_json(answer.model_dump_json()) == answer
