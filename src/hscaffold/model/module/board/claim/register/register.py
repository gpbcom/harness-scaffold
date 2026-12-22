from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.exception import (
    SEClaimRegisterDuplicateTicket,
    SEClaimRegisterInvalidClaims,
)


class ClaimRegister(BaseModel):
    """The claims of one clone (E-F9-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        claims (List[ClaimRecord]): The claims, one per ticket.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    claims: List[ClaimRecord] = Field(default=[], description="The claims, one per ticket.")

    @field_validator("claims", mode="before")
    def validate_claims(cls, value: JsonValue) -> JsonValue:
        """Check that ``claims`` is a list of records or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The claims, for Pydantic to build.

        Raises:
            SEClaimRegisterInvalidClaims: If the value is no list, or holds an entry that is no record.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEClaimRegisterInvalidClaims(f"Invalid claims: {value!r}.", "Must be a list of claims.")
        if not all(isinstance(item, (dict, ClaimRecord)) for item in value):
            raise SEClaimRegisterInvalidClaims(f"Invalid claims: {value!r}.", "Every claim must be a claim record.")
        if not all(
            isinstance(item, ClaimRecord)
            or (
                isinstance(item, dict)
                and all(name in item or alias in item for name, alias in ClaimRecord.REQUIRED.items())
            )
            for item in value
        ):
            raise SEClaimRegisterInvalidClaims(
                f"Invalid claims: {value!r}.", "Every claim must hold its required keys."
            )
        return list(value)

    @model_validator(mode="after")
    def validate_tickets(self) -> ClaimRegister:  # noqa: N804
        """Check that every ticket appears once.

        Returns:
            ClaimRegister: The model.

        Raises:
            SEClaimRegisterDuplicateTicket: If two claims share a ticket.
        """
        seen: List[str] = []
        for claim in self.claims:
            if claim.ticket in seen:
                raise SEClaimRegisterDuplicateTicket(
                    f"Invalid claims: {claim.ticket!r} appears twice.", "Every ticket must appear once."
                )
            seen.append(claim.ticket)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def of(self, ticket: str) -> Optional[ClaimRecord]:
        """Find the record of a ticket.

        Args:
            ticket (str): The ticket id.

        Returns:
            Optional[ClaimRecord]: The record, or ``None``.
        """
        return next((claim for claim in self.claims if claim.ticket == ticket), None)

    def with_claim(self, record: ClaimRecord) -> ClaimRegister:
        """Build a register with the record of its ticket replaced or added.

        Args:
            record (ClaimRecord): The record to keep.

        Returns:
            ClaimRegister: The new register, sorted by ticket.
        """
        kept = [claim for claim in self.claims if claim.ticket != record.ticket]
        return ClaimRegister(claims=sorted([*kept, record], key=lambda claim: claim.ticket))

    def without(self, ticket: str) -> ClaimRegister:
        """Build a register without the record of a ticket.

        Args:
            ticket (str): The ticket id.

        Returns:
            ClaimRegister: The new register, unchanged when the ticket is absent.
        """
        return ClaimRegister(claims=[claim for claim in self.claims if claim.ticket != ticket])
