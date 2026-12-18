from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.bug.occurrence.exception import (
    SEBugOccurrenceInvalidBuild,
    SEBugOccurrenceInvalidDate,
    SEBugOccurrenceInvalidRun,
)
from hscaffold.model.module.qa.model import QaModel


class BugOccurrence(QaModel):
    """One run that saw a bug.

    Attributes:
        DATE_PATTERN (ClassVar[str]): The pattern of an ISO date, without a time.
        run (str): The name of the run, without any white space.
        build (str): The name of the build under test, without any white space.
        date (datetime.date): The day of the run.
    """

    DATE_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}$"

    run: str = Field(description="The name of the run, without any white space.")
    build: str = Field(description="The name of the build under test, without any white space.")
    date: datetime.date = Field(description="The day of the run.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("run", mode="before")
    def validate_run(cls, value: JsonValue) -> str:
        """Check that ``run`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEBugOccurrenceInvalidRun: If the value is no such name.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEBugOccurrenceInvalidRun(f"Invalid run: {value!r}.", "Must be a name without any white space.")
        return text

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> str:
        """Check that ``build`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEBugOccurrenceInvalidBuild: If the value is no such name.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEBugOccurrenceInvalidBuild(f"Invalid build: {value!r}.", "Must be a name without any white space.")
        return text

    @field_validator("date", mode="before")
    def validate_date(cls, value: JsonValue) -> datetime.date:
        """Check that ``date`` is an ISO date string or a date, never a datetime.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime.date: The day.

        Raises:
            SEBugOccurrenceInvalidDate: If the value is no date, or holds a time.
        """
        if isinstance(value, datetime.datetime):
            day = None
        elif isinstance(value, datetime.date):
            day = value
        else:
            text = cls._matching(value, cls.DATE_PATTERN)
            day = None
            if text is not None:
                try:
                    day = datetime.date.fromisoformat(text)
                except ValueError:
                    day = None
        if day is None:
            raise SEBugOccurrenceInvalidDate(f"Invalid date: {value!r}.", "Must be a day written YYYY-MM-DD.")
        return day
