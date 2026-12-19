from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.exception import (
    SEExtractedRuleInvalidConflictsWith,
    SEExtractedRuleInvalidDecidedBy,
    SEExtractedRuleInvalidEnforced,
    SEExtractedRuleInvalidEnforcers,
    SEExtractedRuleInvalidId,
    SEExtractedRuleInvalidLanguage,
    SEExtractedRuleInvalidOrigin,
    SEExtractedRuleInvalidOriginalStatement,
    SEExtractedRuleInvalidSources,
    SEExtractedRuleInvalidStatement,
    SEExtractedRuleInvalidStatus,
)
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.rule.source.source import RuleSource


class ExtractedRule(BaseModel):
    """A rule extracted from an existing project, with every place it comes from (BR-F2-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        ID_PATTERN (ClassVar[str]): The pattern an id matches in full.
        id (str): The id of the rule, ``AR-`` and two digits or more.
        statement (str): The rule as the engine states it, without any secret.
        original_statement (Optional[str]): The statement as extracted, before the person edited it.
        origin (ExtractedRuleOrigin): The kind of evidence the rule comes from.
        status (ExtractedRuleStatus): Where the rule stands in the person's review.
        sources (List[RuleSource]): Where the rule comes from, at least one.
        enforcers (List[str]): The tools that enforce the rule.
        enforced (bool): Whether a tool enforces the rule, which needs an enforcer.
        language (Optional[str]): The language the rule applies to.
        conflicts_with (List[str]): The ids of the rules it contradicts, never its own.
        decided_by (Optional[str]): Who decided the rule.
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

    ID_PATTERN: ClassVar[str] = r"AR-\d{2,}"

    id: str = Field(description="The id of the rule, AR- and two digits or more.")
    statement: str = Field(description="The rule as the engine states it, without any secret.")
    original_statement: Optional[str] = Field(default=None, description="The statement as extracted, before an edit.")
    origin: ExtractedRuleOrigin = Field(description="The kind of evidence the rule comes from.")
    status: ExtractedRuleStatus = Field(
        default=ExtractedRuleStatus.EXTRACTED, description="Where the rule stands in the person's review."
    )
    sources: List[RuleSource] = Field(description="Where the rule comes from, at least one.")
    enforcers: List[str] = Field(default_factory=list, description="The tools that enforce the rule.")
    enforced: bool = Field(default=False, description="Whether a tool enforces the rule.")
    language: Optional[str] = Field(default=None, description="The language the rule applies to.")
    conflicts_with: List[str] = Field(default_factory=list, description="The ids of the rules it contradicts.")
    decided_by: Optional[str] = Field(default=None, description="Who decided the rule.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches ``ID_PATTERN`` in full.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The id.

        Raises:
            SEExtractedRuleInvalidId: If the value is no string or does not match the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.ID_PATTERN, value):
            raise SEExtractedRuleInvalidId(f"Invalid id: {value!r}.", f"Must match {cls.ID_PATTERN}.")
        return value

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped statement.

        Raises:
            SEExtractedRuleInvalidStatement: If the value is no string, is empty or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEExtractedRuleInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SEExtractedRuleInvalidStatement(
                "Invalid statement: it holds a secret.", "Remove the secret from the statement."
            )
        return text

    @field_validator("original_statement", mode="before")
    def validate_original_statement(cls, value: JsonValue) -> Optional[str]:
        """Check that ``original-statement`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped statement.

        Raises:
            SEExtractedRuleInvalidOriginalStatement: If the value is no string, is empty or holds a secret.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEExtractedRuleInvalidOriginalStatement(
                f"Invalid original-statement: {value!r}.", "Must be a non-empty string or None."
            )
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SEExtractedRuleInvalidOriginalStatement(
                "Invalid original-statement: it holds a secret.", "Remove the secret from the statement."
            )
        return text

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> ExtractedRuleOrigin:
        """Check that ``origin`` is an extracted rule origin or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ExtractedRuleOrigin: The origin.

        Raises:
            SEExtractedRuleInvalidOrigin: If the value is no extracted rule origin.
        """
        if isinstance(value, ExtractedRuleOrigin):
            return value
        allowed = [origin.value for origin in ExtractedRuleOrigin]
        if isinstance(value, str) and value.strip() in allowed:
            return ExtractedRuleOrigin(value.strip())
        raise SEExtractedRuleInvalidOrigin(f"Invalid origin: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> ExtractedRuleStatus:
        """Check that ``status`` is an extracted rule status or its value, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ExtractedRuleStatus: The status.

        Raises:
            SEExtractedRuleInvalidStatus: If the value is no extracted rule status.
        """
        if value is None:
            return ExtractedRuleStatus.EXTRACTED
        if isinstance(value, ExtractedRuleStatus):
            return value
        allowed = [status.value for status in ExtractedRuleStatus]
        if isinstance(value, str) and value.strip() in allowed:
            return ExtractedRuleStatus(value.strip())
        raise SEExtractedRuleInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("sources", mode="before")
    def validate_sources(cls, value: JsonValue) -> JsonValue:
        """Check that ``sources`` is a list of at least one source.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEExtractedRuleInvalidSources: If the value is no list or is empty.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEExtractedRuleInvalidSources(
                "Invalid sources: there is no source.", "Must be a list of at least one source."
            )
        return list(value)

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: JsonValue) -> List[str]:
        """Check that ``enforcers`` is a list of non-empty texts, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped enforcers.

        Raises:
            SEExtractedRuleInvalidEnforcers: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEExtractedRuleInvalidEnforcers(
                f"Invalid enforcers: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("enforced", mode="before")
    def validate_enforced(cls, value: JsonValue) -> bool:
        """Check that ``enforced`` is a boolean, and default ``None`` to ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEExtractedRuleInvalidEnforced: If the value is no boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEExtractedRuleInvalidEnforced(f"Invalid enforced: {value!r}.", "Must be true or false.")
        return value

    @field_validator("language", mode="before")
    def validate_language(cls, value: JsonValue) -> Optional[str]:
        """Check that ``language`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEExtractedRuleInvalidLanguage: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEExtractedRuleInvalidLanguage(f"Invalid language: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()

    @field_validator("conflicts_with", mode="before")
    def validate_conflicts_with(cls, value: JsonValue) -> List[str]:
        """Check that ``conflicts-with`` is a list of ids, and default ``None`` to an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ids.

        Raises:
            SEExtractedRuleInvalidConflictsWith: If the value is no list or an item does not match the id pattern.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(
            not isinstance(item, str) or not re.fullmatch(cls.ID_PATTERN, item) for item in value
        ):
            raise SEExtractedRuleInvalidConflictsWith(
                f"Invalid conflicts-with: {value!r}.", f"Must be a list of ids matching {cls.ID_PATTERN}."
            )
        return [str(item) for item in value]

    @field_validator("decided_by", mode="before")
    def validate_decided_by(cls, value: JsonValue) -> Optional[str]:
        """Check that ``decided-by`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SEExtractedRuleInvalidDecidedBy: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEExtractedRuleInvalidDecidedBy(
                f"Invalid decided-by: {value!r}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @model_validator(mode="after")
    def validate_rule(self) -> ExtractedRule:  # noqa: N804
        """Check ``enforced`` against ``enforcers`` and ``conflicts-with`` against ``id``.

        Returns:
            ExtractedRule: The rule, unchanged.

        Raises:
            SEExtractedRuleInvalidEnforced: If the rule is enforced and has no enforcer.
            SEExtractedRuleInvalidConflictsWith: If the rule is in conflict with itself.
        """
        if self.enforced and not self.enforcers:
            raise SEExtractedRuleInvalidEnforced("Invalid enforced: there is no enforcer.", "Add an enforcer.")
        if self.id in self.conflicts_with:
            raise SEExtractedRuleInvalidConflictsWith(
                f"Invalid conflicts-with: {self.id!r} is the rule's own id.", "Remove the rule's own id."
            )
        return self
