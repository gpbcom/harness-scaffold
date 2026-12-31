from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.answer.exception import SEPanelAnswerInvalidProposals
from hscaffold.model.module.setup.interview.panel.question.question import PanelQuestion


class PanelAnswer(InterviewModel):
    """The typed answer of one author of the panel: the questions it proposes.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        proposals (List[PanelQuestion]): The questions proposed, possibly none.
    """

    proposals: List[PanelQuestion] = Field(description="The questions proposed, possibly none.")

    @field_validator("proposals", mode="before")
    def validate_proposals(cls, value: JsonValue) -> JsonValue:
        """Check that ``proposals`` is a list, whose items are then validated one by one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEPanelAnswerInvalidProposals: If the value is no list.
        """
        if not isinstance(value, list):
            raise SEPanelAnswerInvalidProposals(f"Invalid proposals: {value!r}.", "Must be a list of proposals.")
        return value
