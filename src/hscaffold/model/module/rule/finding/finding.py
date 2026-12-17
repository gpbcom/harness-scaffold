from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.exception import (
    SERuleFindingInvalidFile,
    SERuleFindingInvalidKind,
    SERuleFindingInvalidLine,
    SERuleFindingInvalidRuleId,
    SERuleFindingInvalidSubject,
)


class RuleFinding(BaseModel):
    """One gap that the check of the rules reports.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number, lines being 1-based.
        kind (FindingKind): The kind of gap.
        rule_id (Optional[str]): The rule concerned, ``None`` when no rule is.
        subject (Optional[str]): The path, entry, page, part or detail the finding names.
        file (Optional[str]): The project-relative POSIX path of the file concerned.
        line (Optional[int]): The 1-based line concerned.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: FindingKind = Field(description="The kind of gap.")
    rule_id: Optional[str] = Field(default=None, description="The rule concerned.")
    subject: Optional[str] = Field(default=None, description="The path, entry, page, part or detail the finding names.")
    file: Optional[str] = Field(default=None, description="The project-relative POSIX path of the file concerned.")
    line: Optional[int] = Field(default=None, description="The 1-based line concerned.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a finding kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The kind.

        Raises:
            SERuleFindingInvalidKind: If the value is no kind.
        """
        if isinstance(value, FindingKind):
            return value
        allowed = [kind.value for kind in FindingKind]
        if isinstance(value, str) and value in allowed:
            return FindingKind(value)
        raise SERuleFindingInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("rule_id", mode="before")
    def validate_rule_id(cls, value: JsonValue) -> Optional[str]:
        """Check that ``rule_id`` is a non-empty string and strip it, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped id.

        Raises:
            SERuleFindingInvalidRuleId: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERuleFindingInvalidRuleId(f"Invalid rule_id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> Optional[str]:
        """Check that ``subject`` is a non-empty string and strip it, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped subject.

        Raises:
            SERuleFindingInvalidSubject: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERuleFindingInvalidSubject(f"Invalid subject: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> Optional[str]:
        """Check that ``file`` is a non-empty path, strip it and use forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The POSIX path.

        Raises:
            SERuleFindingInvalidFile: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if not text:
            raise SERuleFindingInvalidFile(f"Invalid file: {value!r}.", "Must be a non-empty path.")
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The line number.

        Raises:
            SERuleFindingInvalidLine: If the value is a boolean, no integer or below ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SERuleFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value
