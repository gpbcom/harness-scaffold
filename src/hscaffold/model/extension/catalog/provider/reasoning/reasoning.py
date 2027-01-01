from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.extension.catalog.provider.reasoning.exception import SEProviderReasoningInvalidSetting


class ProviderReasoning(BaseModel):
    """A provider's own setting of each reasoning level.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        low (str): The setting of the low level.
        medium (str): The setting of the medium level.
        high (str): The setting of the high level.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    low: str = Field(description="The setting of the low level.")
    medium: str = Field(description="The setting of the medium level.")
    high: str = Field(description="The setting of the high level.")

    @field_validator("low", "medium", "high", mode="before")
    def validate_setting(cls, value: JsonValue) -> str:
        """Check that a setting is a non-empty string or a whole number.

        Args:
            value (JsonValue): The raw setting.

        Returns:
            str: The stripped setting.

        Raises:
            SEProviderReasoningInvalidSetting: If the value is not valid.
        """
        if isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).strip():
            return str(value).strip()
        raise SEProviderReasoningInvalidSetting(
            f"Invalid setting: {value!r}.",  # noqa: E501
            "Must be a non-empty string or a whole number.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def setting_for(self, level: ReasoningLevel) -> str:
        """Return the setting of a reasoning level.

        Args:
            level (ReasoningLevel): The level wanted.

        Returns:
            str: The setting of that level.
        """
        match level:
            case ReasoningLevel.LOW:
                return self.low
            case ReasoningLevel.MEDIUM:
                return self.medium
            case ReasoningLevel.HIGH:
                return self.high
