from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, NoReturn, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class LayerApplication:
    """The application of an extension's changes to the items of its base.

    Attributes:
        APPEND_SEPARATOR (ClassVar[str]): What separates the text of the base from the appended text.
        logger (Logger): The logger of the application.
    """

    APPEND_SEPARATOR: ClassVar[str] = "\n\n"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the application.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, change: LayerChange, cause: str, action: str) -> NoReturn:
        """Log a change that cannot be applied and raise its error.

        Args:
            change (LayerChange): The change refused.
            cause (str): What is wrong, one sentence.
            action (str): What to do, one sentence.

        Raises:
            SEPackLayerChangeError: Always.
        """
        self.logger.error("Refused the %s of %s: %s", change.operation.value, change.key, cause)
        raise SEPackLayerChangeError(cause, action)

    def _position(self, items: Sequence[PackItem], key: str) -> Optional[int]:
        """Find the place of the item of one key.

        Args:
            items (Sequence[PackItem]): The items searched.
            key (str): The key wanted.

        Returns:
            Optional[int]: The index of the item, or ``None``.
        """
        position = next((index for index, item in enumerate(items) if item.key == key), None)
        self.logger.debug("Looked for the item %s: position %s.", key, position)
        return position

    def _check_control(self, change: LayerChange, policy: LayerPolicy) -> None:
        """Check that a change does not remove or replace a control of the person.

        Args:
            change (LayerChange): A ``remove``, ``off`` or ``replace``.
            policy (LayerPolicy): What the extension may change.

        Raises:
            SEPackLayerControlError: If the key is protected.
        """
        if change.key in policy.protected:
            self.logger.error("Refused the %s of the control %s.", change.operation.value, change.key)
            raise SEPackLayerControlError(
                f"The {change.operation.value} of {change.key!r} removes a control of the person.",
                "Leave that item as the base has it.",
            )
        self.logger.debug("The item %s is no control of the person.", change.key)

    def _add(self, items: List[PackItem], change: LayerChange, origin: str) -> None:
        """Add the item of a change, after the item it names or at the end.

        Args:
            items (List[PackItem]): The items to change in place.
            change (LayerChange): An ``add``.
            origin (str): The name of the extension.

        Raises:
            SEPackLayerChangeError: If the key is already held, or ``after`` is not.
        """
        if self._position(items, change.key) is not None:
            self._refuse(change, f"The base already holds {change.key!r}.", "Change or replace it instead.")
        place = len(items)
        if change.after is not None:
            previous = self._position(items, change.after)
            if previous is None:
                self._refuse(change, f"The base lacks {change.after!r}.", "Name a key of the base in after.")
            place = previous + 1
        items.insert(place, PackItem(key=change.key, fields=change.fields, origin=origin))
        self.logger.debug("Added the item %s.", change.key)

    def _changed(self, item: PackItem, change: LayerChange, policy: LayerPolicy) -> Dict[str, JsonValue]:
        """Build the fields of an item after a ``change``.

        Args:
            item (PackItem): The item changed.
            change (LayerChange): A ``change``.
            policy (LayerPolicy): What the extension may change.

        Returns:
            Dict[str, JsonValue]: The fields of the item, updated.

        Raises:
            SEPackLayerChangeError: If a field is outside the settings of the policy.
        """
        written = change.serialize_fields(change.fields)
        for name in written:
            if policy.settings and name not in policy.settings:
                self._refuse(change, f"The setting {name!r} cannot be changed.", "Remove it from the change.")
        self.logger.debug("Changed the settings of %s: %s.", change.key, ", ".join(written))
        return {**item.serialize_fields(item.fields), **written}

    def _appended(self, item: PackItem, change: LayerChange, policy: LayerPolicy) -> Dict[str, JsonValue]:
        """Build the fields of an item after an ``append``.

        Args:
            item (PackItem): The item appended to.
            change (LayerChange): An ``append``.
            policy (LayerPolicy): What the extension may change.

        Returns:
            Dict[str, JsonValue]: The fields of the item, with the texts appended.

        Raises:
            SEPackLayerChangeError: If a field is not appendable, or either side is no text.
        """
        fields = item.serialize_fields(item.fields)
        written = change.serialize_fields(change.fields)
        for name, addition in written.items():
            text = fields.get(name)
            if name not in policy.appendable:
                self._refuse(change, f"Text cannot be appended to {name!r}.", "Remove it from the change.")
            if not isinstance(text, str) or not isinstance(addition, str):
                self._refuse(change, f"The setting {name!r} is no text on both sides.", "Change it instead.")
            fields[name] = f"{text}{self.APPEND_SEPARATOR}{addition}"
        self.logger.debug("Appended to the settings of %s: %s.", change.key, ", ".join(written))
        return fields

    def _apply_change(self, items: List[PackItem], change: LayerChange, origin: str, policy: LayerPolicy) -> None:
        """Apply one change to the items.

        Args:
            items (List[PackItem]): The items to change in place.
            change (LayerChange): The change.
            origin (str): The name of the extension.
            policy (LayerPolicy): What the extension may change.

        Raises:
            SEPackLayerChangeError: If the change is not allowed or does not apply.
            SEPackLayerControlError: If the change removes or replaces a control of the person.
        """
        if not policy.allows(change.operation):
            self._refuse(
                change, f"The operation {change.operation.value!r} is not allowed.", "Use an allowed operation."
            )
        if change.operation is LayerOperation.ADD:
            self._add(items, change, origin)
            return
        position = self._position(items, change.key)
        if position is None:
            self._refuse(change, f"The base lacks {change.key!r}.", "Name a key of the base.")
        match change.operation:
            case LayerOperation.REMOVE | LayerOperation.OFF:
                self._check_control(change, policy)
                del items[position]
            case LayerOperation.REPLACE:
                self._check_control(change, policy)
                items[position] = PackItem(key=change.key, fields=change.fields, origin=origin)
            case LayerOperation.CHANGE:
                fields = self._changed(items[position], change, policy)
                items[position] = PackItem.model_validate({"key": change.key, "fields": fields, "origin": origin})
            case LayerOperation.APPEND:
                fields = self._appended(items[position], change, policy)
                items[position] = PackItem.model_validate({"key": change.key, "fields": fields, "origin": origin})
        self.logger.debug("Applied the %s of %s.", change.operation.value, change.key)

    ############################
    # Publicly Exposed Methods #
    ############################

    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]:
        """Apply the changes of an extension, in order, to a copy of its base.

        Args:
            base (Sequence[PackItem]): The items of the base, left as they are.
            extension (PackExtension): The extension.
            policy (LayerPolicy): What the extension may change.

        Returns:
            List[PackItem]: The items, those added or touched having the extension as origin.

        Raises:
            SEPackLayerChangeError: If a change is not allowed or does not apply.
            SEPackLayerControlError: If a change removes or replaces a control of the person.
        """
        items = list(base)
        for change in extension.changes:
            self._apply_change(items, change, extension.name, policy)
        self.logger.debug("Applied %d changes of pack %s.", len(extension.changes), extension.name)
        return items
