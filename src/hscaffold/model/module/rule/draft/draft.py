from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.draft.example.example import RuleDraftExample
from hscaffold.model.module.rule.draft.exception import (
    SERuleDraftInvalidEnforcers,
    SERuleDraftInvalidExample,
    SERuleDraftInvalidScope,
    SERuleDraftInvalidSeverity,
    SERuleDraftInvalidText,
    SERuleDraftInvalidTitle,
)
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.scope.scope import RuleScope


class RuleDraft(BaseModel):
    """A rule drafted from the chat, with its two examples.

    Attributes:
        title (str): The rule's title, on one line.
        statement (str): The rule's statement.
        why (str): Why the rule exists.
        check (str): How the rule is checked.
        scope (RuleScope): The paths and languages the rule applies to.
        severity (RuleSeverity): The severity of a gap of this rule.
        enforcers (List[Enforcer]): The enforcers of the rule, at least one.
        broken (RuleDraftExample): The example the rule must flag.
        clean (RuleDraftExample): The example the rule must accept.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    title: str = Field(default="", description="The rule's title.")
    statement: str = Field(default="", description="The rule's statement.")
    why: str = Field(default="", description="Why the rule exists.")
    check: str = Field(default="", description="How the rule is checked.")
    scope: RuleScope = Field(default_factory=RuleScope, description="The paths and languages the rule applies to.")
    severity: RuleSeverity = Field(default=RuleSeverity.ERROR, description="The severity of a gap of this rule.")
    enforcers: List[Enforcer] = Field(default_factory=list, description="The enforcers of the rule.")
    broken: RuleDraftExample = Field(default_factory=dict, description="The broken example.")  # type: ignore[assignment]
    clean: RuleDraftExample = Field(default_factory=dict, description="The clean example.")  # type: ignore[assignment]

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty single line and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SERuleDraftInvalidTitle: If the value is no string, is empty or has several lines.
        """
        title = value.strip() if isinstance(value, str) else ""
        if not title or "\n" in title or "\r" in title:
            raise SERuleDraftInvalidTitle(f"Invalid title: {value!r}.", "Must be one non-empty line.")
        return title

    @field_validator("statement", "why", "check", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that a text field is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERuleDraftInvalidText: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERuleDraftInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> RuleScope:
        """Check that ``scope`` is a scope or a mapping, ``None`` giving the default scope.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleScope: The scope.

        Raises:
            SERuleDraftInvalidScope: If the value is neither a scope nor a valid mapping.
        """
        if value is None:
            return RuleScope()
        if isinstance(value, RuleScope):
            return value
        try:
            if not isinstance(value, dict):
                raise SERuleDraftInvalidScope(f"Invalid scope: {value!r}.", "Must be a mapping.")
            return RuleScope.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleDraftInvalidScope(f"Invalid scope: {value!r}.", "Must be a valid scope.") from error

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> RuleSeverity:
        """Check that ``severity`` is a severity, ``None`` giving ``error``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleSeverity: The severity.

        Raises:
            SERuleDraftInvalidSeverity: If the value is no severity.
        """
        if value is None:
            return RuleSeverity.ERROR
        if isinstance(value, RuleSeverity):
            return value
        if isinstance(value, str):
            for severity in RuleSeverity:
                if severity.value == value:
                    return severity
        raise SERuleDraftInvalidSeverity(
            f"Invalid severity: {value!r}.", f"Must be one of {[item.value for item in RuleSeverity]}."
        )

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: JsonValue) -> List[Enforcer]:
        """Check that ``enforcers`` is a non-empty list of enforcers or mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[Enforcer]: The enforcers.

        Raises:
            SERuleDraftInvalidEnforcers: If the value is no list, is empty or holds an invalid enforcer.
        """
        if not isinstance(value, list) or not value:
            raise SERuleDraftInvalidEnforcers(f"Invalid enforcers: {value!r}.", "Must be a non-empty list.")
        enforcers: List[Enforcer] = []
        for item in value:
            try:
                enforcers.append(Enforcer.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleDraftInvalidEnforcers(f"Invalid enforcer: {item!r}.", "Must be an enforcer.") from error
        return enforcers

    @field_validator("broken", "clean", mode="before")
    def validate_example(cls, value: JsonValue) -> RuleDraftExample:
        """Check that an example is a draft example or a mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleDraftExample: The example.

        Raises:
            SERuleDraftInvalidExample: If the value is none, or is refused.
        """
        if isinstance(value, RuleDraftExample):
            return value
        try:
            if not isinstance(value, dict):
                raise SERuleDraftInvalidExample(f"Invalid example: {value!r}.", "Must be a mapping.")
            return RuleDraftExample.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleDraftInvalidExample(f"Invalid example: {value!r}.", "Must be a valid example.") from error
