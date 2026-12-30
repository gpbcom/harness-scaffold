from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.exception import (
    SEDoneReportInvalidBase,
    SEDoneReportInvalidChanged,
    SEDoneReportInvalidReused,
    SEDoneReportInvalidTicket,
    SEDoneReportInvalidVerdicts,
)
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict


class DoneReport(BaseModel):
    """The outcome of the done check of one ticket: one verdict per check (UC-F5-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ID of the ticket checked.
        base (Optional[str]): The reference the ticket was merged onto, such as ``origin/develop``.
        changed (List[str]): The changed relative POSIX paths.
        verdicts (List[DoneVerdict]): The verdict of each check, at least one.
        reused (bool): Whether the verdict of the last passing run was reused, the code being unchanged.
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

    ticket: str = Field(description="The ID of the ticket checked.")
    base: Optional[str] = Field(default=None, description="The reference the ticket was merged onto.")
    changed: List[str] = Field(default=[], description="The changed relative POSIX paths.")
    verdicts: List[DoneVerdict] = Field(description="The verdict of each check, at least one.")

    reused: bool = Field(
        default=False,
        description="Whether the verdict of the last passing run was reused, the code being unchanged.",
    )

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SEDoneReportInvalidTicket: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoneReportInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("base", mode="before")
    def validate_base(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``base`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped reference, or ``None``.

        Raises:
            SEDoneReportInvalidBase: If the value is no non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDoneReportInvalidBase(f"Invalid base: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("changed", mode="before")
    def validate_changed(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``changed`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEDoneReportInvalidChanged: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEDoneReportInvalidChanged(
                f"Invalid changed: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("verdicts", mode="before")
    def validate_verdicts(cls, value: JsonValue) -> List[DoneVerdict]:
        """Check that ``verdicts`` is a non-empty list of verdicts and validate each one.

        Args:
            value (JsonValue): The raw input, each item a ``DoneVerdict`` or a dictionary that is one.

        Returns:
            List[DoneVerdict]: The verdicts.

        Raises:
            SEDoneReportInvalidVerdicts: If the value is no non-empty list of verdicts.
        """
        if not isinstance(value, list) or not value:
            raise SEDoneReportInvalidVerdicts(
                f"Invalid verdicts: {value!r}.",
                "Must be a non-empty list of verdicts.",
            )
        verdicts: List[DoneVerdict] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, DoneVerdict):
                verdicts.append(item)
                continue
            if not isinstance(item, dict):
                raise SEDoneReportInvalidVerdicts(
                    f"Invalid verdicts: item {position} is {item!r}.",
                    "Each verdict must be a dictionary of the verdict's keys.",
                )
            try:
                verdicts.append(DoneVerdict.model_validate(item))
            except ValidationError as error:
                raise SEDoneReportInvalidVerdicts(
                    f"Invalid verdicts: item {position} is refused.",
                    "Fix that verdict's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEDoneReportInvalidVerdicts(
                    f"Invalid verdicts: item {position} is refused. {error.cause}",
                    "Fix that verdict's field.",
                ) from error
        return verdicts

    @field_validator("reused", mode="before")
    def validate_reused(cls, value: Optional[JsonValue]) -> bool:
        """Check that ``reused`` is a boolean, and turn ``None`` into ``False``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEDoneReportInvalidReused: If the value is no boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEDoneReportInvalidReused(f"Invalid reused: {value!r}.", "Must be a boolean.")
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def passed(self) -> bool:
        """Tell whether no verdict failed.

        Returns:
            bool: True when no verdict is ``FAILED``.
        """
        return not self.failed

    @property
    def failed(self) -> List[DoneVerdict]:
        """Give the failed verdicts.

        Returns:
            List[DoneVerdict]: The ``FAILED`` verdicts, in order.
        """
        return [verdict for verdict in self.verdicts if verdict.status is DoneStatus.FAILED]
