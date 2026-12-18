from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
from pydantic import ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.brief.exception import (
    SEPanelBriefsInvalidRoles,
    SEPanelBriefsInvalidTechniques,
)
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


class PanelBriefs(InterviewModel):
    """The brief each role agent and each technique agent is given.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        roles (Dict[PanelRole, str]): The brief of every role.
        techniques (Dict[FacilitationTechnique, str]): The brief of every technique.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    roles: Dict[PanelRole, str] = Field(description="The brief of every role.")
    techniques: Dict[FacilitationTechnique, str] = Field(description="The brief of every technique.")

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> Dict[PanelRole, str]:
        """Check that ``roles`` holds one non-empty brief for every PanelRole, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[PanelRole, str]: The stripped briefs.

        Raises:
            SEPanelBriefsInvalidRoles: If the value is no mapping, a key is no role or a brief is empty or missing.
        """
        briefs: Dict[PanelRole, str] = {}
        if isinstance(value, dict):
            for key, brief in value.items():
                if (
                    (not isinstance(key, PanelRole) and key not in [member.value for member in PanelRole])
                    or not isinstance(brief, str)
                    or not brief.strip()
                ):
                    briefs = {}
                    break
                briefs[PanelRole(key)] = brief.strip()
        if len(briefs) != len(PanelRole):
            raise SEPanelBriefsInvalidRoles(
                f"Invalid roles: {value!r}.", "Must give one non-empty brief to each role, and no other key."
            )
        return briefs

    @field_validator("techniques", mode="before")
    def validate_techniques(cls, value: JsonValue) -> Dict[FacilitationTechnique, str]:
        """Check that ``techniques`` holds one non-empty brief for every technique, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[FacilitationTechnique, str]: The stripped briefs.

        Raises:
            SEPanelBriefsInvalidTechniques: If the value is no mapping, a key is no technique, a brief is empty or a
                technique has none.
        """
        briefs: Dict[FacilitationTechnique, str] = {}
        if isinstance(value, dict):
            for key, brief in value.items():
                if (
                    (
                        not isinstance(key, FacilitationTechnique)
                        and key not in [member.value for member in FacilitationTechnique]
                    )
                    or not isinstance(brief, str)
                    or not brief.strip()
                ):
                    briefs = {}
                    break
                briefs[FacilitationTechnique(key)] = brief.strip()
        if len(briefs) != len(FacilitationTechnique):
            raise SEPanelBriefsInvalidTechniques(
                f"Invalid techniques: {value!r}.",
                "Must give one non-empty brief to each technique, and no other key.",
            )
        return briefs
