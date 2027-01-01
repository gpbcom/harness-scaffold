from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.brief.technique.exception import (
    SEPanelTechniqueBriefsInvalidBrief,
)
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique


class PanelTechniqueBriefs(InterviewModel):
    """The brief each technique agent is given.

    Attributes:
        advanced_elicitation (str): The brief of the advanced elicitation.
        brainstorming (str): The brief of the brainstorming.
        prfaq (str): The brief of the press release and its questions.
        probe (str): The brief of the probes.
    """

    advanced_elicitation: str = Field(description="The brief of the advanced elicitation.")
    brainstorming: str = Field(description="The brief of the brainstorming.")
    prfaq: str = Field(description="The brief of the press release and its questions.")
    probe: str = Field(description="The brief of the probes.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("advanced_elicitation", "brainstorming", "prfaq", "probe", mode="before")
    def validate_brief(cls, value: JsonValue) -> str:
        """Check that a brief is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw brief.

        Returns:
            str: The stripped brief.

        Raises:
            SEPanelTechniqueBriefsInvalidBrief: If it is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEPanelTechniqueBriefsInvalidBrief(
            f"Invalid brief: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    def brief_for_technique(self, technique: FacilitationTechnique) -> str:
        """Give the brief of one technique.

        Args:
            technique (FacilitationTechnique): The technique.

        Returns:
            str: The brief.
        """
        match technique:
            case FacilitationTechnique.ADVANCED_ELICITATION:
                return self.advanced_elicitation
            case FacilitationTechnique.BRAINSTORMING:
                return self.brainstorming
            case FacilitationTechnique.PRFAQ:
                return self.prfaq
            case FacilitationTechnique.PROBE:
                return self.probe
