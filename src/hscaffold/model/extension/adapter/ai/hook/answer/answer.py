from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.hook.answer.exception import (
    SEHookAnswerInvalidExitCode,
    SEHookAnswerInvalidStderr,
    SEHookAnswerInvalidStdout,
)


class HookAnswer(BaseModel):
    """What the engine answers to an AI tool that called a hook.

    Attributes:
        EXIT_CODE_MIN (ClassVar[int]): The smallest exit code, 0.
        EXIT_CODE_MAX (ClassVar[int]): The largest exit code, 255.
        exit_code (int): The exit code of the hook, 0 to allow.
        stdout (str): What the hook writes to the standard output.
        stderr (str): What the hook writes to the error output.
    """

    EXIT_CODE_MIN: ClassVar[int] = 0
    EXIT_CODE_MAX: ClassVar[int] = 255

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    exit_code: int = Field(default=0, description="The exit code of the hook, 0 to allow.")
    stdout: str = Field(default="", description="What the hook writes to the standard output.")
    stderr: str = Field(default="", description="What the hook writes to the error output.")

    @field_validator("exit_code", mode="before")
    def validate_exit_code(cls, value: JsonValue) -> int:
        """Check that the exit code is an integer within its bounds.

        Args:
            value (JsonValue): The raw exit code.

        Returns:
            int: The exit code, 0 for ``None``.

        Raises:
            SEHookAnswerInvalidExitCode: If the value is not an integer within the bounds.
        """
        if value is None:
            return cls.EXIT_CODE_MIN
        if isinstance(value, bool) or not isinstance(value, int) or not cls.EXIT_CODE_MIN <= value <= cls.EXIT_CODE_MAX:
            raise SEHookAnswerInvalidExitCode(
                f"Invalid exit_code: {value!r}.",
                f"Must be an integer in [{cls.EXIT_CODE_MIN}, {cls.EXIT_CODE_MAX}].",
            )
        return value

    @field_validator("stdout", mode="before")
    def validate_stdout(cls, value: JsonValue) -> str:
        """Check that the standard output is a string.

        Args:
            value (JsonValue): The raw standard output.

        Returns:
            str: The standard output, empty for ``None``.

        Raises:
            SEHookAnswerInvalidStdout: If the value is not a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEHookAnswerInvalidStdout(
                f"Invalid stdout: {value!r}.",
                "Must be a string.",
            )
        return value

    @field_validator("stderr", mode="before")
    def validate_stderr(cls, value: JsonValue) -> str:
        """Check that the error output is a string.

        Args:
            value (JsonValue): The raw error output.

        Returns:
            str: The error output, empty for ``None``.

        Raises:
            SEHookAnswerInvalidStderr: If the value is not a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEHookAnswerInvalidStderr(
                f"Invalid stderr: {value!r}.",
                "Must be a string.",
            )
        return value
