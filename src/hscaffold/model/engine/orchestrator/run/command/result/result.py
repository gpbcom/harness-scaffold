from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.command.enums import FixedCommandStatus
from hscaffold.model.engine.orchestrator.run.command.result.exception import (
    SEFixedCommandResultInvalidArgv,
    SEFixedCommandResultInvalidExitCode,
    SEFixedCommandResultInvalidOutput,
)


class FixedCommandResult(BaseModel):
    """The evidence of one fixed command the engine ran, its exit code deciding its status.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        argv (List[str]): The command and its arguments, the first item not blank.
        exit_code (int): The exit code of the process, negative when a signal ended it.
        output (str): The captured output.

    Notes:
        - The argv items and the output are evidence: they are kept as given, never stripped, as an argument may be
          empty or hold spaces.
        - ``status`` is a property, not a field, so ``model_dump()`` leaves it out.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    argv: List[str] = Field(description="The command and its arguments, the first item not blank.")
    exit_code: int = Field(description="The exit code of the process, negative when a signal ended it.")
    output: str = Field(default="", description="The captured output.")

    @field_validator("argv", mode="before")
    def validate_argv(cls, value: JsonValue) -> JsonValue:
        """Check that ``argv`` is a non-empty list of strings whose first item is not blank.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEFixedCommandResultInvalidArgv: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(item, str) for item in value)
            or not str(value[0]).strip()
        ):
            raise SEFixedCommandResultInvalidArgv(
                f"Invalid argv: {value!r}.", "Must be a non-empty list of strings whose first item is not blank."
            )
        return value

    @field_validator("exit_code", mode="before")
    def validate_exit_code(cls, value: JsonValue) -> int:
        """Check that ``exit_code`` is an integer, never a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The exit code.

        Raises:
            SEFixedCommandResultInvalidExitCode: If the value is no integer.
        """
        if isinstance(value, bool) or not isinstance(value, int):
            raise SEFixedCommandResultInvalidExitCode(f"Invalid exit_code: {value!r}.", "Must be an integer.")
        return value

    @field_validator("output", mode="before")
    def validate_output(cls, value: Optional[JsonValue]) -> str:
        """Check that ``output`` is a string, kept as given, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The output, unstripped.

        Raises:
            SEFixedCommandResultInvalidOutput: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEFixedCommandResultInvalidOutput(f"Invalid output: {value!r}.", "Must be a string.")
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def status(self) -> FixedCommandStatus:
        """Give the status the exit code decides.

        Returns:
            FixedCommandStatus: ``DONE`` when the exit code is 0, else ``FAILED``.
        """
        return FixedCommandStatus.DONE if self.exit_code == 0 else FixedCommandStatus.FAILED
