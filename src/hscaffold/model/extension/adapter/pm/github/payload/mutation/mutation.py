from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.payload.mutation.exception import (
    SEMutationPayloadInvalidClientMutationId,
)


class MutationPayload(GitHubGraphqlModel):
    """The payload of a mutation that selects nothing but its client mutation id (RemoveLabels).

    Attributes:
        client_mutation_id (Optional[str]): The client mutation id, as sent.
    """

    client_mutation_id: Optional[str] = Field(default=None, description="The client mutation id, as sent.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("client_mutation_id", mode="before")
    def validate_client_mutation_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the client mutation id is absent or a string.

        Args:
            value (JsonValue): The raw client mutation id.

        Returns:
            Optional[str]: The string as sent, or ``None``.

        Raises:
            SEMutationPayloadInvalidClientMutationId: If the value is neither ``None`` nor a string.
        """
        if value is not None and not isinstance(value, str):
            raise SEMutationPayloadInvalidClientMutationId(
                f"Invalid client mutation id: {value!r}.",
                "Must be a string or null.",
            )
        return value
