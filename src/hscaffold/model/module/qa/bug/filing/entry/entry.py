from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.bug.filing.entry.exception import (
    SEFilingEntryInvalidFingerprint,
    SEFilingEntryInvalidKind,
    SEFilingEntryInvalidRemote,
    SEFilingEntryInvalidReplay,
    SEFilingEntryInvalidSeverity,
    SEFilingEntryInvalidSpecRef,
    SEFilingEntryInvalidStatus,
    SEFilingEntryInvalidTitle,
    SEFilingEntryReplayMismatch,
)
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.enums import FindingKind, Severity
from hscaffold.model.module.qa.model import QaModel


class FilingEntry(QaModel):
    """One finding of a run and what its filing did.

    Attributes:
        FINGERPRINT_PATTERN (ClassVar[str]): The pattern of a fingerprint, a kind prefix and 16 hexadecimal digits.
        fingerprint (str): The fingerprint of the finding.
        kind (FindingKind): The kind of finding.
        status (FilingStatus): What the filing did with it.
        severity (Optional[Severity]): The severity, when it has one.
        spec_ref (Optional[str]): The ID of the specification page it concerns.
        title (str): The title of the issue.
        remote (Optional[str]): The reference of the issue in the tool.
        replay (str): The command that replays it, which holds the fingerprint.
    """

    FINGERPRINT_PATTERN: ClassVar[str] = r"^(bug|ux|amb|td)-[0-9a-f]{16}$"

    fingerprint: str = Field(description="The fingerprint of the finding.")
    kind: FindingKind = Field(description="The kind of finding.")
    status: FilingStatus = Field(description="What the filing did with it.")
    severity: Optional[Severity] = Field(default=None, description="The severity, when it has one.")
    spec_ref: Optional[str] = Field(default=None, description="The ID of the specification page it concerns.")
    title: str = Field(description="The title of the issue.")
    remote: Optional[str] = Field(default=None, description="The reference of the issue in the tool.")
    replay: str = Field(description="The command that replays it, which holds the fingerprint.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("fingerprint", mode="before")
    def validate_fingerprint(cls, value: JsonValue) -> str:
        """Check that ``fingerprint`` has its form and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFilingEntryInvalidFingerprint: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.FINGERPRINT_PATTERN)
        if text is None:
            raise SEFilingEntryInvalidFingerprint(
                f"Invalid fingerprint: {value!r}.",
                "Must match ``bug-``, ``ux-``, ``amb-`` or ``td-`` and 16 lower-case hexadecimal digits.",
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The member.

        Raises:
            SEFilingEntryInvalidKind: If the value is no member.
        """
        member = cls._member(value, FindingKind)
        if member is None:
            allowed = ", ".join(item.value for item in FindingKind)
            raise SEFilingEntryInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> FilingStatus:
        """Check that ``status`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FilingStatus: The member.

        Raises:
            SEFilingEntryInvalidStatus: If the value is no member.
        """
        member = cls._member(value, FilingStatus)
        if member is None:
            allowed = ", ".join(item.value for item in FilingStatus)
            raise SEFilingEntryInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> Optional[Severity]:
        """Check that ``severity`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Severity]: The member, or ``None``.

        Raises:
            SEFilingEntryInvalidSeverity: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Severity)
        if member is None:
            allowed = ", ".join(item.value for item in Severity)
            raise SEFilingEntryInvalidSeverity(f"Invalid severity: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("spec_ref", mode="before")
    def validate_spec_ref(cls, value: JsonValue) -> Optional[str]:
        """Check that ``spec_ref`` is a specification ID, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped ID, or ``None``.

        Raises:
            SEFilingEntryInvalidSpecRef: If the value is no specification ID.
        """
        if value is None:
            return None
        text = cls._matching(value, cls.SPEC_ID_PATTERN)
        if text is None:
            raise SEFilingEntryInvalidSpecRef(f"Invalid spec-ref: {value!r}.", "Must be a specification ID.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFilingEntryInvalidTitle: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEFilingEntryInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("remote", mode="before")
    def validate_remote(cls, value: JsonValue) -> Optional[str]:
        """Check that ``remote`` is a non-empty string, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEFilingEntryInvalidRemote: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = cls._text(value)
        if text is None:
            raise SEFilingEntryInvalidRemote(f"Invalid remote: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("replay", mode="before")
    def validate_replay(cls, value: JsonValue) -> str:
        """Check that ``replay`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFilingEntryInvalidReplay: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEFilingEntryInvalidReplay(f"Invalid replay: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_entry(self) -> FilingEntry:  # noqa: N804
        """Check that the replay holds the fingerprint.

        Returns:
            FilingEntry: The entry.

        Raises:
            SEFilingEntryReplayMismatch: If the replay does not hold the fingerprint.
        """
        if self.fingerprint not in self.replay:
            raise SEFilingEntryReplayMismatch(
                f"Invalid replay: {self.replay!r}.", f"Must contain the fingerprint {self.fingerprint!r}."
            )
        return self
