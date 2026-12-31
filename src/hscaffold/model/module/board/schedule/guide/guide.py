from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.module.board.schedule.guide.exception import (
    SEInvalidScheduleGuideException,
    SEScheduleGuideInvalidAlwaysAllow,
    SEScheduleGuideInvalidDisplayName,
    SEScheduleGuideInvalidFolder,
    SEScheduleGuideInvalidPermissions,
    SEScheduleGuideInvalidPrompt,
    SEScheduleGuideInvalidSchedule,
    SEScheduleGuideInvalidScheduler,
    SEScheduleGuideInvalidSteps,
    SEScheduleGuideInvalidTaskName,
    SEScheduleGuideInvalidTool,
)


class ScheduleGuide(BaseModel):
    """The guide to create the scheduled babysit task in one app (REQ-T13-12, UC-F6-08).

    Attributes:
        FIELD_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidScheduleGuideException]]]): The exception of each field.
        model_config (ConfigDict): Forbids extra keys, freezes the model, reads aliases and field names, writes aliases.
        tool (str): The id of the adapter.
        display_name (str): The name of the app.
        scheduler (str): The name of the app's scheduler.
        steps (List[str]): The steps to create the task.
        task_name (str): The name of the scheduled task.
        prompt (str): The prompt of the task.
        folder (str): The folder the task works in.
        schedule (str): When the task runs.
        permissions (List[str]): The permission prompts the first run asks.
        always_allow (List[str]): The commands the person may always allow.
    """

    FIELD_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidScheduleGuideException]]] = {
        "tool": SEScheduleGuideInvalidTool,
        "display_name": SEScheduleGuideInvalidDisplayName,
        "scheduler": SEScheduleGuideInvalidScheduler,
        "steps": SEScheduleGuideInvalidSteps,
        "task_name": SEScheduleGuideInvalidTaskName,
        "prompt": SEScheduleGuideInvalidPrompt,
        "folder": SEScheduleGuideInvalidFolder,
        "schedule": SEScheduleGuideInvalidSchedule,
        "permissions": SEScheduleGuideInvalidPermissions,
        "always_allow": SEScheduleGuideInvalidAlwaysAllow,
    }

    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    )

    tool: str = Field(description="The id of the adapter.")
    display_name: str = Field(alias="display-name", description="The name of the app.")
    scheduler: str = Field(description="The name of the app's scheduler.")
    steps: List[str] = Field(description="The steps to create the task.")
    task_name: str = Field(alias="task-name", description="The name of the scheduled task.")
    prompt: str = Field(description="The prompt of the task.")
    folder: str = Field(description="The folder the task works in.")
    schedule: str = Field(description="When the task runs.")
    permissions: List[str] = Field(description="The permission prompts the first run asks.")
    always_allow: List[str] = Field(alias="always-allow", description="The commands the person may always allow.")

    @field_validator("tool", "display_name", "scheduler", "task_name", "prompt", "folder", "schedule", mode="before")
    def validate_text(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a field is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being checked.

        Returns:
            str: The stripped text.

        Raises:
            SEInvalidScheduleGuideException: If the value is refused, as the subclass of its field.
        """
        field = str(info.field_name)
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise cls.FIELD_EXCEPTIONS[field](f"Invalid {field}: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("steps", "permissions", "always_allow", mode="before")
    def validate_texts(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a list holds non-empty strings only, at least one for ``steps``, and strip each.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being checked.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEInvalidScheduleGuideException: If the value is refused, as the subclass of its field.
        """
        field = str(info.field_name)
        items = value if isinstance(value, (list, tuple)) else None
        texts = [item.strip() for item in items or [] if isinstance(item, str) and item.strip()]
        if items is None or len(texts) != len(items) or (field == "steps" and not texts):
            raise cls.FIELD_EXCEPTIONS[field](f"Invalid {field}: {value!r}.", "Must be a list of non-empty strings.")
        return texts
