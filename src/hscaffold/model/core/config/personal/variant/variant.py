from __future__ import annotations

# Standard library imports
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.personal.variant.brief.brief import VariantBrief
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.exception import (
    SEPersonalVariantInvalidBriefs,
    SEPersonalVariantInvalidPack,
    SEPersonalVariantInvalidParts,
)
from hscaffold.model.core.config.personal.variant.part.part import VariantPart
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class PersonalVariant(BaseModel):
    """A resolved personal variant: what a person's level changes on their own tickets (REQ-T01-14, UC-F5-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        parts (List[VariantPart]): The workflow pack, the overrides and the rules that make up the variant.
        briefs (List[VariantBrief]): The additions to the briefs, at most one per agent kind.
        pack (Optional[WorkflowPack]): The workflow pack of the variant, ``None`` when the person chose none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    parts: List[VariantPart] = Field(default_factory=list, description="The parts that make up the variant.")
    briefs: List[VariantBrief] = Field(default_factory=list, description="The additions to the briefs.")
    pack: Optional[WorkflowPack] = Field(default=None, description="The workflow pack of the variant.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def empty(self) -> bool:
        """Tell whether the variant changes nothing that is recorded.

        Returns:
            bool: ``True`` when ``parts`` is empty.
        """
        return not self.parts

    @field_validator("parts", mode="before")
    def validate_parts(cls, value: Union[JsonValue, List[VariantPart]]) -> Union[JsonValue, List[VariantPart]]:
        """Check that the parts are a list of parts or mappings.

        Args:
            value (Union[JsonValue, List[VariantPart]]): The raw parts.

        Returns:
            Union[JsonValue, List[VariantPart]]: The list, empty for ``None``, each item validated next.

        Raises:
            SEPersonalVariantInvalidParts: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (VariantPart, dict)) for item in value):
            raise SEPersonalVariantInvalidParts("Invalid parts: not a list of parts.", "Must be a list of parts.")
        return value

    @field_validator("briefs", mode="before")
    def validate_briefs(cls, value: Union[JsonValue, List[VariantBrief]]) -> Union[JsonValue, List[VariantBrief]]:
        """Check that the briefs are a list of briefs or mappings.

        Args:
            value (Union[JsonValue, List[VariantBrief]]): The raw briefs.

        Returns:
            Union[JsonValue, List[VariantBrief]]: The list, empty for ``None``, each item validated next.

        Raises:
            SEPersonalVariantInvalidBriefs: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (VariantBrief, dict)) for item in value):
            raise SEPersonalVariantInvalidBriefs("Invalid briefs: not a list of briefs.", "Must be a list of briefs.")
        return value

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: Union[JsonValue, WorkflowPack]) -> Union[JsonValue, WorkflowPack]:
        """Check that the pack is ``None``, a workflow pack or a mapping.

        Args:
            value (Union[JsonValue, WorkflowPack]): The raw pack.

        Returns:
            Union[JsonValue, WorkflowPack]: The pack, validated next.

        Raises:
            SEPersonalVariantInvalidPack: If the value is not valid.
        """
        if value is None or isinstance(value, (WorkflowPack, dict)):
            return value
        raise SEPersonalVariantInvalidPack("Invalid pack: not a workflow pack.", "Must be a workflow pack or none.")

    @model_validator(mode="after")
    def validate_variant(self) -> PersonalVariant:  # noqa: N804
        """Check that each brief and the workflow are given once, and that the pack has its part.

        Returns:
            PersonalVariant: The variant.

        Raises:
            SEPersonalVariantInvalidBriefs: If two briefs are of one agent kind.
            SEPersonalVariantInvalidParts: If two parts are workflow packs.
            SEPersonalVariantInvalidPack: If no workflow part has the name and version of the pack.
        """
        kinds = [brief.kind for brief in self.briefs]
        if len(set(kinds)) != len(kinds):
            raise SEPersonalVariantInvalidBriefs(
                "Invalid briefs: one agent kind is given twice.", "Give each agent kind at most once."
            )
        workflows = [part for part in self.parts if part.kind is VariantPartKind.WORKFLOW]
        if len(workflows) > 1:
            raise SEPersonalVariantInvalidParts(
                "Invalid parts: more than one workflow pack.", "Give at most one workflow part."
            )
        if self.pack is not None and [(part.name, part.version) for part in workflows] != [
            (self.pack.name, self.pack.version)
        ]:
            raise SEPersonalVariantInvalidPack(
                f"The pack {self.pack.name!r} has no matching workflow part.",
                "Give a workflow part with the name and the version of the pack.",
            )
        return self
