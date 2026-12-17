from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.step.enums import SetupStepKind, SetupStepState
from hscaffold.model.module.setup.step.exception import (
    SESetupStepInvalidEndedAt,
    SESetupStepInvalidFiles,
    SESetupStepInvalidId,
    SESetupStepInvalidOrder,
    SESetupStepInvalidReason,
    SESetupStepInvalidStartedAt,
    SESetupStepInvalidState,
    SESetupStepInvalidTitle,
)


class SetupStep(BaseModel):
    """One step of the setup, with its state.

    Attributes:
        ORDER_MIN (ClassVar[int]): The lowest ``order``.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The kind of the step, then a colon and a name when the kind has several steps.
        title (str): What the step does, in a few words.
        order (int): The place of the step in the run, from ``ORDER_MIN``.
        state (SetupStepState): The state of the step.
        files (List[str]): The relative POSIX paths the step writes.
        started_at (Optional[datetime]): When the step started, in UTC.
        ended_at (Optional[datetime]): When the step ended, in UTC.
        reason (Optional[str]): Why the step failed or was skipped.
    """

    ORDER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    id: str = Field(description="The kind of the step, then a colon and a name when the kind has several steps.")
    title: str = Field(description="What the step does, in a few words.")
    order: int = Field(description="The place of the step in the run.")
    state: SetupStepState = Field(description="The state of the step.")
    files: List[str] = Field(description="The relative POSIX paths the step writes.")
    started_at: Optional[datetime] = Field(default=None, description="When the step started, in UTC.")
    ended_at: Optional[datetime] = Field(default=None, description="When the step ended, in UTC.")
    reason: Optional[str] = Field(default=None, description="Why the step failed or was skipped.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a kind, or a kind and a name, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SESetupStepInvalidId: If the value is no string, has an unknown kind or a bad name.
        """
        text = value.strip() if isinstance(value, str) else ""
        kind, colon, name = text.partition(":")
        kinds = [item.value for item in SetupStepKind]
        if kind not in kinds or (colon and (not name or any(char.isspace() for char in name))):
            raise SESetupStepInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be a kind, or a kind and a name with no space after a colon. The kinds are {', '.join(kinds)}.",
            )
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SESetupStepInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESetupStepInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("order", mode="before")
    def validate_order(cls, value: JsonValue) -> int:
        """Check that ``order`` is an integer from ``ORDER_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The order.

        Raises:
            SESetupStepInvalidOrder: If the value is no integer, is a boolean or is too low.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ORDER_MIN:
            raise SESetupStepInvalidOrder(f"Invalid order: {value!r}.", f"Must be an integer from {cls.ORDER_MIN}.")
        return value

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> SetupStepState:
        """Check that ``state`` is a state or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SetupStepState: The state.

        Raises:
            SESetupStepInvalidState: If the value is no state.
        """
        if isinstance(value, SetupStepState):
            return value
        allowed = [state.value for state in SetupStepState]
        if isinstance(value, str) and value in allowed:
            return SetupStepState(value)
        raise SESetupStepInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of unique relative POSIX paths and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SESetupStepInvalidFiles: If the value is no list or a path is not a unique relative POSIX path.
        """
        action = "Must be a list of unique relative POSIX paths, with no drive and no . or .. part."
        if not isinstance(value, list):
            raise SESetupStepInvalidFiles(f"Invalid files: {value!r}.", action)
        paths: List[str] = []
        for item in value:
            path = item.strip() if isinstance(item, str) else ""
            bad = (
                not path
                or "\\" in path
                or path.startswith("/")
                or path[1:2] == ":"
                or any(part in ("", ".", "..") for part in path.split("/"))
                or path in paths
            )
            if bad:
                raise SESetupStepInvalidFiles(f"Invalid files: {value!r}.", action)
            paths.append(path)
        return paths

    @field_validator("started_at", mode="before")
    def validate_started_at(cls, value: JsonValue) -> Optional[datetime]:
        """Check that ``started_at`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SESetupStepInvalidStartedAt: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime, None] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SESetupStepInvalidStartedAt(
                f"Invalid started-at: {value!r}.", "Must be a timezone-aware ISO 8601 time."
            )
        return moment.astimezone(UTC)

    @field_validator("ended_at", mode="before")
    def validate_ended_at(cls, value: JsonValue) -> Optional[datetime]:
        """Check that ``ended_at`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[datetime]: The time in UTC, or ``None``.

        Raises:
            SESetupStepInvalidEndedAt: If the value is no timezone-aware time.
        """
        if value is None:
            return None
        moment: Union[JsonValue, datetime, None] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SESetupStepInvalidEndedAt(f"Invalid ended-at: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SESetupStepInvalidReason: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESetupStepInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string.")
        return text

    ############################
    # Internal Helpers Methods #
    ############################

    def _with(self, changes: Dict[str, Union[datetime, str, SetupStepState, None]]) -> SetupStep:
        """Build a validated copy with some fields changed.

        Args:
            changes (Dict[str, Union[datetime, str, SetupStepState, None]]): The new values, by field key in kebab-case.

        Returns:
            SetupStep: The new step.
        """
        data = self.model_dump(by_alias=True)
        data.update(changes)
        return SetupStep.model_validate(data)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def kind(self) -> SetupStepKind:
        """Give the kind of the step.

        Returns:
            SetupStepKind: The kind before the first colon of ``id``.
        """
        return SetupStepKind(self.id.partition(":")[0])

    def needs_run(self) -> bool:
        """Tell whether the step still has to run.

        Returns:
            bool: ``True`` when the state is pending, running or failed.
        """
        return self.state in (SetupStepState.PENDING, SetupStepState.RUNNING, SetupStepState.FAILED)

    def is_finished(self) -> bool:
        """Tell whether the step is finished.

        Returns:
            bool: ``True`` when the state is done or skipped.
        """
        return self.state in (SetupStepState.DONE, SetupStepState.SKIPPED)

    def as_pending(self) -> SetupStep:
        """Give the step back to pending.

        Returns:
            SetupStep: A pending step with no times and no reason.
        """
        return self._with({"state": SetupStepState.PENDING, "started-at": None, "ended-at": None, "reason": None})

    def as_running(self, at: datetime) -> SetupStep:
        """Mark the step as running.

        Args:
            at (datetime): When it started.

        Returns:
            SetupStep: A running step.
        """
        return self._with({"state": SetupStepState.RUNNING, "started-at": at, "ended-at": None, "reason": None})

    def as_done(self, at: datetime) -> SetupStep:
        """Mark the step as done.

        Args:
            at (datetime): When it ended.

        Returns:
            SetupStep: A done step, with its start kept.
        """
        return self._with({"state": SetupStepState.DONE, "ended-at": at, "reason": None})

    def as_failed(self, at: datetime, reason: str) -> SetupStep:
        """Mark the step as failed.

        Args:
            at (datetime): When it ended.
            reason (str): Why it failed.

        Returns:
            SetupStep: A failed step.
        """
        return self._with({"state": SetupStepState.FAILED, "ended-at": at, "reason": reason})

    def as_skipped(self, at: datetime, reason: str) -> SetupStep:
        """Mark the step as skipped.

        Args:
            at (datetime): When it was skipped.
            reason (str): Why it was skipped.

        Returns:
            SetupStep: A skipped step.
        """
        return self._with({"state": SetupStepState.SKIPPED, "ended-at": at, "reason": reason})
