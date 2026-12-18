from __future__ import annotations

# Standard library imports
import re
from typing import List, Set

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.definition.exception import (
    SERuleDefinitionInvalidBacklog,
    SERuleDefinitionInvalidEnforcers,
    SERuleDefinitionInvalidExamples,
    SERuleDefinitionInvalidId,
    SERuleDefinitionInvalidScope,
    SERuleDefinitionInvalidSeverity,
)
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.example.example import RuleExamples
from hscaffold.model.module.rule.scope.scope import RuleScope


class RuleDefinition(BaseModel):
    """The rule file of the new format, beside the rule's page.

    Attributes:
        id (str): The rule's id, such as ``TKT-1``.
        scope (RuleScope): The paths and languages the rule applies to.
        severity (RuleSeverity): The severity of a gap of this rule.
        examples (RuleExamples): The broken and the clean example of the rule.
        enforcers (List[Enforcer]): The enforcers of the rule, at least one.
        backlog (List[str]): The project's files that already broke the rule when it was added.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    id: str = Field(default="", description="The rule's id.")
    scope: RuleScope = Field(default_factory=RuleScope, description="The paths and languages the rule applies to.")
    severity: RuleSeverity = Field(default=RuleSeverity.ERROR, description="The severity of a gap of this rule.")
    examples: RuleExamples = Field(default_factory=dict, description="The broken and the clean example.")  # type: ignore[assignment]
    enforcers: List[Enforcer] = Field(default_factory=list, description="The enforcers of the rule.")
    backlog: List[str] = Field(
        default_factory=list, description="The project's files that already broke the rule when it was added."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` matches the id pattern and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERuleDefinitionInvalidId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.match(RuleEntry.ID_PATTERN, text) is None:
            raise SERuleDefinitionInvalidId(f"Invalid id: {value!r}.", f"Must match {RuleEntry.ID_PATTERN}.")
        return text

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> RuleScope:
        """Check that ``scope`` is a scope or a mapping, ``None`` giving the default scope.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleScope: The scope.

        Raises:
            SERuleDefinitionInvalidScope: If the value is neither a scope nor a valid mapping.
        """
        if value is None:
            return RuleScope()
        if isinstance(value, RuleScope):
            return value
        try:
            if not isinstance(value, dict):
                raise SERuleDefinitionInvalidScope(f"Invalid scope: {value!r}.", "Must be a mapping.")
            return RuleScope.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleDefinitionInvalidScope(f"Invalid scope: {value!r}.", "Must be a valid scope.") from error

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> RuleSeverity:
        """Check that ``severity`` is a severity, ``None`` giving ``error``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleSeverity: The severity.

        Raises:
            SERuleDefinitionInvalidSeverity: If the value is no severity.
        """
        if value is None:
            return RuleSeverity.ERROR
        if isinstance(value, RuleSeverity):
            return value
        if isinstance(value, str):
            for severity in RuleSeverity:
                if severity.value == value:
                    return severity
        raise SERuleDefinitionInvalidSeverity(
            f"Invalid severity: {value!r}.", f"Must be one of {[item.value for item in RuleSeverity]}."
        )

    @field_validator("examples", mode="before")
    def validate_examples(cls, value: JsonValue) -> RuleExamples:
        """Check that ``examples`` is a set of examples or a mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleExamples: The examples.

        Raises:
            SERuleDefinitionInvalidExamples: If the value is none, or is refused.
        """
        if isinstance(value, RuleExamples):
            return value
        try:
            if not isinstance(value, dict):
                raise SERuleDefinitionInvalidExamples(f"Invalid examples: {value!r}.", "Must be a mapping.")
            return RuleExamples.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleDefinitionInvalidExamples(f"Invalid examples: {value!r}.", "Must be valid examples.") from error

    @field_validator("enforcers", mode="before")
    def validate_enforcers(cls, value: JsonValue) -> List[Enforcer]:
        """Check that ``enforcers`` is a non-empty list of enforcers or mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[Enforcer]: The enforcers.

        Raises:
            SERuleDefinitionInvalidEnforcers: If the value is no list, is empty or holds an invalid enforcer.
        """
        if not isinstance(value, list) or not value:
            raise SERuleDefinitionInvalidEnforcers(f"Invalid enforcers: {value!r}.", "Must be a non-empty list.")
        enforcers: List[Enforcer] = []
        for item in value:
            try:
                enforcers.append(Enforcer.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleDefinitionInvalidEnforcers(
                    f"Invalid enforcer: {item!r}.", "Must be an enforcer."
                ) from error
        return enforcers

    @field_validator("backlog", mode="before")
    def validate_backlog(cls, value: JsonValue) -> List[str]:
        """Check that ``backlog`` is a list of relative paths, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, with forward slashes, sorted and without duplicates.

        Raises:
            SERuleDefinitionInvalidBacklog: If the value is no list or holds an invalid path.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleDefinitionInvalidBacklog(f"Invalid backlog: {value!r}.", "Must be a list of paths.")
        paths: Set[str] = set()
        for item in value:
            text = item.strip().replace("\\", "/") if isinstance(item, str) else ""
            invalid = (
                not text
                or text.startswith("/")
                or re.match(RuleScope.DRIVE_PATTERN, text) is not None
                or ".." in text.split("/")
            )
            if invalid:
                raise SERuleDefinitionInvalidBacklog(
                    f"Invalid backlog: {value!r}.",
                    "Each must be a relative path without a drive letter or a parent segment.",
                )
            paths.add(text)
        return sorted(paths)

    @property
    def provable_enforcers(self) -> List[Enforcer]:
        """Return the enforcers that can be proved on the examples.

        Returns:
            List[Enforcer]: The enforcers whose ``provable`` is ``True``, in order.
        """
        return [enforcer for enforcer in self.enforcers if enforcer.provable]
