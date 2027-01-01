from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.provider.tier.exception import SEProviderTiersInvalidName


class ProviderTiers(BaseModel):
    """The name of the model of each tier of one provider.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        strong (str): The model of the strong tier.
        mid (str): The model of the mid tier.
        light (str): The model of the light tier.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    strong: str = Field(description="The model of the strong tier.")
    mid: str = Field(description="The model of the mid tier.")
    light: str = Field(description="The model of the light tier.")

    @field_validator("strong", "mid", "light", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that a model name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEProviderTiersInvalidName: If the value is not valid.
        """
        if isinstance(value, str) and value.strip():
            return str(value).strip()
        raise SEProviderTiersInvalidName(
            f"Invalid name: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def model_for(self, tier: AgentTier) -> str:
        """Return the name of the model of a tier.

        Args:
            tier (AgentTier): The tier wanted.

        Returns:
            str: The name of that tier.
        """
        match tier:
            case AgentTier.STRONG:
                return self.strong
            case AgentTier.MID:
                return self.mid
            case AgentTier.LIGHT:
                return self.light
