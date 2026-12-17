from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.check.exception import (
    SEDoctorCheckInvalidDetail,
    SEDoctorCheckInvalidFix,
    SEDoctorCheckInvalidSection,
    SEDoctorCheckInvalidStatus,
    SEDoctorCheckInvalidSubject,
)


class DoctorCheck(BaseModel):
    """One line of the doctor report: what was checked, its status and how to fix it.

    Attributes:
        section (CheckSection): The section of the report the line belongs to.
        status (CheckStatus): The status of the line.
        subject (str): What the line is about: a tool id, ``overrides`` or a path.
        detail (str): What was found.
        fix (Optional[str]): The command or action that fixes it, if any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    section: CheckSection = Field(description="The section of the doctor report the line belongs to.")
    status: CheckStatus = Field(description="The status of the line: ok, warn, fail or info.")
    subject: str = Field(description="What the line is about: a tool id, overrides or a path.")
    detail: str = Field(description="What was found.")
    fix: Optional[str] = Field(default=None, description="The command or action that fixes the problem.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("section", mode="before")
    def validate_section(cls, value: JsonValue) -> CheckSection:
        """Check that ``section`` is a check section or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CheckSection: The section.

        Raises:
            SEDoctorCheckInvalidSection: If the value is no check section.
        """
        if isinstance(value, CheckSection):
            return value
        if isinstance(value, str) and value in [section.value for section in CheckSection]:
            return CheckSection(value)
        raise SEDoctorCheckInvalidSection(
            f"Invalid section: {value!r}.", "Must be one of both-scopes, drift, global-scope or project-scope."
        )

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> CheckStatus:
        """Check that ``status`` is a check status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CheckStatus: The status.

        Raises:
            SEDoctorCheckInvalidStatus: If the value is no check status.
        """
        if isinstance(value, CheckStatus):
            return value
        if isinstance(value, str) and value in [status.value for status in CheckStatus]:
            return CheckStatus(value)
        raise SEDoctorCheckInvalidStatus(f"Invalid status: {value!r}.", "Must be one of fail, info, ok or warn.")

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEDoctorCheckInvalidSubject: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoctorCheckInvalidSubject(f"Invalid subject: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("detail", mode="before")
    def validate_detail(cls, value: JsonValue) -> str:
        """Check that ``detail`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped detail.

        Raises:
            SEDoctorCheckInvalidDetail: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoctorCheckInvalidDetail(f"Invalid detail: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("fix", mode="before")
    def validate_fix(cls, value: JsonValue) -> Optional[str]:
        """Check that ``fix`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped fix, or ``None``.

        Raises:
            SEDoctorCheckInvalidFix: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDoctorCheckInvalidFix(f"Invalid fix: {value!r}.", "Must be a non-empty string.")
        return value.strip()
