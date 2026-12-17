from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.extension.adapter.pm.filed.issue.exception import (
    SEFiledIssueInvalidFingerprint,
    SEFiledIssueInvalidKind,
    SEFiledIssueInvalidToolId,
    SEFiledIssueInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class FiledIssue(PmModel):
    """The issue that ``file_issue`` filed or found.

    Attributes:
        tool_id (str): The tool's ID of the issue.
        url (Optional[str]): The address of the issue, if any.
        fingerprint (str): The fingerprint of the issue.
        kind (FiledIssueKind): The kind of issue.
    """

    tool_id: str = Field(description="The tool's ID of the issue.")
    url: Optional[str] = Field(default=None, description="The address of the issue, if any.")
    fingerprint: str = Field(description="The fingerprint of the issue.")
    kind: FiledIssueKind = Field(description="The kind of issue.")

    @field_validator("tool_id", mode="before")
    def validate_tool_id(cls, value: JsonValue) -> str:
        """Check that the tool id is a non-empty string.

        Args:
            value (JsonValue): The raw tool id.

        Returns:
            str: The stripped tool id.

        Raises:
            SEFiledIssueInvalidToolId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFiledIssueInvalidToolId(
                f"Invalid tool_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that the url is absent or a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            Optional[str]: The stripped url, or ``None``.

        Raises:
            SEFiledIssueInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFiledIssueInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("fingerprint", mode="before")
    def validate_fingerprint(cls, value: JsonValue) -> str:
        """Check that the fingerprint is a non-empty string.

        Args:
            value (JsonValue): The raw fingerprint.

        Returns:
            str: The stripped fingerprint.

        Raises:
            SEFiledIssueInvalidFingerprint: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFiledIssueInvalidFingerprint(
                f"Invalid fingerprint: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FiledIssueKind:
        """Check that the kind is a ``FiledIssueKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            FiledIssueKind: The kind.

        Raises:
            SEFiledIssueInvalidKind: If the value is not a ``FiledIssueKind``.
        """
        if isinstance(value, FiledIssueKind):
            return value
        if isinstance(value, str) and value in {member.value for member in FiledIssueKind}:
            return FiledIssueKind(value)
        raise SEFiledIssueInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(member.value for member in FiledIssueKind)}.",
        )
