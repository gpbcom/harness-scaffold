from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.pack.rule.exception import (
    SERulePackRuleIdMismatch,
    SERulePackRuleInvalidDefinition,
    SERulePackRuleInvalidEntry,
    SERulePackRuleInvalidPage,
)


class RulePackRule(BaseModel):
    """One rule read from a pack: its entry, its page and its definition.

    Attributes:
        entry (RuleEntry): The rule's entry.
        page (str): The Markdown of the rule's page, kept as given.
        definition (RuleDefinition): The rule's definition.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    entry: RuleEntry = Field(description="The rule's entry.")
    page: str = Field(description="The Markdown of the rule's page, kept as given.")
    definition: RuleDefinition = Field(description="The rule's definition.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("entry", mode="before")
    def validate_entry(cls, value: JsonValue) -> RuleEntry:
        """Check that ``entry`` is a rule entry.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleEntry: The entry.

        Raises:
            SERulePackRuleInvalidEntry: If the value is not an entry.
        """
        if isinstance(value, RuleEntry):
            return value
        try:
            return RuleEntry.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERulePackRuleInvalidEntry(f"Invalid entry: {value!r}.", "Must be a rule entry.") from error

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a non-blank string, which is kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The page, unchanged.

        Raises:
            SERulePackRuleInvalidPage: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERulePackRuleInvalidPage(f"Invalid page: {value!r}.", "Must be a non-blank string.")
        return value

    @field_validator("definition", mode="before")
    def validate_definition(cls, value: JsonValue) -> RuleDefinition:
        """Check that ``definition`` is a rule definition.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleDefinition: The definition.

        Raises:
            SERulePackRuleInvalidDefinition: If the value is not a definition.
        """
        if isinstance(value, RuleDefinition):
            return value
        try:
            return RuleDefinition.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERulePackRuleInvalidDefinition(
                f"Invalid definition: {value!r}.", "Must be a rule definition."
            ) from error

    @model_validator(mode="after")
    def validate_ids(self) -> RulePackRule:  # noqa: N804
        """Check that the entry and the definition have the same id.

        Returns:
            RulePackRule: This rule.

        Raises:
            SERulePackRuleIdMismatch: If the two ids differ.
        """
        if self.entry.id != self.definition.id:
            raise SERulePackRuleIdMismatch(
                f"The entry {self.entry.id} and the definition {self.definition.id} differ.",
                "Give both the same id.",
            )
        return self

    @property
    def id(self) -> str:
        """Return the rule's id.

        Returns:
            str: The entry's id.
        """
        return self.entry.id
