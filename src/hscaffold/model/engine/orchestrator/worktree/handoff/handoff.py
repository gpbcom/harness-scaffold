from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffBlockedWithoutBlockers,
    SEHandoffInvalidAssumptions,
    SEHandoffInvalidBaseTree,
    SEHandoffInvalidBlockedBy,
    SEHandoffInvalidFiles,
    SEHandoffInvalidPatch,
    SEHandoffInvalidStatus,
    SEHandoffInvalidTask,
)


class Handoff(BaseModel):
    """The uncommitted patch a worker hands off for its task (E-F5-04).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        TASK_PATTERN (ClassVar[str]): The shape of a task identifier.
        TREE_PATTERN (ClassVar[str]): The shape of a Git object id, once lower-cased.
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path: no leading slash, backslash, empty or
            ``..`` part.
        task (str): The identifier of the task.
        base_tree (str): The Git object id of the tree the patch applies to.
        patch (str): The relative path of the patch file, ending in ``.patch``.
        files (List[str]): The relative paths the patch changes, without duplicates.
        status (HandoffStatus): How the task ended.
        blocked_by (List[str]): What blocks the task, one entry per blocking file.
        assumptions (List[str]): The assumptions the worker made.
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
    TREE_PATTERN: ClassVar[str] = r"^([0-9a-f]{40}|[0-9a-f]{64})$"
    PATH_PATTERN: ClassVar[str] = r"^(?!/)(?!.*\\)(?!(.*/)?\.\.(/|$))[^/]+(/[^/]+)*$"

    task: str = Field(description="The identifier of the task.")
    base_tree: str = Field(description="The Git object id of the tree the patch applies to.")
    patch: str = Field(description="The relative path of the patch file, ending in .patch.")
    files: List[str] = Field(description="The relative paths the patch changes, without duplicates.")
    status: HandoffStatus = Field(description="How the task ended.")
    blocked_by: List[str] = Field(default=[], description="What blocks the task, one entry per blocking file.")
    assumptions: List[str] = Field(default=[], description="The assumptions the worker made.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is an identifier and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped identifier.

        Raises:
            SEHandoffInvalidTask: If the value is no string or not an identifier.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEHandoffInvalidTask(f"Invalid task: {value!r}.", "Must be an identifier, as K03.")
        return text

    @field_validator("base_tree", mode="before")
    def validate_base_tree(cls, value: JsonValue) -> str:
        """Check that ``base_tree`` is a Git object id, strip and lower-case it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The lower-cased object id.

        Raises:
            SEHandoffInvalidBaseTree: If the value is no string or not 40 or 64 hexadecimal characters.
        """
        text = value.strip().lower() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TREE_PATTERN, text):
            raise SEHandoffInvalidBaseTree(f"Invalid base_tree: {value!r}.", "Must be 40 or 64 hexadecimal characters.")
        return text

    @field_validator("patch", mode="before")
    def validate_patch(cls, value: JsonValue) -> str:
        """Check that ``patch`` is a relative path ending in ``.patch`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEHandoffInvalidPatch: If the value is no such path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PATH_PATTERN, text) or not text.endswith(".patch"):
            raise SEHandoffInvalidPatch(
                f"Invalid patch: {value!r}.", "Must be a relative path ending in .patch, as pending/K03.patch."
            )
        return text

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of distinct relative paths and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, in the given order.

        Raises:
            SEHandoffInvalidFiles: If the value is no list of distinct relative paths.
        """
        items = [item.strip() if isinstance(item, str) else "" for item in value] if isinstance(value, list) else []
        if (
            not isinstance(value, list)
            or any(not re.fullmatch(cls.PATH_PATTERN, item) for item in items)
            or len(set(items)) != len(items)
        ):
            raise SEHandoffInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of distinct relative paths.")
        return items

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> HandoffStatus:
        """Check that ``status`` is a handoff status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            HandoffStatus: The status.

        Raises:
            SEHandoffInvalidStatus: If the value is no handoff status.
        """
        if isinstance(value, str) and value in {status.value for status in HandoffStatus}:
            return HandoffStatus(value)
        raise SEHandoffInvalidStatus(
            f"Invalid status: {value!r}.",
            f"Must be one of {', '.join(status.value for status in HandoffStatus)}.",
        )

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_by`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entries, or an empty list for None.

        Raises:
            SEHandoffInvalidBlockedBy: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEHandoffInvalidBlockedBy(f"Invalid blocked_by: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> List[str]:
        """Check that ``assumptions`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entries, or an empty list for None.

        Raises:
            SEHandoffInvalidAssumptions: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEHandoffInvalidAssumptions(
                f"Invalid assumptions: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_blockers(self) -> Handoff:  # noqa: N804
        """Check that a blocked hand-off says what blocks it.

        Returns:
            Handoff: The hand-off itself.

        Raises:
            SEHandoffBlockedWithoutBlockers: If the status is blocked and ``blocked_by`` is empty.
        """
        if self.status == HandoffStatus.BLOCKED and not self.blocked_by:
            raise SEHandoffBlockedWithoutBlockers(
                f"Invalid blocked_by: {self.blocked_by!r}.", "Must list what blocks a blocked hand-off."
            )
        return self
