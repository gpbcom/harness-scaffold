from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.instruction.extraction.exception import (
    SEInstructionExtractionInvalidContext,
    SEInstructionExtractionInvalidFilesRead,
    SEInstructionExtractionInvalidGaps,
    SEInstructionExtractionInvalidRules,
)
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.source import RuleSource


class InstructionExtraction(BaseModel):
    """What the instruction step found in the AI coding tool instructions of one project.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        files_read (List[str]): The relative POSIX paths of the instruction files read.
        rules (List[ExtractedRule]): The rules extracted.
        context (List[RuleSource]): The citations of the paragraphs that state no behaviour.
        gaps (List[InstructionGap]): The files not read and the includes not followed.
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

    files_read: List[str] = Field(default=[], description="The relative POSIX paths of the instruction files read.")
    rules: List[ExtractedRule] = Field(default=[], description="The rules extracted.")
    context: List[RuleSource] = Field(
        default=[], description="The citations of the paragraphs that state no behaviour."
    )
    gaps: List[InstructionGap] = Field(default=[], description="The files not read and the includes not followed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("files_read", mode="before")
    def validate_files_read(cls, value: JsonValue) -> JsonValue:
        """Keep a list of relative paths, stripped, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The stripped paths.

        Raises:
            SEInstructionExtractionInvalidFilesRead: If the value is not a list of relative paths.
        """
        if value is None:
            return []
        paths = [item.strip() for item in value if isinstance(item, str)] if isinstance(value, (list, tuple)) else []
        if not isinstance(value, (list, tuple)) or len(paths) != len(value):
            raise SEInstructionExtractionInvalidFilesRead(
                "Invalid files-read.", "Must be a list of relative paths with / separators and no .. part."
            )
        if not all(RelativePath().is_relative(path, allow_root=False) for path in paths):
            raise SEInstructionExtractionInvalidFilesRead(
                "Invalid files-read.", "Must be a list of relative paths with / separators and no .. part."
            )
        return list(paths)

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> JsonValue:
        """Keep a list of extracted rules, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEInstructionExtractionInvalidRules: If the value is not a list of extracted rules.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ExtractedRule, dict)) for item in value):
            raise SEInstructionExtractionInvalidRules("Invalid rules.", "Must be a list of extracted rules.")
        return list(value)

    @field_validator("context", mode="before")
    def validate_context(cls, value: JsonValue) -> JsonValue:
        """Keep a list of rule sources, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEInstructionExtractionInvalidContext: If the value is not a list of rule sources.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (RuleSource, dict)) for item in value):
            raise SEInstructionExtractionInvalidContext("Invalid context.", "Must be a list of rule sources.")
        return list(value)

    @field_validator("gaps", mode="before")
    def validate_gaps(cls, value: JsonValue) -> JsonValue:
        """Keep a list of instruction gaps, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEInstructionExtractionInvalidGaps: If the value is not a list of instruction gaps.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (InstructionGap, dict)) for item in value):
            raise SEInstructionExtractionInvalidGaps("Invalid gaps.", "Must be a list of instruction gaps.")
        return list(value)
