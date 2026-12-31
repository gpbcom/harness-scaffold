from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.personal.variant.brief.exception import (
    SEVariantBriefInvalidKind,
    SEVariantBriefInvalidText,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class VariantBrief(BaseModel):
    """The personal addition to the brief of one agent kind (REQ-T01-14).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        kind (AgentKind): The agent kind whose brief gets the addition.
        text (str): The personal addition to the kind's brief.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    kind: AgentKind = Field(description="The agent kind whose brief gets the addition.")
    text: str = Field(description="The personal addition to the kind's brief.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> AgentKind:
        """Check that the kind is one of ``AgentKind``.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            AgentKind: The kind.

        Raises:
            SEVariantBriefInvalidKind: If the value is not valid.
        """
        if not isinstance(value, str) or value.strip() not in list(AgentKind):
            raise SEVariantBriefInvalidKind(f"Invalid kind: {value!r}.", "Must be an agent kind, such as reviewer.")
        return AgentKind(value.strip())

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that the text is a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SEVariantBriefInvalidText: If the value is not valid.

        Notes:
            - **The message never quotes the value**, which is the person's own text.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEVariantBriefInvalidText("Invalid text: empty or not a string.", "Must be a non-empty string.")
        return value.strip()
