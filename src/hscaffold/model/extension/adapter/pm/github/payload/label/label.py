from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.label.label import LabelNode
from hscaffold.model.extension.adapter.pm.github.payload.label.exception import SELabelPayloadInvalidLabel


class LabelPayload(GitHubGraphqlModel):
    """The payload of CreateLabel: the label created.

    Attributes:
        label (LabelNode): The label created.
    """

    label: LabelNode = Field(description="The label created.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> JsonValue:
        """Check that the label is an object.

        Args:
            value (JsonValue): The raw label.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SELabelPayloadInvalidLabel: If the value is not a LabelNode object.
        """
        if not isinstance(value, (dict, LabelNode)):
            raise SELabelPayloadInvalidLabel(
                f"Invalid label: {value!r}.",
                "Must be a LabelNode object.",
            )
        return value
