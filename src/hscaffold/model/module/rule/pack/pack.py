from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.pack.exception import (
    SERulePackInvalidName,
    SERulePackInvalidOff,
    SERulePackInvalidRules,
    SERulePackInvalidSignature,
    SERulePackInvalidSource,
    SERulePackInvalidVersion,
    SERulePackRuleOnAndOff,
)
from hscaffold.model.module.rule.pack.off.off import RuleOff


class RulePack(BaseModel):
    """One rule pack a project uses, as written in ``harness.yaml``.

    Attributes:
        REGISTRY (ClassVar[str]): The source of a language pack.
        NAME_PATTERN (ClassVar[str]): The pattern a name matches, kebab-case.
        name (str): The pack's name.
        version (str): The pack's version.
        source (str): A Git address, a path or ``registry``.
        signature (Optional[str]): The pack's signature, if any.
        rules (List[str]): The rules that are on, unique, in order.
        off (List[RuleOff]): The rules that are off, each once, with its reason.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    REGISTRY: ClassVar[str] = "registry"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    name: str = Field(description="The pack's name, in kebab-case.")
    version: str = Field(description="The pack's version.")
    source: str = Field(description="A Git address, a path or registry.")
    signature: Optional[str] = Field(default=None, description="The pack's signature, if any.")
    rules: List[str] = Field(default_factory=list, description="The ids of the rules that are on.")
    off: List[RuleOff] = Field(default_factory=list, description="The rules that are off, each once.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SERulePackInvalidName: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.fullmatch(cls.NAME_PATTERN, text) is None:
            raise SERulePackInvalidName(f"Invalid name: {value!r}.", f"Must match {cls.NAME_PATTERN}.")
        return text

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is a non-blank string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SERulePackInvalidVersion: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERulePackInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-blank string.")
        return value.strip()

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is one non-blank line.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SERulePackInvalidSource: If the value is no string, is blank or holds several lines.
        """
        if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) != 1:
            raise SERulePackInvalidSource(f"Invalid source: {value!r}.", "Must be one non-blank line.")
        return value.strip()

    @field_validator("signature", mode="before")
    def validate_signature(cls, value: JsonValue) -> Optional[str]:
        """Check that ``signature`` is a non-blank string, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped signature, or ``None``.

        Raises:
            SERulePackInvalidSignature: If the value is no string or is blank.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERulePackInvalidSignature(f"Invalid signature: {value!r}.", "Must be a non-blank string.")
        return value.strip()

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> List[str]:
        """Check that ``rules`` are unique rule ids or names, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The rules, in order.

        Raises:
            SERulePackInvalidRules: If the value is no list, an item does not match or an item repeats.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERulePackInvalidRules(f"Invalid rules: {value!r}.", "Must be a list of rules.")
        rules: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if re.fullmatch(RuleOff.RULE_PATTERN, text) is None:
                raise SERulePackInvalidRules(f"Invalid rule: {item!r}.", f"Must match {RuleOff.RULE_PATTERN}.")
            if text in rules:
                raise SERulePackInvalidRules(f"Invalid rule: {item!r}.", "Must appear once.")
            rules.append(text)
        return rules

    @field_validator("off", mode="before")
    def validate_off(cls, value: JsonValue) -> List[RuleOff]:
        """Check that ``off`` lists each rule once, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleOff]: The rules turned off.

        Raises:
            SERulePackInvalidOff: If the value is no list, an item is no rule off or a rule repeats.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERulePackInvalidOff(f"Invalid off: {value!r}.", "Must be a list of rules with a reason.")
        items: List[RuleOff] = []
        for item in value:
            try:
                items.append(item if isinstance(item, RuleOff) else RuleOff.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERulePackInvalidOff(f"Invalid off: {item!r}.", "Must hold a rule and a reason.") from error
        names = [item.rule for item in items]
        if len(set(names)) != len(names):
            raise SERulePackInvalidOff(f"Invalid off: {names!r}.", "Must list each rule once.")
        return items

    @model_validator(mode="after")
    def validate_on_and_off(self) -> RulePack:  # noqa: N804
        """Check that no rule is both on and off.

        Returns:
            RulePack: This pack.

        Raises:
            SERulePackRuleOnAndOff: If a rule is in ``rules`` and in ``off``.
        """
        both = sorted(set(self.rules) & {item.rule for item in self.off})
        if both:
            raise SERulePackRuleOnAndOff(f"The rules {both!r} are both on and off.", "Keep each in one list.")
        return self

    @property
    def is_language(self) -> bool:
        """Return whether this pack is a language pack.

        Returns:
            bool: ``True`` when the source is ``registry``.
        """
        return self.source == self.REGISTRY

    def reason_of(self, rule: str) -> Optional[str]:
        """Return the reason a rule is off.

        Args:
            rule (str): The rule id or name.

        Returns:
            Optional[str]: The reason, or ``None`` when the rule is not off.
        """
        return next((item.reason for item in self.off if item.rule == rule), None)

    def to_data(self) -> Dict[str, JsonValue]:
        """Return the mapping written in ``harness.yaml``.

        Returns:
            Dict[str, JsonValue]: The fields in order, without ``signature`` when it is ``None``.
        """
        data: Dict[str, JsonValue] = {"name": self.name, "version": self.version, "source": self.source}
        if self.signature is not None:
            data["signature"] = self.signature
        data["rules"] = list(self.rules)
        data["off"] = [{"rule": item.rule, "reason": item.reason} for item in self.off]
        return data
