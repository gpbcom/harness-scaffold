from __future__ import annotations

# Standard library imports
import re
import shlex
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.command.exception import (
    SEEnforcerCommandInvalidFileKey,
    SEEnforcerCommandInvalidFilePattern,
    SEEnforcerCommandInvalidLine,
    SEEnforcerCommandInvalidOutput,
    SEEnforcerCommandNoFileKey,
    SEEnforcerCommandNoFilePattern,
)


class EnforcerCommand(BaseModel):
    """How a ``command`` enforcer runs a tool and reads its findings.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        FILE_PLACEHOLDER (str): The text of ``line`` that stands for the file.
        FILE_GROUP (str): The name of the group of ``file_pattern`` that holds the file.
        line (str): The command line, split with POSIX rules.
        output (OutputFormat): The format in which the command reports its findings.
        file_pattern (Optional[str]): For the ``line`` output, a regular expression with a ``file`` group.
        file_key (Optional[str]): For the ``json`` output, the key that names the file.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    FILE_PLACEHOLDER: ClassVar[str] = "{file}"
    FILE_GROUP: ClassVar[str] = "file"

    line: str = Field(description="The command line, split with POSIX rules.")
    output: OutputFormat = Field(
        default=OutputFormat.EXIT_CODE, description="The format in which the command reports its findings."
    )
    file_pattern: Optional[str] = Field(
        default=None, description="For the line output, a regular expression with a file group."
    )
    file_key: Optional[str] = Field(default=None, description="For the json output, the key that names the file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> str:
        """Check that ``line`` is one non-empty line that splits, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped line.

        Raises:
            SEEnforcerCommandInvalidLine: If the value is no string, is empty, holds several lines or does not split.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\n" in text or "\r" in text:
            raise SEEnforcerCommandInvalidLine(f"Invalid line: {value!r}.", "Must be a non-empty string on one line.")
        try:
            shlex.split(text)
        except ValueError as error:
            raise SEEnforcerCommandInvalidLine(
                f"Invalid line: {value!r}.", f"Must split into arguments: {error}."
            ) from error
        return text

    @field_validator("output", mode="before")
    def validate_output(cls, value: JsonValue) -> OutputFormat:
        """Check that ``output`` is an output format or its value, None giving the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            OutputFormat: The output format.

        Raises:
            SEEnforcerCommandInvalidOutput: If the value is no output format.
        """
        if value is None:
            return OutputFormat.EXIT_CODE
        if isinstance(value, OutputFormat):
            return value
        allowed = [item.value for item in OutputFormat]
        if isinstance(value, str) and value in allowed:
            return OutputFormat(value)
        raise SEEnforcerCommandInvalidOutput(f"Invalid output: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("file_pattern", mode="before")
    def validate_file_pattern(cls, value: JsonValue) -> Optional[str]:
        """Check that ``file_pattern`` is a regular expression with a ``file`` group, or None.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The pattern, as given, or None.

        Raises:
            SEEnforcerCommandInvalidFilePattern: If the value is no string, is blank, does not compile or has no
                ``file`` group.
        """
        if value is None:
            return None
        hint = f"Must be a regular expression with a named group {cls.FILE_GROUP!r}."
        if not isinstance(value, str) or not value.strip():
            raise SEEnforcerCommandInvalidFilePattern(f"Invalid file-pattern: {value!r}.", hint)
        try:
            compiled = re.compile(value)
        except re.error as error:
            raise SEEnforcerCommandInvalidFilePattern(f"Invalid file-pattern: {value!r}.", hint) from error
        if cls.FILE_GROUP not in compiled.groupindex:
            raise SEEnforcerCommandInvalidFilePattern(f"Invalid file-pattern: {value!r}.", hint)
        return value

    @field_validator("file_key", mode="before")
    def validate_file_key(cls, value: JsonValue) -> Optional[str]:
        """Check that ``file_key`` is a non-blank string or None, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped key, or None.

        Raises:
            SEEnforcerCommandInvalidFileKey: If the value is no string or is blank.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEEnforcerCommandInvalidFileKey(f"Invalid file-key: {value!r}.", "Must be a non-blank string.")
        return value.strip()

    @model_validator(mode="after")
    def validate_locator(self) -> EnforcerCommand:  # noqa: N804
        """Check that the output format has what it needs to find the file.

        Returns:
            EnforcerCommand: This command.

        Raises:
            SEEnforcerCommandNoFilePattern: If the output is ``line`` and there is no ``file-pattern``.
            SEEnforcerCommandNoFileKey: If the output is ``json`` and there is no ``file-key``.
        """
        match self.output:
            case OutputFormat.LINE if self.file_pattern is None:
                raise SEEnforcerCommandNoFilePattern(
                    "Invalid file-pattern: None.", "Must be set when the output is line."
                )
            case OutputFormat.JSON if self.file_key is None:
                raise SEEnforcerCommandNoFileKey("Invalid file-key: None.", "Must be set when the output is json.")
            case _:
                return self

    def arguments(self, file: str) -> List[str]:
        """Split the line into arguments, with the file in place of each placeholder.

        Args:
            file (str): The file the command runs on.

        Returns:
            List[str]: The arguments.
        """
        return [part.replace(self.FILE_PLACEHOLDER, file) for part in shlex.split(self.line)]
