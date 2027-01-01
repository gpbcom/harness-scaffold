from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.lifecycle.override.figure.exception import (
    SEProposalFiguresInvalidOthers,
    SEProposalFiguresInvalidShaped,
    SEProposalFiguresSharedTicket,
)
from hscaffold.model.module.lifecycle.override.side.side import FigureSide


class ProposalFigures(BaseModel):
    """What the tickets an override shaped measured, beside those of the same period without it.

    Attributes:
        NOT_MEASURED (ClassVar[str]): What reads when no ticket was shaped.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        shaped (FigureSide): The tickets the override or variant shaped.
        others (FigureSide): The project's tickets of the same period without it.
    """

    NOT_MEASURED: ClassVar[str] = "not measured"

    model_config = ConfigDict(extra="forbid", frozen=True)

    shaped: FigureSide = Field(default=FigureSide(), description="The tickets the override or variant shaped.")
    others: FigureSide = Field(default=FigureSide(), description="The tickets of the same period without it.")

    @field_validator("shaped", mode="before")
    def validate_shaped(cls, value: Union[Optional[JsonValue], FigureSide]) -> Union[Dict[str, JsonValue], FigureSide]:
        """Check that ``shaped`` is a side of figures or its mapping.

        Args:
            value (Union[Optional[JsonValue], FigureSide]): The raw input.

        Returns:
            Union[Dict[str, JsonValue], FigureSide]: The side or its mapping, an empty side for ``None``.

        Raises:
            SEProposalFiguresInvalidShaped: If the value is neither.
        """
        if value is None:
            return FigureSide()
        if not isinstance(value, (dict, FigureSide)):
            raise SEProposalFiguresInvalidShaped(f"Invalid shaped: {value!r}.", "Must be a mapping of figures.")
        return value

    @field_validator("others", mode="before")
    def validate_others(cls, value: Union[Optional[JsonValue], FigureSide]) -> Union[Dict[str, JsonValue], FigureSide]:
        """Check that ``others`` is a side of figures or its mapping.

        Args:
            value (Union[Optional[JsonValue], FigureSide]): The raw input.

        Returns:
            Union[Dict[str, JsonValue], FigureSide]: The side or its mapping, an empty side for ``None``.

        Raises:
            SEProposalFiguresInvalidOthers: If the value is neither.
        """
        if value is None:
            return FigureSide()
        if not isinstance(value, (dict, FigureSide)):
            raise SEProposalFiguresInvalidOthers(f"Invalid others: {value!r}.", "Must be a mapping of figures.")
        return value

    @model_validator(mode="after")
    def validate_sides(self) -> ProposalFigures:  # noqa: N804
        """Check that no ticket is on both sides.

        Returns:
            ProposalFigures: These figures.

        Raises:
            SEProposalFiguresSharedTicket: If a ticket is on both sides.
        """
        shared = sorted(set(self.shaped.tickets) & set(self.others.tickets))
        if shared:
            raise SEProposalFiguresSharedTicket(
                f"Tickets on both sides: {', '.join(shared)}.", "Keep each ticket on one side."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def measured(self) -> bool:
        """Tell whether a ticket was shaped.

        Returns:
            bool: ``True`` when ``shaped`` holds a ticket.
        """
        return self.shaped.count > 0
