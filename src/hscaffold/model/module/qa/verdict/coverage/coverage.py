from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.coverage.exception import (
    SEVerdictCoverageExceeded,
    SEVerdictCoverageInvalidCovered,
    SEVerdictCoverageInvalidDelivered,
)


class VerdictCoverage(QaModel):
    """The delivered items of a run that an accepted scenario covers.

    Attributes:
        covered (int): The delivered items with an accepted scenario, at most ``delivered``.
        delivered (int): The delivered items.
    """

    covered: int = Field(description="The delivered items with an accepted scenario.")
    delivered: int = Field(description="The delivered items.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("covered", mode="before")
    def validate_covered(cls, value: JsonValue) -> int:
        """Check that ``covered`` is an integer of at least 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of covered items.

        Raises:
            SEVerdictCoverageInvalidCovered: If the value is no integer of at least 0.
        """
        count = cls._count(value)
        if count is None:
            raise SEVerdictCoverageInvalidCovered(f"Invalid covered: {value!r}.", "Must be an integer of at least 0.")
        return count

    @field_validator("delivered", mode="before")
    def validate_delivered(cls, value: JsonValue) -> int:
        """Check that ``delivered`` is an integer of at least 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of delivered items.

        Raises:
            SEVerdictCoverageInvalidDelivered: If the value is no integer of at least 0.
        """
        count = cls._count(value)
        if count is None:
            raise SEVerdictCoverageInvalidDelivered(
                f"Invalid delivered: {value!r}.", "Must be an integer of at least 0."
            )
        return count

    @model_validator(mode="after")
    def check_covered(self) -> VerdictCoverage:  # noqa: N804
        """Check that no more items are covered than delivered.

        Returns:
            VerdictCoverage: This model.

        Raises:
            SEVerdictCoverageExceeded: If ``covered`` is above ``delivered``.
        """
        if self.covered > self.delivered:
            raise SEVerdictCoverageExceeded(
                f"Invalid covered: {self.covered!r}.", f"Must be at most delivered, {self.delivered}."
            )
        return self

    @property
    def ratio(self) -> float:
        """Return the covered items over the delivered ones.

        Returns:
            float: The ratio, 0.0 when nothing is delivered.
        """
        return self.covered / self.delivered if self.delivered else 0.0
