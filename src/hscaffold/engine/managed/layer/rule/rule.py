"""The layering of rule packs, whose items are the rules by their ID (REQ-T06-26)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy
from hscaffold.model.module.rule.pack.off.off import RuleOff
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule


class RulePackLayering(PackLayering[List[RulePackRule]]):
    """The layering of rule packs: the items are the rules, by ID.

    Attributes:
        OPERATIONS (ClassVar[Tuple[LayerOperation, ...]]): The operations an extension may use.
        logger (Logger): The logger of the layering.

    Notes:
        - A rule is added, replaced whole or turned off with its reason: no field of it is changed alone.
        - A rule pack holds no control of the person, so no rule is protected.
    """

    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (
        LayerOperation.ADD,
        LayerOperation.REPLACE,
        LayerOperation.OFF,
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the layering of rule packs.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rule(self, item: PackItem) -> RulePackRule:
        """Build the rule of one item.

        Args:
            item (PackItem): The item.

        Returns:
            RulePackRule: The rule, validated.

        Raises:
            SEPackLayerChangeError: If the fields make no valid rule, or its ID is not the item's key.
        """
        try:
            rule = RulePackRule.model_validate(item.serialize_fields(item.fields))
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Refused the rule %s: %s.", item.key, type(error).__name__)
            raise SEPackLayerChangeError(
                f"The item {item.key!r} is no valid rule.",
                "Give the whole rule: its entry, its page and its definition.",
            ) from error
        if rule.id != item.key:
            self.logger.error("Refused the rule %s: its ID is %s.", item.key, rule.id)
            raise SEPackLayerChangeError(
                f"The rule of the key {item.key!r} has the ID {rule.id!r}.",
                "Give the rule the ID its change names.",
            )
        self.logger.debug("Built the rule %s.", rule.id)
        return rule

    ############################
    # Publicly Exposed Methods #
    ############################

    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]:
        """Split a rule pack into its rules.

        Args:
            pack (List[RulePackRule]): The rules of the pack.
            origin (str): The name of the pack.

        Returns:
            List[PackItem]: One item for each rule, keyed by its ID, in the order of the pack.
        """
        items = [
            PackItem.model_validate(
                {"key": rule.id, "fields": rule.model_dump(mode="json", by_alias=True), "origin": origin}
            )
            for rule in pack
        ]
        self.logger.debug("Split pack %s into %d rules.", origin, len(items))
        return items

    def policy(self, base: Sequence[PackItem]) -> LayerPolicy:
        """Say what an extension of these rules may change.

        Args:
            base (Sequence[PackItem]): The rules the extension applies to.

        Returns:
            LayerPolicy: The operations of a rule pack, with no setting and no protected rule.
        """
        return LayerPolicy(operations=list(self.OPERATIONS))

    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]:
        """Build the resolved rules of an extension from its items.

        Args:
            extension (PackExtension): The extension that names the pack.
            items (Sequence[PackItem]): The resolved rules.

        Returns:
            List[RulePackRule]: The rules, each validated, in order.

        Raises:
            SEPackLayerChangeError: If an item makes no valid rule, or a rule's ID is not its item's key.
        """
        rules = [self._rule(item) for item in items]
        self.logger.debug("Built pack %s of %d rules.", extension.name, len(rules))
        return rules

    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]:
        """List the rules the extensions turn off, each with its reason.

        Args:
            extensions (Sequence[PackExtension]): The extensions, the deepest first.

        Returns:
            List[RuleOff]: One for each ``off`` change, in order.
        """
        turned_off = [
            RuleOff.model_validate({"rule": change.key, "reason": change.reason})
            for extension in extensions
            for change in extension.changes
            if change.operation is LayerOperation.OFF
        ]
        self.logger.debug("Listed %d rules turned off.", len(turned_off))
        return turned_off
