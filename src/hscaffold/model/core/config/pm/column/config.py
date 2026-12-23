from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.pm.column.exception import (
    SEProjectManagementColumnsConfigInvalidBacklog,
    SEProjectManagementColumnsConfigInvalidDone,
    SEProjectManagementColumnsConfigInvalidInReview,
    SEProjectManagementColumnsConfigInvalidPlanned,
    SEProjectManagementColumnsConfigInvalidReady,
    SEProjectManagementColumnsConfigInvalidRunning,
)


class ProjectManagementColumnsConfig(HarnessSection):
    """The ``project-management.columns`` section of harness.yaml, the tool's column of each ticket state.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``project-management.columns``.
        ACTION (ClassVar[str]): What to do about a refused column name.
        backlog (str): The column of a ticket not yet ready.
        ready (str): The column of a ticket ready to be planned.
        planned (str): The column of a planned ticket.
        running (str): The column of a running ticket.
        in_review (str): The column of a ticket in review.
        done (str): The column of a done ticket.

    Notes:
        - Two states may share one column (BR-F6-06).
    """

    SECTION: ClassVar[str] = "project-management.columns"
    ACTION: ClassVar[str] = "Must be a non-empty column name."

    backlog: str = Field(default="Backlog", description="The column of a ticket not yet ready.")
    ready: str = Field(default="Ready", description="The column of a ticket ready to be planned.")
    planned: str = Field(default="Planned", description="The column of a planned ticket.")
    running: str = Field(default="Running", description="The column of a running ticket.")
    in_review: str = Field(default="In review", description="The column of a ticket in review.")
    done: str = Field(default="Done", description="The column of a done ticket.")

    @field_validator("backlog", mode="before")
    def validate_backlog(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a ticket not yet ready is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidBacklog: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["backlog"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidBacklog(f"Invalid {cls.SECTION}.backlog: {value!r}.", cls.ACTION)

    @field_validator("ready", mode="before")
    def validate_ready(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a ticket ready to be planned is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidReady: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["ready"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidReady(f"Invalid {cls.SECTION}.ready: {value!r}.", cls.ACTION)

    @field_validator("planned", mode="before")
    def validate_planned(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a planned ticket is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidPlanned: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["planned"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidPlanned(f"Invalid {cls.SECTION}.planned: {value!r}.", cls.ACTION)

    @field_validator("running", mode="before")
    def validate_running(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a running ticket is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidRunning: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["running"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidRunning(f"Invalid {cls.SECTION}.running: {value!r}.", cls.ACTION)

    @field_validator("in_review", mode="before")
    def validate_in_review(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a ticket in review is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidInReview: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["in_review"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidInReview(
            f"Invalid {cls.SECTION}.in-review: {value!r}.", cls.ACTION
        )

    @field_validator("done", mode="before")
    def validate_done(cls, value: JsonValue) -> JsonValue:
        """Check that the column of a done ticket is a non-empty name.

        Args:
            value (JsonValue): The raw name, or ``None``.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SEProjectManagementColumnsConfigInvalidDone: If the value is not a non-empty string.
        """
        if value is None:
            return cls.model_fields["done"].default
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEProjectManagementColumnsConfigInvalidDone(f"Invalid {cls.SECTION}.done: {value!r}.", cls.ACTION)
