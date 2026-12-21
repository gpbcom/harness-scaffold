from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.git.pipeline.job.exception import (
    SEPipelineJobInvalidCalls,
    SEPipelineJobInvalidCommand,
    SEPipelineJobInvalidJob,
    SEPipelineJobInvalidLineEnd,
    SEPipelineJobInvalidLineStart,
    SEPipelineJobInvalidPath,
    SEPipelineJobInvalidStep,
)
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class PipelineJob(BaseModel):
    """One command a CI file runs, with its place in the file.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        path (str): The CI file's path relative to the project root, with ``/``.
        job (str): The job's name as the file gives it.
        step (Optional[str]): The step's name, ``None`` when the command has no named step.
        command (str): The command run, without any secret.
        line_start (int): The first line of the command in the file.
        line_end (Optional[int]): The last line of the command, at least ``line_start``.
        calls (Optional[str]): The relative path of the workflow or script the command calls.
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

    LINE_MIN: ClassVar[int] = 1

    path: str = Field(description="The CI file's path relative to the project root, with / separators.")
    job: str = Field(description="The job's name as the file gives it.")
    step: Optional[str] = Field(default=None, description="The step's name, None when the command has no named step.")
    command: str = Field(description="The command run, without any secret.")
    line_start: int = Field(description="The first line of the command in the file.")
    line_end: Optional[int] = Field(default=None, description="The last line of the command, at least line-start.")
    calls: Optional[str] = Field(default=None, description="The relative path of the workflow or script it calls.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEPipelineJobInvalidPath: If the value is no string, is empty or is no relative path.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineJobInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if not RelativePath().is_relative(text, allow_root=False):
            raise SEPipelineJobInvalidPath(
                f"Invalid path: {text!r}.", "Must be a relative path with / separators and no .. part."
            )
        return text

    @field_validator("job", mode="before")
    def validate_job(cls, value: JsonValue) -> str:
        """Check that ``job`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPipelineJobInvalidJob: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineJobInvalidJob(f"Invalid job: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("step", mode="before")
    def validate_step(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``step`` is a non-empty text, then strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped name.

        Raises:
            SEPipelineJobInvalidStep: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineJobInvalidStep(f"Invalid step: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check that ``command`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped command.

        Raises:
            SEPipelineJobInvalidCommand: If the value is no string, is empty or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineJobInvalidCommand(
                "Invalid command: it is empty or no string.", "Must be a non-empty string."
            )
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SEPipelineJobInvalidCommand(
                "Invalid command: it holds a secret.", "Remove the secret from the command."
            )
        return text

    @field_validator("line_start", "line_end", mode="before")
    def validate_lines(cls, value: JsonValue, info: ValidationInfo) -> Optional[int]:
        """Check that a line number is an integer of 1 or more, ``line-end`` also being allowed ``None``.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            Optional[int]: The line number, or ``None`` for an absent ``line-end``.

        Raises:
            SEPipelineJobInvalidLineStart: If ``line-start`` is not an integer of 1 or more.
            SEPipelineJobInvalidLineEnd: If ``line-end`` is neither ``None`` nor an integer of 1 or more.
        """
        if value is None and info.field_name == "line_end":
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        if info.field_name == "line_start":
            raise SEPipelineJobInvalidLineStart(
                f"Invalid line-start: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more."
            )
        raise SEPipelineJobInvalidLineEnd(
            f"Invalid line-end: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more, or None."
        )

    @field_validator("calls", mode="before")
    def validate_calls(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``calls`` is a relative POSIX path, then strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped path.

        Raises:
            SEPipelineJobInvalidCalls: If the value is no string, is empty or is no relative path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPipelineJobInvalidCalls(f"Invalid calls: {value!r}.", "Must be a non-empty string or None.")
        text = value.strip()
        if not RelativePath().is_relative(text, allow_root=False):
            raise SEPipelineJobInvalidCalls(
                f"Invalid calls: {text!r}.", "Must be a relative path with / separators and no .. part."
            )
        return text

    @model_validator(mode="after")
    def validate_job_lines(self) -> PipelineJob:  # noqa: N804
        """Check that ``line-end`` is not below ``line-start``.

        Returns:
            PipelineJob: The job, unchanged.

        Raises:
            SEPipelineJobInvalidLineEnd: If ``line-end`` comes before ``line-start``.
        """
        if self.line_end is not None and self.line_end < self.line_start:
            raise SEPipelineJobInvalidLineEnd(
                f"Invalid line-end: {self.line_end!r}.", f"Must be at least line-start, {self.line_start}."
            )
        return self
