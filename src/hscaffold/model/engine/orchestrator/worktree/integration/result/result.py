from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.integration.forward.exception import (
    SEInvalidForwardedChangeException,
)
from hscaffold.model.engine.orchestrator.worktree.integration.forward.forward import ForwardedChange
from hscaffold.model.engine.orchestrator.worktree.integration.result.exception import (
    SEIntegrationResultConflictWithoutTask,
    SEIntegrationResultInvalidAppended,
    SEIntegrationResultInvalidConflictOwners,
    SEIntegrationResultInvalidConflictTask,
    SEIntegrationResultInvalidForwarded,
    SEIntegrationResultInvalidIntegrated,
    SEIntegrationResultInvalidPending,
    SEIntegrationResultInvalidRefused,
)


class IntegrationResult(BaseModel):
    """What integrating the hand-offs of one wave did.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        TASK_PATTERN (ClassVar[str]): The shape of a task identifier.
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path: no leading slash, backslash, empty or
            ``..`` part.
        integrated (List[str]): The identifiers of the tasks applied, in the order applied.
        refused (Dict[str, List[str]]): Each refused task mapped to its files outside its task.
        appended (Dict[str, List[str]]): Each task mapped to the new paths appended to its files.
        conflict_task (Optional[str]): The identifier of the task whose patch did not apply.
        conflict_owners (Dict[str, str]): Each conflicting path mapped to the task that owns it.
        pending (List[str]): The identifiers of the tasks not tried after the conflict.
        forwarded (List[ForwardedChange]): The changes to other tasks' existing files, sent to their owners.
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

    integrated: List[str] = Field(default=[], description="The identifiers of the tasks applied, in order.")
    refused: Dict[str, List[str]] = Field(
        default={}, description="Each refused task mapped to its files outside its task."
    )
    appended: Dict[str, List[str]] = Field(
        default={}, description="Each task mapped to the new paths appended to its files."
    )
    conflict_task: Optional[str] = Field(
        default=None, description="The identifier of the task whose patch did not apply."
    )
    conflict_owners: Dict[str, str] = Field(
        default={}, description="Each conflicting path mapped to the task that owns it."
    )
    pending: List[str] = Field(default=[], description="The identifiers of the tasks not tried after the conflict.")
    forwarded: List[ForwardedChange] = Field(
        default=[], description="The changes to other tasks' existing files, sent to their owners."
    )

    @field_validator("integrated", mode="before")
    def validate_integrated(cls, value: JsonValue) -> List[str]:
        """Check that ``integrated`` is a list of identifiers and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped identifiers, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidIntegrated: If the value is no list of identifiers.
        """
        if value is None:
            return []
        items = [item.strip() if isinstance(item, str) else "" for item in value] if isinstance(value, list) else []
        if not isinstance(value, list) or any(not re.fullmatch(cls.TASK_PATTERN, item) for item in items):
            raise SEIntegrationResultInvalidIntegrated(
                f"Invalid integrated: {value!r}.", "Must be a list of task identifiers."
            )
        return items

    @field_validator("refused", mode="before")
    def validate_refused(cls, value: JsonValue) -> Dict[str, List[str]]:
        """Check that ``refused`` maps identifiers to lists of relative paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, List[str]]: The stripped mapping, or an empty one for None.

        Raises:
            SEIntegrationResultInvalidRefused: If the value is no such mapping.
        """
        if value is None:
            return {}
        stripped = (
            {
                (task.strip() if isinstance(task, str) else ""): [
                    path.strip() if isinstance(path, str) else "" for path in paths
                ]
                for task, paths in value.items()
                if isinstance(paths, list)
            }
            if isinstance(value, dict)
            else {}
        )
        if (
            not isinstance(value, dict)
            or len(stripped) != len(value)
            or any(
                not re.fullmatch(cls.TASK_PATTERN, task) or any(not re.fullmatch(cls.PATH_PATTERN, p) for p in paths)
                for task, paths in stripped.items()
            )
        ):
            raise SEIntegrationResultInvalidRefused(
                f"Invalid refused: {value!r}.", "Must map task identifiers to lists of relative paths."
            )
        return stripped

    @field_validator("appended", mode="before")
    def validate_appended(cls, value: JsonValue) -> Dict[str, List[str]]:
        """Check that ``appended`` maps identifiers to lists of relative paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, List[str]]: The stripped mapping, or an empty one for None.

        Raises:
            SEIntegrationResultInvalidAppended: If the value is no such mapping.
        """
        if value is None:
            return {}
        stripped = (
            {
                (task.strip() if isinstance(task, str) else ""): [
                    path.strip() if isinstance(path, str) else "" for path in paths
                ]
                for task, paths in value.items()
                if isinstance(paths, list)
            }
            if isinstance(value, dict)
            else {}
        )
        if (
            not isinstance(value, dict)
            or len(stripped) != len(value)
            or any(
                not re.fullmatch(cls.TASK_PATTERN, task) or any(not re.fullmatch(cls.PATH_PATTERN, p) for p in paths)
                for task, paths in stripped.items()
            )
        ):
            raise SEIntegrationResultInvalidAppended(
                f"Invalid appended: {value!r}.", "Must map task identifiers to lists of relative paths."
            )
        return stripped

    @field_validator("conflict_task", mode="before")
    def validate_conflict_task(cls, value: JsonValue) -> Optional[str]:
        """Check that ``conflict_task`` is an identifier, or None.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped identifier, or None.

        Raises:
            SEIntegrationResultInvalidConflictTask: If the value is neither None nor an identifier.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEIntegrationResultInvalidConflictTask(
                f"Invalid conflict_task: {value!r}.", "Must be a task identifier."
            )
        return text

    @field_validator("conflict_owners", mode="before")
    def validate_conflict_owners(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``conflict_owners`` maps relative paths to identifiers.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The stripped mapping, or an empty one for None.

        Raises:
            SEIntegrationResultInvalidConflictOwners: If the value is no such mapping.
        """
        if value is None:
            return {}
        stripped = (
            {
                (path.strip() if isinstance(path, str) else ""): (owner.strip() if isinstance(owner, str) else "")
                for path, owner in value.items()
            }
            if isinstance(value, dict)
            else {}
        )
        if (
            not isinstance(value, dict)
            or len(stripped) != len(value)
            or any(
                not re.fullmatch(cls.PATH_PATTERN, path) or not re.fullmatch(cls.TASK_PATTERN, owner)
                for path, owner in stripped.items()
            )
        ):
            raise SEIntegrationResultInvalidConflictOwners(
                f"Invalid conflict_owners: {value!r}.", "Must map relative paths to task identifiers."
            )
        return stripped

    @field_validator("pending", mode="before")
    def validate_pending(cls, value: JsonValue) -> List[str]:
        """Check that ``pending`` is a list of identifiers and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped identifiers, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidPending: If the value is no list of identifiers.
        """
        if value is None:
            return []
        items = [item.strip() if isinstance(item, str) else "" for item in value] if isinstance(value, list) else []
        if not isinstance(value, list) or any(not re.fullmatch(cls.TASK_PATTERN, item) for item in items):
            raise SEIntegrationResultInvalidPending(
                f"Invalid pending: {value!r}.", "Must be a list of task identifiers."
            )
        return items

    @field_validator("forwarded", mode="before")
    def validate_forwarded(cls, value: Union[JsonValue, List[ForwardedChange]]) -> List[ForwardedChange]:
        """Check that ``forwarded`` is a list of forwarded changes or of their mappings.

        Args:
            value (Union[JsonValue, List[ForwardedChange]]): The raw input.

        Returns:
            List[ForwardedChange]: The changes, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidForwarded: If the value is no list of forwarded changes.
        """
        if value is None:
            return []
        action = "Must be a list of forwarded changes."
        if not isinstance(value, list):
            raise SEIntegrationResultInvalidForwarded(f"Invalid forwarded: {value!r}.", action)
        try:
            return [ForwardedChange.model_validate(item) for item in value]
        except (SEInvalidForwardedChangeException, ValidationError) as error:
            raise SEIntegrationResultInvalidForwarded(f"Invalid forwarded: {value!r}.", action) from error

    @model_validator(mode="after")
    def validate_conflict(self) -> IntegrationResult:  # noqa: N804
        """Check that a conflict is described only with a ``conflict_task``.

        Returns:
            IntegrationResult: The result itself.

        Raises:
            SEIntegrationResultConflictWithoutTask: If owners or pending tasks come without a conflict task.
        """
        if self.conflict_task is None and (self.conflict_owners or self.pending):
            raise SEIntegrationResultConflictWithoutTask(
                f"Invalid conflict_task: {self.conflict_task!r}.",
                "Must be set when conflict_owners or pending are not empty.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def stopped(self) -> bool:
        """Tell whether a conflict stopped the wave.

        Returns:
            bool: True when ``conflict_task`` is set.
        """
        return self.conflict_task is not None
