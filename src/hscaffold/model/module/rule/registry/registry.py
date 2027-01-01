from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.exception import SEEnforcementRegistryInvalidRules


class EnforcementRegistry(BaseModel):
    """The enforcers of each rule, keyed by rule id.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        rules (List[RuleEnforcement]): The enforcers of each rule, in the order the rules were added, written as the
            mapping of rule id to enforcers.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rules: List[RuleEnforcement] = Field(
        default=[], description="The enforcers of each rule, in the order the rules were added."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _with_rule(self, rule_id: str, enforcers: List[Enforcer]) -> EnforcementRegistry:
        """Return a copy where one rule has the given enforcers, in its place or last when it is new.

        Args:
            rule_id (str): The rule's id.
            enforcers (List[Enforcer]): The rule's enforcers.

        Returns:
            EnforcementRegistry: The copy.

        Raises:
            SEEnforcementRegistryInvalidRules: If ``rule_id`` is no rule id.
        """
        mapping = {entry.rule_id: entry.enforcers for entry in self.rules}
        mapping[rule_id] = enforcers
        return EnforcementRegistry.model_validate({"rules": mapping})

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: Union[JsonValue, List[RuleEnforcement]]) -> List[RuleEnforcement]:
        """Read ``rules`` from a mapping of rule id to enforcers or from a list, ``None`` giving an empty list.

        Args:
            value (Union[JsonValue, List[RuleEnforcement]]): The raw input.

        Returns:
            List[RuleEnforcement]: The enforcers of each rule, in their order.

        Raises:
            SEEnforcementRegistryInvalidRules: If the value is no mapping or list, a rule id is invalid or given
                twice, or an item is no enforcer.
        """
        if value is None:
            return []
        items: List[Union[JsonValue, RuleEnforcement]] = []
        if isinstance(value, dict):
            for key, enforcers in value.items():
                if not isinstance(enforcers, list):
                    raise SEEnforcementRegistryInvalidRules(
                        f"Invalid enforcers of {key}: {enforcers!r}.", "Must be a list of enforcers."
                    )
                items.append({"rule_id": key, "enforcers": enforcers})
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise SEEnforcementRegistryInvalidRules(f"Invalid rules: {value!r}.", "Must be a mapping of rule ids.")
        rules: Dict[str, RuleEnforcement] = {}
        for item in items:
            try:
                entry = RuleEnforcement.model_validate(item)
            except (SEInvalidModelException, ValidationError) as error:
                raise SEEnforcementRegistryInvalidRules(
                    f"Invalid rule: {item!r}.", "Must hold a rule id and its enforcers."
                ) from error
            if entry.rule_id in rules:
                raise SEEnforcementRegistryInvalidRules(
                    f"Duplicate rule id: {entry.rule_id!r}.", "List each rule once."
                )
            rules[entry.rule_id] = entry
        return list(rules.values())

    @field_serializer("rules")
    def serialize_rules(self, rules: List[RuleEnforcement]) -> Dict[str, List[Enforcer]]:
        """Write ``rules`` back as the mapping of rule id to enforcers.

        Args:
            rules (List[RuleEnforcement]): The enforcers of each rule.

        Returns:
            Dict[str, List[Enforcer]]: The enforcers of each rule id, in the list's order.
        """
        return {entry.rule_id: entry.enforcers for entry in rules}

    @property
    def rule_ids(self) -> List[str]:
        """Return the rule ids, sorted by prefix then by number.

        Returns:
            List[str]: The rule ids, ``RULE-2`` before ``RULE-10``.
        """
        return sorted(
            (entry.rule_id for entry in self.rules),
            key=lambda rule_id: (rule_id.rsplit("-", 1)[0], int(rule_id.rsplit("-", 1)[1])),
        )

    def enforcers(self, rule_id: str) -> List[Enforcer]:
        """Return the enforcers of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            List[Enforcer]: The rule's list, empty when the rule is absent.
        """
        return next((list(entry.enforcers) for entry in self.rules if entry.rule_id == rule_id), [])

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
        return self._with_rule(rule_id, current)

    def without_path(self, rule_id: str, path: str) -> EnforcementRegistry:
        """Return a copy without the enforcers of one rule that have a path.

        Args:
            rule_id (str): The rule's id.
            path (str): The path to remove, backslashes being read as slashes.

        Returns:
            EnforcementRegistry: A copy where the rule keeps an empty list when none is left.
        """
        wanted = path.strip().replace("\\", "/")
        if all(entry.rule_id != rule_id for entry in self.rules):
            return EnforcementRegistry(rules=self.rules)
        return self._with_rule(rule_id, [item for item in self.enforcers(rule_id) if item.path != wanted])

    def without_rule(self, rule_id: str) -> EnforcementRegistry:
        """Return a copy without one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            EnforcementRegistry: A copy without the rule ``rule_id``, an equal copy when it is absent.
        """
        return EnforcementRegistry(rules=[entry for entry in self.rules if entry.rule_id != rule_id])
