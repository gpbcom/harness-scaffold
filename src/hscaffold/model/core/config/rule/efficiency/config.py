from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.rule.efficiency.exception import (
    SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase,
)


class RuleEfficiencyConfig(HarnessSection):
    """The ``rules.efficiency`` section of harness.yaml, which switches the efficiency report gate of the start rule.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``rules.efficiency``.
        required_before_next_phase (bool): Whether the next phase is held until the efficiency report of the one
            before it is written, under the key ``required-before-next-phase``.
    """

    SECTION: ClassVar[str] = "rules.efficiency"

    required_before_next_phase: bool = Field(
        default=True, description="Whether the next phase waits for the efficiency report of the one before."
    )

    @field_validator("required_before_next_phase", mode="before")
    def validate_required_before_next_phase(cls, value: JsonValue) -> bool:
        """Check that the switch is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw switch.

        Returns:
            bool: The boolean, or ``True`` for ``None``.

        Raises:
            SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase: If the value is not a boolean.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(
            f"Invalid required-before-next-phase: {value!r}.", "Give true or false."
        )
