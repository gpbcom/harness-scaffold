from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.schedule.catalog.exception import (
    SEBoardScheduleCatalogInvalidAlwaysAllow,
    SEBoardScheduleCatalogInvalidCloudReason,
    SEBoardScheduleCatalogInvalidPermissions,
    SEBoardScheduleCatalogInvalidPrompt,
    SEBoardScheduleCatalogInvalidSchedule,
    SEBoardScheduleCatalogInvalidTaskName,
    SEBoardScheduleCatalogWideAllow,
)


class BoardScheduleCatalog(BaseModel):
    """The data of the scheduled babysit task (REQ-T13-12, UC-F6-08).

    Attributes:
        TASK_NAME_PATTERN (ClassVar[str]): The kebab-case shape of a task's name.
        WHOLE_COMMAND (ClassVar[str]): The command that may never be always allowed as a whole.
        model_config (ConfigDict): Forbids extra keys, freezes the model, reads aliases and field names, writes aliases.
        task_name (str): The name of the scheduled task, in kebab-case.
        prompt (str): The prompt of the task, on one line.
        schedule (str): When the task runs.
        permissions (List[str]): The permission prompts the first run asks.
        always_allow (List[str]): The commands the person may always allow.
        cloud_reason (str): Why the task cannot run in the cloud.
    """

    TASK_NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    WHOLE_COMMAND: ClassVar[str] = "hscaffold"

    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    )

    task_name: str = Field(alias="task-name", description="The name of the scheduled task, in kebab-case.")
    prompt: str = Field(description="The prompt of the task, on one line.")
    schedule: str = Field(description="When the task runs.")
    permissions: List[str] = Field(description="The permission prompts the first run asks.")
    always_allow: List[str] = Field(alias="always-allow", description="The commands the person may always allow.")
    cloud_reason: str = Field(alias="cloud-reason", description="Why the task cannot run in the cloud.")

    @field_validator("task_name", mode="before")
    def validate_task_name(cls, value: JsonValue) -> str:
        """Check that ``task_name`` is a kebab-case name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEBoardScheduleCatalogInvalidTaskName: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.TASK_NAME_PATTERN, text):
            raise SEBoardScheduleCatalogInvalidTaskName(f"Invalid task_name: {value!r}.", "Must be a kebab-case name.")
        return text

    @field_validator("prompt", mode="before")
    def validate_prompt(cls, value: JsonValue) -> str:
        """Check that ``prompt`` is one non-empty line and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped prompt.

        Raises:
            SEBoardScheduleCatalogInvalidPrompt: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if len(text.splitlines()) != 1:
            raise SEBoardScheduleCatalogInvalidPrompt(f"Invalid prompt: {value!r}.", "Must be one non-empty line.")
        return text

    @field_validator("schedule", mode="before")
    def validate_schedule(cls, value: JsonValue) -> str:
        """Check that ``schedule`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped schedule.

        Raises:
            SEBoardScheduleCatalogInvalidSchedule: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardScheduleCatalogInvalidSchedule(f"Invalid schedule: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("permissions", mode="before")
    def validate_permissions(cls, value: JsonValue) -> List[str]:
        """Check that ``permissions`` holds non-empty strings only, at least one, and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped permissions.

        Raises:
            SEBoardScheduleCatalogInvalidPermissions: If the value is refused.
        """
        items = value if isinstance(value, (list, tuple)) else []
        texts = [item.strip() for item in items if isinstance(item, str) and item.strip()]
        if not items or len(texts) != len(items):
            raise SEBoardScheduleCatalogInvalidPermissions(
                f"Invalid permissions: {value!r}.", "Must be a non-empty list of non-empty strings."
            )
        return texts

    @field_validator("always_allow", mode="before")
    def validate_always_allow(cls, value: JsonValue) -> List[str]:
        """Check that ``always_allow`` holds non-empty strings, none of which allows too much, and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entries.

        Raises:
            SEBoardScheduleCatalogInvalidAlwaysAllow: If the value is not a list of non-empty strings.
            SEBoardScheduleCatalogWideAllow: If an entry is the whole command or ends with a wildcard.

        Notes:
            - The closing brackets of a rule such as ``Bash(hscaffold:*)`` are ignored when looking for the wildcard.
        """
        items = value if isinstance(value, (list, tuple)) else None
        texts = [item.strip() for item in items or [] if isinstance(item, str) and item.strip()]
        if items is None or len(texts) != len(items):
            raise SEBoardScheduleCatalogInvalidAlwaysAllow(
                f"Invalid always_allow: {value!r}.", "Must be a list of non-empty strings."
            )
        for text in texts:
            if text == cls.WHOLE_COMMAND or text.rstrip(")").endswith("*"):
                raise SEBoardScheduleCatalogWideAllow(
                    f"Invalid always_allow: {text!r} allows too much.", "Must name one command, with no wildcard."
                )
        return texts

    @field_validator("cloud_reason", mode="before")
    def validate_cloud_reason(cls, value: JsonValue) -> str:
        """Check that ``cloud_reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped reason.

        Raises:
            SEBoardScheduleCatalogInvalidCloudReason: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardScheduleCatalogInvalidCloudReason(
                f"Invalid cloud_reason: {value!r}.", "Must be a non-empty string."
            )
        return text
