from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.report.doctor.exception import (
    SEReportDoctorInvalidFailing,
    SEReportDoctorInvalidPassed,
    SEReportDoctorInvalidProblems,
    SEReportDoctorInvalidWarnings,
)


class ReportDoctor(BaseModel):
    """The outcome of the ``doctor`` run of one adoption (E-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        PROBLEMS_MIN (ClassVar[int]): The smallest number of problems.
        WARNINGS_MIN (ClassVar[int]): The smallest number of warnings.
        passed (bool): Whether the run passed.
        problems (int): The number of problems.
        warnings (int): The number of warnings.
        failing (List[str]): One ``<check>: <what to do>`` line per failing check.
    """

    PROBLEMS_MIN: ClassVar[int] = 0
    WARNINGS_MIN: ClassVar[int] = 0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    passed: bool = Field(description="Whether the run passed.")
    problems: int = Field(default=0, description="The number of problems.")
    warnings: int = Field(default=0, description="The number of warnings.")
    failing: List[str] = Field(default=[], description="One line per failing check.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> bool:
        """Check that ``passed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The value.

        Raises:
            SEReportDoctorInvalidPassed: If the value is no boolean.
        """
        if not isinstance(value, bool):
            raise SEReportDoctorInvalidPassed(f"Invalid passed: {value!r}.", "Must be true or false.")
        return value

    @field_validator("problems", mode="before")
    def validate_problems(cls, value: JsonValue) -> int:
        """Check that ``problems`` is a count, and turn ``None`` into zero.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEReportDoctorInvalidProblems: If the value is no integer of at least ``PROBLEMS_MIN``.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.PROBLEMS_MIN:
            raise SEReportDoctorInvalidProblems(
                f"Invalid problems: {value!r}.", f"Must be an integer of at least {cls.PROBLEMS_MIN}."
            )
        return value

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> int:
        """Check that ``warnings`` is a count, and turn ``None`` into zero.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEReportDoctorInvalidWarnings: If the value is no integer of at least ``WARNINGS_MIN``.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WARNINGS_MIN:
            raise SEReportDoctorInvalidWarnings(
                f"Invalid warnings: {value!r}.", f"Must be an integer of at least {cls.WARNINGS_MIN}."
            )
        return value

    @field_validator("failing", mode="before")
    def validate_failing(cls, value: JsonValue) -> List[str]:
        """Check that ``failing`` is a list of non-empty texts, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SEReportDoctorInvalidFailing: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEReportDoctorInvalidFailing(f"Invalid failing: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_outcome(self) -> ReportDoctor:  # noqa: N804
        """Check that a passed run holds no problem and no failing check.

        Returns:
            ReportDoctor: The outcome.

        Raises:
            SEReportDoctorInvalidPassed: If ``passed`` is true with a problem or a failing check.
        """
        if self.passed and (self.problems > 0 or self.failing):
            raise SEReportDoctorInvalidPassed(
                "Invalid passed: a run with a problem or a failing check did not pass.", "Set passed to false."
            )
        return self
