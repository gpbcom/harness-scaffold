from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.linter.file.file import UnreadFile
from hscaffold.model.module.adoption.linter.outcome.exception import (
    SELinterOutcomeInvalidRules,
    SELinterOutcomeInvalidUnread,
)
from hscaffold.model.module.adoption.rule.rule import ExtractedRule


class LinterOutcome(BaseModel):
    """What the linter step of adopt extracted: the rules, and the files it found and did not read.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        rules (List[ExtractedRule]): The rules extracted from the linter and formatter configuration.
        unread (List[UnreadFile]): The configuration files found and not read.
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

    rules: List[ExtractedRule] = Field(default_factory=list, description="The rules extracted.")
    unread: List[UnreadFile] = Field(default_factory=list, description="The files found and not read.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> JsonValue:
        """Check that ``rules`` is a list of rules, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SELinterOutcomeInvalidRules: If the value is no list, or an item is no rule or dictionary.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ExtractedRule, dict)) for item in value):
            raise SELinterOutcomeInvalidRules(f"Invalid rules: {value!r}.", "Must be a list of extracted rules.")
        return list(value)

    @field_validator("unread", mode="before")
    def validate_unread(cls, value: JsonValue) -> JsonValue:
        """Check that ``unread`` is a list of unread files, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SELinterOutcomeInvalidUnread: If the value is no list, or an item is no unread file or dictionary.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (UnreadFile, dict)) for item in value):
            raise SELinterOutcomeInvalidUnread(f"Invalid unread: {value!r}.", "Must be a list of unread files.")
        return list(value)
