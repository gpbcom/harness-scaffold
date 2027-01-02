from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.approval.change.enums import ChangeCaller
from hscaffold.model.module.lifecycle.approval.change.exception import (
    SERequiredChangeInvalidCaller,
    SERequiredChangeInvalidCallerKind,
    SERequiredChangeInvalidContent,
    SERequiredChangeInvalidFile,
    SERequiredChangeInvalidSummary,
    SERequiredChangeOutsideHarness,
)


class RequiredChange(BaseModel):
    """One file a project's requirements call for, to be previewed and approved.

    Attributes:
        HARNESS_FOLDERS (Tuple[str, ...]): The folders a required file must be in: every supported AI tool's folder
            (REQ-T13-08), ``.github/`` and the Git hook folders.
        file (ManagedFile): The managed file to write, its path relative to the project root.
        content (str): The full text to write.
        summary (str): What the file adds or changes.
        caller (str): The id of the rule or the pack that calls for it.
        caller_kind (ChangeCaller): Whether a rule or a pack calls for it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (
        ".claude/",
        ".codex/",
        ".gemini/",
        ".cursor/",
        ".grok/",
        ".agents/",
        ".opencode/",
        ".github/",
        ".githooks/",
        ".husky/",
        ".git/hooks/",
    )

    file: ManagedFile = Field(description="The managed file to write, its path relative to the project root.")
    content: str = Field(description="The full text to write.")
    summary: str = Field(description="What the file adds or changes.")
    caller: str = Field(description="The id of the rule or the pack that calls for it.")
    caller_kind: ChangeCaller = Field(description="Whether a rule or a pack calls for it.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> JsonValue:
        """Check that ``file`` is a managed file or its data.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The managed file or its data, for Pydantic to build.

        Raises:
            SERequiredChangeInvalidFile: If the value is neither a managed file nor a dictionary.
        """
        if isinstance(value, (ManagedFile, dict)):
            return value
        raise SERequiredChangeInvalidFile(f"Invalid file: {value!r}.", "Must be a managed file.")

    @field_validator("content", mode="before")
    def validate_content(cls, value: JsonValue) -> str:
        """Check that ``content`` is a string that is not blank, and keep it as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The content, unchanged.

        Raises:
            SERequiredChangeInvalidContent: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERequiredChangeInvalidContent(f"Invalid content: {value!r}.", "Must be a string that is not blank.")
        return value

    @field_validator("summary", mode="before")
    def validate_summary(cls, value: JsonValue) -> str:
        """Check that ``summary`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped summary.

        Raises:
            SERequiredChangeInvalidSummary: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERequiredChangeInvalidSummary(f"Invalid summary: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("caller", mode="before")
    def validate_caller(cls, value: JsonValue) -> str:
        """Check that ``caller`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped caller.

        Raises:
            SERequiredChangeInvalidCaller: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERequiredChangeInvalidCaller(f"Invalid caller: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("caller_kind", mode="before")
    def validate_caller_kind(cls, value: JsonValue) -> ChangeCaller:
        """Check that ``caller_kind`` is a change caller or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ChangeCaller: The caller kind.

        Raises:
            SERequiredChangeInvalidCallerKind: If the value is no change caller.
        """
        if isinstance(value, ChangeCaller):
            return value
        allowed = [caller.value for caller in ChangeCaller]
        if isinstance(value, str) and value.strip() in allowed:
            return ChangeCaller(value.strip())
        raise SERequiredChangeInvalidCallerKind(
            f"Invalid caller_kind: {value!r}.", f"Must be one of {', '.join(allowed)}."
        )

    @model_validator(mode="after")
    def validate_folder(self) -> RequiredChange:  # noqa: N804
        """Check that the file's path is in one of the harness folders.

        Returns:
            RequiredChange: The change itself.

        Raises:
            SERequiredChangeOutsideHarness: If the path is in none of ``HARNESS_FOLDERS``.
        """
        if not self.file.path.startswith(self.HARNESS_FOLDERS):
            raise SERequiredChangeOutsideHarness(
                f"Invalid file: {self.file.path!r}.", f"Must be in {', '.join(self.HARNESS_FOLDERS)}."
            )
        return self
