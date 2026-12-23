from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.entry.exception import SEInvalidFilingEntryException
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind
from hscaffold.model.module.qa.bug.filing.summary.exception import (
    SEFilingSummaryCapExceeded,
    SEFilingSummaryCapMismatch,
    SEFilingSummaryInvalidCap,
    SEFilingSummaryInvalidCapReached,
    SEFilingSummaryInvalidDryRun,
    SEFilingSummaryInvalidEntries,
    SEFilingSummaryInvalidInterrupted,
    SEFilingSummaryInvalidSink,
    SEFilingSummaryInvalidTool,
    SEFilingSummaryInvalidUnclassified,
)
from hscaffold.model.module.qa.model import QaModel


class FilingSummary(QaModel):
    """What one filing of a run did.

    Attributes:
        CAP_MIN (ClassVar[int]): The smallest cap.
        sink (SinkKind): Where the filing wrote.
        tool (str): The display name of the adapter, or ``file sink``.
        cap (int): The most issues a run may file.
        cap_reached (bool): Whether the cap held some findings back.
        dry_run (bool): Whether nothing was written.
        interrupted (bool): Whether the tool stopped answering, so that a re-run files the rest.
        entries (List[FilingEntry]): The findings of the run, one entry per fingerprint.
        unclassified (List[str]): The findings that could not be read, each as ``<fingerprint or #index>: <refusal>``.
    """

    CAP_MIN: ClassVar[int] = 1

    sink: SinkKind = Field(description="Where the filing wrote.")
    tool: str = Field(description="The display name of the adapter, or ``file sink``.")
    cap: int = Field(description="The most issues a run may file.")
    cap_reached: bool = Field(description="Whether the cap held some findings back.")
    dry_run: bool = Field(default=False, description="Whether nothing was written.")
    interrupted: bool = Field(default=False, description="Whether the tool stopped answering.")
    entries: List[FilingEntry] = Field(default_factory=list, description="The findings of the run.")
    unclassified: List[str] = Field(default_factory=list, description="The findings that could not be read.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def filed_count(self) -> int:
        """Count the entries that were filed.

        Returns:
            int: The number of entries whose status is filed.
        """
        return sum(1 for entry in self.entries if entry.status is FilingStatus.FILED)

    @property
    def new_count(self) -> int:
        """Count the entries that are new issues, filed or not.

        Returns:
            int: The number of entries whose status is filed, held or unfiled.
        """
        new = (FilingStatus.FILED, FilingStatus.HELD, FilingStatus.UNFILED)
        return sum(1 for entry in self.entries if entry.status in new)

    @field_validator("sink", mode="before")
    def validate_sink(cls, value: JsonValue) -> SinkKind:
        """Check that ``sink`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SinkKind: The member.

        Raises:
            SEFilingSummaryInvalidSink: If the value is no member.
        """
        member = cls._member(value, SinkKind)
        if member is None:
            allowed = ", ".join(item.value for item in SinkKind)
            raise SEFilingSummaryInvalidSink(f"Invalid sink: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFilingSummaryInvalidTool: If the value is no string or is empty.
        """
        text = cls._text(value)
        if text is None:
            raise SEFilingSummaryInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("cap", mode="before")
    def validate_cap(cls, value: JsonValue) -> int:
        """Check that ``cap`` is an integer of at least ``CAP_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The cap.

        Raises:
            SEFilingSummaryInvalidCap: If the value is no such integer.
        """
        count = cls._count(value, cls.CAP_MIN)
        if count is None:
            raise SEFilingSummaryInvalidCap(
                f"Invalid cap: {value!r}.", f"Must be an integer of at least {cls.CAP_MIN}."
            )
        return count

    @field_validator("cap_reached", mode="before")
    def validate_cap_reached(cls, value: JsonValue) -> bool:
        """Check that ``cap_reached`` is a bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEFilingSummaryInvalidCapReached: If the value is no bool.
        """
        if not isinstance(value, bool):
            raise SEFilingSummaryInvalidCapReached(f"Invalid cap-reached: {value!r}.", "Must be true or false.")
        return value

    @field_validator("dry_run", mode="before")
    def validate_dry_run(cls, value: JsonValue) -> bool:
        """Check that ``dry_run`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEFilingSummaryInvalidDryRun: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEFilingSummaryInvalidDryRun(f"Invalid dry-run: {value!r}.", "Must be true or false.")
        return value

    @field_validator("interrupted", mode="before")
    def validate_interrupted(cls, value: JsonValue) -> bool:
        """Check that ``interrupted`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEFilingSummaryInvalidInterrupted: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEFilingSummaryInvalidInterrupted(f"Invalid interrupted: {value!r}.", "Must be true or false.")
        return value

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> List[FilingEntry]:
        """Check that ``entries`` is a list of valid entries with distinct fingerprints, and read ``None`` as empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[FilingEntry]: The entries.

        Raises:
            SEFilingSummaryInvalidEntries: If the value is no list, an entry is invalid or a fingerprint repeats.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEFilingSummaryInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of entries.")
        entries: List[FilingEntry] = []
        for item in value:
            try:
                entries.append(item if isinstance(item, FilingEntry) else FilingEntry.model_validate(item))
            except (SEInvalidFilingEntryException, ValidationError) as error:
                raise SEFilingSummaryInvalidEntries(
                    "Invalid entries: one entry is invalid.", "Every entry must be a valid filing entry."
                ) from error
        fingerprints = [entry.fingerprint for entry in entries]
        if len(set(fingerprints)) != len(fingerprints):
            raise SEFilingSummaryInvalidEntries(
                "Invalid entries: a fingerprint appears twice.", "Keep one entry per fingerprint."
            )
        return entries

    @field_validator("unclassified", mode="before")
    def validate_unclassified(cls, value: JsonValue) -> List[str]:
        """Check that ``unclassified`` is a list of non-empty strings, and read ``None`` as empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEFilingSummaryInvalidUnclassified: If the value is no such list.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None:
            raise SEFilingSummaryInvalidUnclassified(
                f"Invalid unclassified: {value!r}.", "Must be a list of non-empty strings."
            )
        return texts

    @model_validator(mode="after")
    def validate_summary(self) -> FilingSummary:  # noqa: N804
        """Check that ``cap_reached`` matches the held entries and that the filed ones fit the cap.

        Returns:
            FilingSummary: The summary.

        Raises:
            SEFilingSummaryCapMismatch: If ``cap_reached`` and the held entries disagree.
            SEFilingSummaryCapExceeded: If more entries were filed than the cap allows.
        """
        held = any(entry.status is FilingStatus.HELD for entry in self.entries)
        if held != self.cap_reached:
            raise SEFilingSummaryCapMismatch(
                f"Invalid cap-reached: {self.cap_reached!r}.", "Must be true when an entry is held, and only then."
            )
        if self.filed_count > self.cap:
            raise SEFilingSummaryCapExceeded(
                f"Invalid cap: {self.cap!r}.", f"Must not be below the {self.filed_count} filed entries."
            )
        return self
