from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.fix.claim.exception import (
    SEBlockerClaimInvalidChange,
    SEBlockerClaimInvalidCheck,
    SEBlockerClaimInvalidFile,
    SEBlockerClaimInvalidTask,
)


class BlockerClaim(BaseModel):
    """A worker's claim that a file outside its task blocks it (BR-F5-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        TASK_PATTERN (ClassVar[str]): The shape of a task identifier.
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path: no leading slash, backslash, empty or
            ``..`` part.
        task (str): The identifier of the blocked task.
        file (str): The relative posix path of the claimed file.
        change (str): What to change in the file.
        check (Optional[str]): The named check, a test path or a node id ``<path>::<name>``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    TASK_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
    PATH_PATTERN: ClassVar[str] = r"^(?!/)(?!.*\\)(?!(.*/)?\.\.(/|$))[^/]+(/[^/]+)*$"

    task: str = Field(description="The identifier of the blocked task.")
    file: str = Field(description="The relative posix path of the claimed file.")
    change: str = Field(default="", description="What to change in the file.")
    check: Optional[str] = Field(default=None, description="The named check, a test path or a node id.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a task identifier and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped task.

        Raises:
            SEBlockerClaimInvalidTask: If the value is not a task identifier.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEBlockerClaimInvalidTask(f"Invalid task: {value!r}.", "Must be a task identifier.")
        return text

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative posix path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped file.

        Raises:
            SEBlockerClaimInvalidFile: If the value is not a relative posix path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PATH_PATTERN, text):
            raise SEBlockerClaimInvalidFile(f"Invalid file: {value!r}.", "Must be a relative posix path.")
        return text

    @field_validator("change", mode="before")
    def validate_change(cls, value: JsonValue) -> str:
        """Check that ``change`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped change, or an empty string for None.

        Raises:
            SEBlockerClaimInvalidChange: If the value is neither None nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEBlockerClaimInvalidChange(f"Invalid change: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> Optional[str]:
        """Check that ``check`` names a relative test path or node id, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name, or None for None or an empty string.

        Raises:
            SEBlockerClaimInvalidCheck: If the part before ``::`` is no relative posix path.
        """
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PATH_PATTERN, text.split("::", 1)[0]):
            raise SEBlockerClaimInvalidCheck(
                f"Invalid check: {value!r}.", "Must be a relative test path or a node id <path>::<name>."
            )
        return text
