from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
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
        refused (List[ListEntry]): Each refused task with its files outside its task, dumped as a mapping.
        appended (List[ListEntry]): Each task with the new paths appended to its files, dumped as a mapping.
        conflict_task (Optional[str]): The identifier of the task whose patch did not apply.
        conflict_owners (List[TextEntry]): Each conflicting path with the task that owns it, dumped as a mapping.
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
    refused: List[ListEntry] = Field(default=[], description="Each refused task with its files outside its task.")
    appended: List[ListEntry] = Field(default=[], description="Each task with the new paths appended to its files.")
    conflict_task: Optional[str] = Field(
        default=None, description="The identifier of the task whose patch did not apply."
    )
    conflict_owners: List[TextEntry] = Field(
        default=[], description="Each conflicting path with the task that owns it."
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
    def validate_refused(cls, value: Union[JsonValue, List[ListEntry]]) -> List[ListEntry]:
        """Check that ``refused`` gives identifiers their lists of relative paths.

        Args:
            value (Union[JsonValue, List[ListEntry]]): The mapping, or a list of ``ListEntry`` or of their mappings.

        Returns:
            List[ListEntry]: The stripped entries in the order given, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidRefused: If the value is no such mapping or list, or names a task twice.
        """
        if value is None:
            return []
        message = "Must map task identifiers to lists of relative paths."
        if isinstance(value, list):
            try:
                entries = [ListEntry.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEIntegrationResultInvalidRefused(f"Invalid refused: {value!r}.", message) from error
            if len({entry.key for entry in entries}) != len(entries):
                raise SEIntegrationResultInvalidRefused(f"Invalid refused: {value!r}.", message)
            value = {entry.key: list(entry.values) for entry in entries}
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
            raise SEIntegrationResultInvalidRefused(f"Invalid refused: {value!r}.", message)
        return [ListEntry(key=task, values=paths) for task, paths in stripped.items()]

    @field_validator("appended", mode="before")
    def validate_appended(cls, value: Union[JsonValue, List[ListEntry]]) -> List[ListEntry]:
        """Check that ``appended`` gives identifiers their lists of relative paths.

        Args:
            value (Union[JsonValue, List[ListEntry]]): The mapping, or a list of ``ListEntry`` or of their mappings.

        Returns:
            List[ListEntry]: The stripped entries in the order given, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidAppended: If the value is no such mapping or list, or names a task twice.
        """
        if value is None:
            return []
        message = "Must map task identifiers to lists of relative paths."
        if isinstance(value, list):
            try:
                entries = [ListEntry.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEIntegrationResultInvalidAppended(f"Invalid appended: {value!r}.", message) from error
            if len({entry.key for entry in entries}) != len(entries):
                raise SEIntegrationResultInvalidAppended(f"Invalid appended: {value!r}.", message)
            value = {entry.key: list(entry.values) for entry in entries}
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
            raise SEIntegrationResultInvalidAppended(f"Invalid appended: {value!r}.", message)
        return [ListEntry(key=task, values=paths) for task, paths in stripped.items()]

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
    def validate_conflict_owners(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Check that ``conflict_owners`` gives relative paths their identifiers.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The mapping, or a list of ``TextEntry`` or of their mappings.

        Returns:
            List[TextEntry]: The stripped entries in the order given, or an empty list for None.

        Raises:
            SEIntegrationResultInvalidConflictOwners: If the value is no such mapping or list, or names a path twice.
        """
        if value is None:
            return []
        message = "Must map relative paths to task identifiers."
        if isinstance(value, list):
            try:
                entries = [TextEntry.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise SEIntegrationResultInvalidConflictOwners(
                    f"Invalid conflict_owners: {value!r}.", message
                ) from error
            if len({entry.key for entry in entries}) != len(entries):
                raise SEIntegrationResultInvalidConflictOwners(f"Invalid conflict_owners: {value!r}.", message)
            value = {entry.key: entry.value for entry in entries}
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
            raise SEIntegrationResultInvalidConflictOwners(f"Invalid conflict_owners: {value!r}.", message)
        return [TextEntry(key=path, value=owner) for path, owner in stripped.items()]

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

    @field_serializer("refused")
    def serialize_refused(self, refused: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``refused`` back as a mapping.

        Args:
            refused (List[ListEntry]): The entries of the field.

        Returns:
            Dict[str, List[str]]: Each task to its files, in the list's order.
        """
        return {entry.key: list(entry.values) for entry in refused}

    @field_serializer("appended")
    def serialize_appended(self, appended: List[ListEntry]) -> Dict[str, List[str]]:
        """Write ``appended`` back as a mapping.

        Args:
            appended (List[ListEntry]): The entries of the field.

        Returns:
            Dict[str, List[str]]: Each task to its paths, in the list's order.
        """
        return {entry.key: list(entry.values) for entry in appended}

    @field_serializer("conflict_owners")
    def serialize_conflict_owners(self, conflict_owners: List[TextEntry]) -> Dict[str, str]:
        """Write ``conflict_owners`` back as a mapping.

        Args:
            conflict_owners (List[TextEntry]): The entries of the field.

        Returns:
            Dict[str, str]: Each path to its task, in the list's order.
        """
        return {entry.key: entry.value for entry in conflict_owners}

    @property
    def stopped(self) -> bool:
        """Tell whether a conflict stopped the wave.

        Returns:
            bool: True when ``conflict_task`` is set.
        """
        return self.conflict_task is not None
