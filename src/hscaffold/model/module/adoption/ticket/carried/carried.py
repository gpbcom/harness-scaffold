from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.ticket.carried.exception import (
    SECarriedTicketInvalidCard,
    SECarriedTicketInvalidCarried,
    SECarriedTicketInvalidDone,
    SECarriedTicketInvalidFolder,
    SECarriedTicketInvalidIntegrated,
    SECarriedTicketInvalidNextCommand,
    SECarriedTicketInvalidOwnFiles,
    SECarriedTicketInvalidPullRequest,
    SECarriedTicketInvalidSource,
    SECarriedTicketInvalidStage,
    SECarriedTicketInvalidTasks,
    SECarriedTicketInvalidTicket,
    SECarriedTicketInvalidTitle,
    SECarriedTicketTooManyIntegrated,
)
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage, DoneCheck


class CarriedTicket(BaseModel):
    """One open ticket of the other harness, as read (UC-F2-10).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        TICKET_PATTERN (ClassVar[str]): The pattern of a roadmap ticket id.
        ticket (str): The ticket id.
        source (CarrySource): The harness the ticket comes from.
        stage (CarryStage): Where the ticket stands.
        title (str): The title of the ticket.
        folder (str): The ticket folder, as a repository path.
        tasks (int): The number of tasks in the plan.
        integrated (List[str]): The ids of the integrated tasks.
        own_files (List[str]): The files the ticket owns.
        next_command (str): The command that continues the ticket.
        card (CardCheck): What the board showed for the ticket.
        pull_request (Optional[str]): The address or number of its open pull request.
        carried (bool): Whether an earlier run carried it over already.
        done (DoneCheck): Whether the ticket is open, done, or not settled by the board and Git.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d{1,2}\.\d{2}$"
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    ticket: str = Field(description="The ticket id.")
    source: CarrySource = Field(description="The harness the ticket comes from.")
    stage: CarryStage = Field(description="Where the ticket stands.")
    title: str = Field(description="The title of the ticket.")
    folder: str = Field(description="The ticket folder, as a repository path.")
    tasks: int = Field(default=0, description="The number of tasks in the plan.")
    integrated: List[str] = Field(default=[], description="The ids of the integrated tasks.")
    own_files: List[str] = Field(default=[], description="The files the ticket owns.")
    next_command: str = Field(description="The command that continues the ticket.")
    card: CardCheck = Field(default=CardCheck.NOT_CHECKED, description="What the board showed for the ticket.")
    pull_request: Optional[str] = Field(default=None, description="The address or number of its open pull request.")
    carried: bool = Field(default=False, description="Whether an earlier run carried it over already.")
    done: DoneCheck = Field(
        default=DoneCheck.NOT_CHECKED,
        description="Whether the ticket is open, done, or not settled by the board and Git.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a roadmap ticket id, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket id.

        Raises:
            SECarriedTicketInvalidTicket: If the value is refused.
        """
        if not isinstance(value, str) or not fullmatch(cls.TICKET_PATTERN, value.strip()):
            raise SECarriedTicketInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket id such as T1.01.")
        return value.strip()

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> CarrySource:
        """Check that ``source`` is a ``CarrySource`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CarrySource: The member.

        Raises:
            SECarriedTicketInvalidSource: If the value is refused.
        """
        if isinstance(value, CarrySource):
            return value
        allowed = [member.value for member in CarrySource]
        if isinstance(value, str) and value.strip() in allowed:
            return CarrySource(value.strip())
        raise SECarriedTicketInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("stage", mode="before")
    def validate_stage(cls, value: JsonValue) -> CarryStage:
        """Check that ``stage`` is a ``CarryStage`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CarryStage: The member.

        Raises:
            SECarriedTicketInvalidStage: If the value is refused.
        """
        if isinstance(value, CarryStage):
            return value
        allowed = [member.value for member in CarryStage]
        if isinstance(value, str) and value.strip() in allowed:
            return CarryStage(value.strip())
        raise SECarriedTicketInvalidStage(f"Invalid stage: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECarriedTicketInvalidTitle: If the value is refused.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECarriedTicketInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> str:
        """Check that ``folder`` is a relative repository path with forward slashes, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SECarriedTicketInvalidFolder: If the value is refused.
        """
        path = value.strip() if isinstance(value, str) else ""
        if "\\" in path or any(segment in ("", ".", "..") for segment in path.split("/")):
            raise SECarriedTicketInvalidFolder(
                f"Invalid folder: {value!r}.", "Must be a relative repository path with forward slashes."
            )
        return path

    @field_validator("tasks", mode="before")
    def validate_tasks(cls, value: JsonValue) -> int:
        """Check that ``tasks`` is an integer of 0 or more, and turn ``None`` into 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count, 0 for None.

        Raises:
            SECarriedTicketInvalidTasks: If the value is refused.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SECarriedTicketInvalidTasks(f"Invalid tasks: {value!r}.", "Must be an integer of 0 or more.")
        return value

    @field_validator("integrated", mode="before")
    def validate_integrated(cls, value: JsonValue) -> List[str]:
        """Check that ``integrated`` is a list of non-empty strings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for None.

        Raises:
            SECarriedTicketInvalidIntegrated: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECarriedTicketInvalidIntegrated(
                f"Invalid integrated: {value!r}.", "Must be a list of non-empty strings."
            )
        stripped = [item.strip() for item in value if isinstance(item, str)]
        if len(set(stripped)) != len(stripped):
            raise SECarriedTicketInvalidIntegrated(
                f"Invalid integrated: {value!r}.", "Must be a list without duplicates."
            )
        return stripped

    @field_validator("own_files", mode="before")
    def validate_own_files(cls, value: JsonValue) -> List[str]:
        """Check that ``own_files`` is a list of non-empty strings, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for None.

        Raises:
            SECarriedTicketInvalidOwnFiles: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECarriedTicketInvalidOwnFiles(
                f"Invalid own_files: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("next_command", mode="before")
    def validate_next_command(cls, value: JsonValue) -> str:
        """Check that ``next_command`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECarriedTicketInvalidNextCommand: If the value is refused.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECarriedTicketInvalidNextCommand(f"Invalid next_command: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("card", mode="before")
    def validate_card(cls, value: JsonValue) -> CardCheck:
        """Check that ``card`` is a ``CardCheck`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CardCheck: The member.

        Raises:
            SECarriedTicketInvalidCard: If the value is refused.
        """
        if value is None:
            return CardCheck.NOT_CHECKED
        if isinstance(value, CardCheck):
            return value
        allowed = [member.value for member in CardCheck]
        if isinstance(value, str) and value.strip() in allowed:
            return CardCheck(value.strip())
        raise SECarriedTicketInvalidCard(f"Invalid card: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("pull_request", mode="before")
    def validate_pull_request(cls, value: JsonValue) -> Optional[str]:
        """Check that ``pull_request`` is ``None`` or a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or None.

        Raises:
            SECarriedTicketInvalidPullRequest: If the value is refused.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SECarriedTicketInvalidPullRequest(
                f"Invalid pull_request: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("carried", mode="before")
    def validate_carried(cls, value: JsonValue) -> bool:
        """Check that ``carried`` is a boolean, and turn ``None`` into False.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag, False for None.

        Raises:
            SECarriedTicketInvalidCarried: If the value is refused.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SECarriedTicketInvalidCarried(f"Invalid carried: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("done", mode="before")
    def validate_done(cls, value: JsonValue) -> DoneCheck:
        """Check that ``done`` is a ``DoneCheck`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DoneCheck: The member, ``DoneCheck.NOT_CHECKED`` for None.

        Raises:
            SECarriedTicketInvalidDone: If the value is refused.
        """
        if value is None:
            return DoneCheck.NOT_CHECKED
        if isinstance(value, DoneCheck):
            return value
        allowed = [member.value for member in DoneCheck]
        if isinstance(value, str) and value.strip() in allowed:
            return DoneCheck(value.strip())
        raise SECarriedTicketInvalidDone(f"Invalid done: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @model_validator(mode="after")
    def validate_counts(self) -> CarriedTicket:  # noqa: N804
        """Check that no more tasks are integrated than the plan holds.

        Returns:
            CarriedTicket: The ticket.

        Raises:
            SECarriedTicketTooManyIntegrated: If ``integrated`` is longer than ``tasks``.
        """
        if len(self.integrated) > self.tasks:
            raise SECarriedTicketTooManyIntegrated(
                f"Invalid integrated: {self.integrated!r}.", f"Must be at most {self.tasks} task ids."
            )
        return self
