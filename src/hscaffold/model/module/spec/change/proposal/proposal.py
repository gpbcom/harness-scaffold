from __future__ import annotations

# Standard library imports
import re
from datetime import date
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.exception import (
    SESpecChangeProposalDuplicateId,
    SESpecChangeProposalInvalidAdded,
    SESpecChangeProposalInvalidBase,
    SESpecChangeProposalInvalidMergedAt,
    SESpecChangeProposalInvalidModified,
    SESpecChangeProposalInvalidRemoved,
    SESpecChangeProposalInvalidState,
    SESpecChangeProposalInvalidTicket,
    SESpecChangeProposalNoItem,
)


class SpecChangeProposal(BaseModel):
    """A change of the specifications, as items added, modified and removed.

    Attributes:
        TICKET_PATTERN (ClassVar[str]): The pattern of a roadmap ticket.
        ticket (str): The ticket the change belongs to.
        added (List[SpecChangeItem]): The new pages.
        modified (List[SpecChangeItem]): The existing pages with their new text.
        removed (List[str]): The IDs of the withdrawn pages.
        state (SpecChangeState): Where the proposal is in its lifecycle.
        merged_at (Optional[date]): The date of the merge, once merged.
        base (List[TextEntry]): The digest of each page the proposal was written against, by ID.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ticket: str = Field(description="The roadmap ticket the change belongs to.")
    added: List[SpecChangeItem] = Field(default_factory=list, description="The new pages.")
    modified: List[SpecChangeItem] = Field(default_factory=list, description="The pages with their new text.")
    removed: List[str] = Field(default_factory=list, description="The IDs of the withdrawn pages.")
    state: SpecChangeState = Field(default=SpecChangeState.OPEN, description="Where the proposal is in its lifecycle.")
    merged_at: Optional[date] = Field(default=None, description="The date of the merge, once merged.")
    base: List[TextEntry] = Field(default=[], description="The digest of each page it was written against.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a roadmap ticket and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket.

        Raises:
            SESpecChangeProposalInvalidTicket: If the value is no ticket ID.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.TICKET_PATTERN, text):
            raise SESpecChangeProposalInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket such as T3.37.")
        return text

    @field_validator("added", mode="before")
    def validate_added(cls, value: JsonValue) -> JsonValue:
        """Check that ``added`` is a list of items.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, empty for ``None``.

        Raises:
            SESpecChangeProposalInvalidAdded: If the value is no list of items.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (dict, SpecChangeItem)) for item in value):
            raise SESpecChangeProposalInvalidAdded(f"Invalid added: {value!r}.", "Must be a list of items.")
        return value

    @field_validator("modified", mode="before")
    def validate_modified(cls, value: JsonValue) -> JsonValue:
        """Check that ``modified`` is a list of items.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, empty for ``None``.

        Raises:
            SESpecChangeProposalInvalidModified: If the value is no list of items.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (dict, SpecChangeItem)) for item in value):
            raise SESpecChangeProposalInvalidModified(f"Invalid modified: {value!r}.", "Must be a list of items.")
        return value

    @field_validator("removed", mode="before")
    def validate_removed(cls, value: JsonValue) -> List[str]:
        """Check that ``removed`` is a list of IDs and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped IDs, empty for ``None``.

        Raises:
            SESpecChangeProposalInvalidRemoved: If the value is no list of IDs.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(
            isinstance(item, str) and re.match(SpecChangeItem.ID_PATTERN, item.strip()) for item in value
        ):
            raise SESpecChangeProposalInvalidRemoved(f"Invalid removed: {value!r}.", "Must be a list of IDs.")
        return [str(item).strip() for item in value]

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> SpecChangeState:
        """Check that ``state`` is a state or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecChangeState: The state, ``OPEN`` for ``None``.

        Raises:
            SESpecChangeProposalInvalidState: If the value is no state.
        """
        if value is None:
            return SpecChangeState.OPEN
        if isinstance(value, SpecChangeState):
            return value
        allowed = [state.value for state in SpecChangeState]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecChangeState(text)
        raise SESpecChangeProposalInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("merged_at", mode="before")
    def validate_merged_at(cls, value: JsonValue) -> Optional[date]:
        """Check that ``merged_at`` is a date or an ISO date.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[date]: The date, or ``None``.

        Raises:
            SESpecChangeProposalInvalidMergedAt: If the value is no date.
        """
        if value is None or isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as error:
                raise SESpecChangeProposalInvalidMergedAt(
                    f"Invalid merged_at: {value!r}.", "Must be a date such as 2026-12-11."
                ) from error
        raise SESpecChangeProposalInvalidMergedAt(
            f"Invalid merged_at: {value!r}.", "Must be a date such as 2026-12-11."
        )

    @field_validator("base", mode="before")
    def validate_base(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Read ``base`` from a mapping of ID to digest or from a list, both non-empty.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw input.

        Returns:
            List[TextEntry]: The stripped entries, empty for ``None``.

        Raises:
            SESpecChangeProposalInvalidBase: If the value is no such mapping or list, or an ID is given twice.
        """
        if value is None:
            return []
        refusal = SESpecChangeProposalInvalidBase(
            f"Invalid base: {value!r}.", "Must map each ID to its digest, neither empty."
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": digest} for key, digest in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        entries: Dict[str, TextEntry] = {}
        for item in items:
            try:
                entry = TextEntry.model_validate(item)
            except (SEInvalidModelException, ValidationError) as error:
                raise refusal from error
            key, digest = entry.key.strip(), entry.value.strip()
            if not key or not digest or key in entries:
                raise refusal
            entries[key] = TextEntry(key=key, value=digest)
        return list(entries.values())

    @field_serializer("base")
    def serialize_base(self, base: List[TextEntry]) -> Dict[str, str]:
        """Write ``base`` back as the mapping of ID to digest.

        Args:
            base (List[TextEntry]): The digests, by ID.

        Returns:
            Dict[str, str]: The digest of each ID, in the list's order.
        """
        return {entry.key: entry.value for entry in base}

    @model_validator(mode="after")
    def validate_change(self) -> SpecChangeProposal:  # noqa: N804
        """Check that the proposal changes something, lists no ID twice and dates its merge.

        Returns:
            SpecChangeProposal: The proposal itself.

        Raises:
            SESpecChangeProposalNoItem: If the three lists are empty.
            SESpecChangeProposalDuplicateId: If an ID is listed twice.
            SESpecChangeProposalInvalidMergedAt: If ``merged_at`` does not match the state.
        """
        identifiers = [item.id for item in self.added] + [item.id for item in self.modified] + self.removed
        if not identifiers:
            raise SESpecChangeProposalNoItem(
                "Invalid proposal: no item.", "Must hold at least one added, modified or removed item."
            )
        duplicates = sorted({item for item in identifiers if identifiers.count(item) > 1})
        if duplicates:
            raise SESpecChangeProposalDuplicateId(
                f"Invalid proposal: {', '.join(duplicates)} listed twice.", "Must list each ID once."
            )
        if (self.state is SpecChangeState.OPEN) != (self.merged_at is None):
            raise SESpecChangeProposalInvalidMergedAt(
                f"Invalid merged_at: {self.merged_at!r}.", "Must be set when merged or archived, and unset when open."
            )
        return self
