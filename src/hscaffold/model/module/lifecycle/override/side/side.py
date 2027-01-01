from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.lifecycle.override.side.exception import (
    SEFigureSideInvalidCost,
    SEFigureSideInvalidFindings,
    SEFigureSideInvalidRework,
    SEFigureSideInvalidTickets,
    SEFigureSideInvalidTimeS,
    SEFigureSideInvalidTokens,
)


class FigureSide(BaseModel):
    """The measures of one side of a proposal, over a set of tickets.

    Attributes:
        TIME_S_MIN (ClassVar[int]): The lowest ``time_s``.
        TOKENS_MIN (ClassVar[int]): The lowest ``tokens``.
        COST_MIN (ClassVar[float]): The lowest ``cost``.
        REWORK_MIN (ClassVar[int]): The lowest ``rework``.
        FINDINGS_MIN (ClassVar[int]): The lowest ``findings``.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        tickets (List[str]): The ticket IDs, sorted and unique.
        time_s (Optional[int]): The time spent in seconds, None when not known.
        tokens (Optional[int]): The tokens used, None when not known.
        cost (Optional[float]): The cost, None when not known.
        rework (Optional[int]): The rework rounds, None when not known.
        findings (Optional[int]): The review findings, None when not known.
    """

    TIME_S_MIN: ClassVar[int] = 0
    TOKENS_MIN: ClassVar[int] = 0
    COST_MIN: ClassVar[float] = 0.0
    REWORK_MIN: ClassVar[int] = 0
    FINDINGS_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True)

    tickets: List[str] = Field(default=[], description="The ticket IDs, sorted and unique.")
    time_s: Optional[int] = Field(default=None, description="The time spent in seconds, None when not known.")
    tokens: Optional[int] = Field(default=None, description="The tokens used, None when not known.")
    cost: Optional[float] = Field(default=None, description="The cost, None when not known.")
    rework: Optional[int] = Field(default=None, description="The rework rounds, None when not known.")
    findings: Optional[int] = Field(default=None, description="The review findings, None when not known.")

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``tickets`` is a list of ticket IDs, stripped, sorted and without duplicates.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The sorted IDs, ``[]`` for ``None``.

        Raises:
            SEFigureSideInvalidTickets: If the value is no list or an item is empty, no string or holds whitespace.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and len(item.split()) == 1 for item in value):
            raise SEFigureSideInvalidTickets(
                f"Invalid tickets: {value!r}.", "Must be a list of ticket IDs without whitespace."
            )
        return sorted({str(item).strip() for item in value})

    @field_validator("time_s", mode="before")
    def validate_time_s(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``time_s`` is None or an integer no lower than its bound.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The figure, None when not known.

        Raises:
            SEFigureSideInvalidTimeS: If the value is a boolean, no number of the right type or below the bound.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TIME_S_MIN:
            raise SEFigureSideInvalidTimeS(
                f"Invalid time_s: {value!r}.", f"Must be an integer of at least {cls.TIME_S_MIN}."
            )
        return value

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``tokens`` is None or an integer no lower than its bound.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The figure, None when not known.

        Raises:
            SEFigureSideInvalidTokens: If the value is a boolean, no number of the right type or below the bound.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TOKENS_MIN:
            raise SEFigureSideInvalidTokens(
                f"Invalid tokens: {value!r}.", f"Must be an integer of at least {cls.TOKENS_MIN}."
            )
        return value

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that ``cost`` is None or a finite number no lower than its bound.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[float]: The figure, None when not known.

        Raises:
            SEFigureSideInvalidCost: If the value is a boolean, no number of the right type or below the bound.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not cls.COST_MIN <= value < float("inf"):
            raise SEFigureSideInvalidCost(
                f"Invalid cost: {value!r}.", f"Must be a finite number of at least {cls.COST_MIN}."
            )
        return float(value)

    @field_validator("rework", mode="before")
    def validate_rework(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``rework`` is None or an integer no lower than its bound.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The figure, None when not known.

        Raises:
            SEFigureSideInvalidRework: If the value is a boolean, no number of the right type or below the bound.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.REWORK_MIN:
            raise SEFigureSideInvalidRework(
                f"Invalid rework: {value!r}.", f"Must be an integer of at least {cls.REWORK_MIN}."
            )
        return value

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``findings`` is None or an integer no lower than its bound.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The figure, None when not known.

        Raises:
            SEFigureSideInvalidFindings: If the value is a boolean, no number of the right type or below the bound.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.FINDINGS_MIN:
            raise SEFigureSideInvalidFindings(
                f"Invalid findings: {value!r}.", f"Must be an integer of at least {cls.FINDINGS_MIN}."
            )
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def count(self) -> int:
        """Return the number of tickets.

        Returns:
            int: The length of ``tickets``.
        """
        return len(self.tickets)
