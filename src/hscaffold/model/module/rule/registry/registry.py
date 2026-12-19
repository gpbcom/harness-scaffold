from __future__ import annotations

# Standard library imports
import re
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.registry.exception import SEEnforcementRegistryInvalidRules


class EnforcementRegistry(BaseModel):
    """The enforcers of each rule, keyed by rule id.

    Attributes:
        rules (Dict[str, List[Enforcer]]): The enforcers of each rule, in the order they were added.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rules: Dict[str, List[Enforcer]] = Field(
        default_factory=dict, description="The enforcers of each rule, in the order they were added."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> Dict[str, List[Enforcer]]:
        """Check that ``rules`` maps rule ids to lists of enforcers, ``None`` giving an empty mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, List[Enforcer]]: The enforcers of each rule.

        Raises:
            SEEnforcementRegistryInvalidRules: If the value is no mapping, a key is no rule id or an item is no
                enforcer.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SEEnforcementRegistryInvalidRules(f"Invalid rules: {value!r}.", "Must be a mapping of rule ids.")
        rules: Dict[str, List[Enforcer]] = {}
        for key, items in value.items():
            if not isinstance(key, str) or not re.fullmatch(RuleEntry.ID_PATTERN, key):
                raise SEEnforcementRegistryInvalidRules(
                    f"Invalid rule id: {key!r}.", f"Must match {RuleEntry.ID_PATTERN}."
                )
            if not isinstance(items, list):
                raise SEEnforcementRegistryInvalidRules(
                    f"Invalid enforcers of {key}: {items!r}.", "Must be a list of enforcers."
                )
            enforcers: List[Enforcer] = []
            for item in items:
                try:
                    enforcers.append(Enforcer.model_validate(item))
                except (SEInvalidModelException, ValidationError) as error:
                    raise SEEnforcementRegistryInvalidRules(
                        f"Invalid enforcer of {key}: {item!r}.", "Must hold a kind, a path and what it does."
                    ) from error
            rules[key] = enforcers
        return rules

    @property
    def rule_ids(self) -> List[str]:
        """Return the rule ids, sorted by prefix then by number.

        Returns:
            List[str]: The keys, ``RULE-2`` before ``RULE-10``.
        """
        return sorted(self.rules, key=lambda rule_id: (rule_id.rsplit("-", 1)[0], int(rule_id.rsplit("-", 1)[1])))

    def enforcers(self, rule_id: str) -> List[Enforcer]:
        """Return the enforcers of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            List[Enforcer]: The rule's list, empty when the rule is absent.
        """
        return list(self.rules.get(rule_id, []))

    def with_enforcer(self, rule_id: str, enforcer: Enforcer) -> EnforcementRegistry:
        """Return a copy with one enforcer added to a rule.

        Args:
            rule_id (str): The rule's id.
            enforcer (Enforcer): The enforcer to add.

        Returns:
            EnforcementRegistry: A copy where the enforcer is last in the rule's list, or replaces in its place the
                enforcer of the same kind and path.
        """
        current = self.enforcers(rule_id)
        position = next(
            (index for index, item in enumerate(current) if (item.kind, item.path) == (enforcer.kind, enforcer.path)),
            None,
        )
        if position is None:
            current.append(enforcer)
        else:
            current[position] = enforcer
        rules = {key: list(items) for key, items in self.rules.items()}
        rules[rule_id] = current
        return EnforcementRegistry(rules=rules)

    def without_path(self, rule_id: str, path: str) -> EnforcementRegistry:
        """Return a copy without the enforcers of one rule that have a path.

        Args:
            rule_id (str): The rule's id.
            path (str): The path to remove, backslashes being read as slashes.

        Returns:
            EnforcementRegistry: A copy where the rule keeps an empty list when none is left.
        """
        wanted = path.strip().replace("\\", "/")
        rules = {key: list(items) for key, items in self.rules.items()}
        if rule_id in rules:
            rules[rule_id] = [item for item in rules[rule_id] if item.path != wanted]
        return EnforcementRegistry(rules=rules)

    def without_rule(self, rule_id: str) -> EnforcementRegistry:
        """Return a copy without one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            EnforcementRegistry: A copy without the key ``rule_id``, an equal copy when it is absent.
        """
        rules = {key: list(items) for key, items in self.rules.items() if key != rule_id}
        return EnforcementRegistry(rules=rules)
