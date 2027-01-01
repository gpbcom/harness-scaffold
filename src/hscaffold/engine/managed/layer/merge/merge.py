from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.layer.application.application import LayerApplication
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation, OverlapChoice
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class ThreeWayPackMerge:
    """The merge of the base an extension was made against, the extension and a newer base.

    Attributes:
        application (LayerApplication): What applies the changes to the newer base.
        logger (Logger): The logger of the merge.
    """

    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            application (Optional[LayerApplication]): What applies the changes, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.application = application if application else LayerApplication()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _field_overlaps(
        self, change: LayerChange, ancestor: Optional[PackItem], offered: Optional[PackItem]
    ) -> List[PackOverlap]:
        """Find the fields a ``change`` or an ``append`` shares with the newer base.

        Args:
            change (LayerChange): The change.
            ancestor (Optional[PackItem]): The item of the base the extension was made against.
            offered (Optional[PackItem]): The item of the newer base.

        Returns:
            List[PackOverlap]: One overlap for each field the newer base changed, or whose item it dropped.
        """
        before: Dict[str, JsonValue] = ancestor.serialize_fields(ancestor.fields) if ancestor else {}
        after: Dict[str, JsonValue] = offered.serialize_fields(offered.fields) if offered else {}
        overlaps = [
            PackOverlap(key=change.key, setting=name, base=before.get(name), extension=value, offered=after.get(name))
            for name, value in change.serialize_fields(change.fields).items()
            if offered is None or (name in before, before.get(name)) != (name in after, after.get(name))
        ]
        self.logger.debug("Found %d overlapping settings of %s.", len(overlaps), change.key)
        return overlaps

    def _whole_overlap(
        self, change: LayerChange, ancestor: Optional[PackItem], offered: Optional[PackItem]
    ) -> PackOverlap:
        """Build the overlap on a whole item.

        Args:
            change (LayerChange): The change.
            ancestor (Optional[PackItem]): The item of the base the extension was made against.
            offered (Optional[PackItem]): The item of the newer base.

        Returns:
            PackOverlap: The overlap, with the fields of the three sides.
        """
        self.logger.debug("The whole item %s overlaps.", change.key)
        return PackOverlap(
            key=change.key,
            setting=PackOverlap.WHOLE,
            base=ancestor.serialize_fields(ancestor.fields) if ancestor else None,
            extension=change.serialize_fields(change.fields) or None,
            offered=offered.serialize_fields(offered.fields) if offered else None,
        )

    def _overlaps(
        self,
        change: LayerChange,
        ancestor: Dict[str, PackItem],
        offered: Dict[str, PackItem],
        items: Sequence[PackItem],
    ) -> List[PackOverlap]:
        """Find what one change shares with the changes of the newer base.

        Args:
            change (LayerChange): The change.
            ancestor (Dict[str, PackItem]): The items of the base the extension was made against, by key.
            offered (Dict[str, PackItem]): The items of the newer base, by key.
            items (Sequence[PackItem]): The merged items before this change.

        Returns:
            List[PackOverlap]: The overlaps of the change.
        """
        before = ancestor.get(change.key)
        after = offered.get(change.key)
        overlaps: List[PackOverlap] = []
        match change.operation:
            case LayerOperation.CHANGE | LayerOperation.APPEND:
                overlaps = self._field_overlaps(change, before, after)
            case LayerOperation.REPLACE | LayerOperation.REMOVE | LayerOperation.OFF:
                if (
                    before is None
                    or after is None
                    or before.serialize_fields(before.fields) != after.serialize_fields(after.fields)
                ):
                    overlaps = [self._whole_overlap(change, before, after)]
            case LayerOperation.ADD:
                lacks_after = change.after is not None and all(item.key != change.after for item in items)
                if after is not None or lacks_after:
                    overlaps = [self._whole_overlap(change, before, after)]
        self.logger.debug("The %s of %s has %d overlaps.", change.operation.value, change.key, len(overlaps))
        return overlaps

    def _applicable(
        self, change: LayerChange, ancestor: Dict[str, PackItem], items: Sequence[PackItem], policy: LayerPolicy
    ) -> Optional[LayerChange]:
        """Keep what of one change still applies to the newer base.

        Args:
            change (LayerChange): The change.
            ancestor (Dict[str, PackItem]): The items of the base the extension was made against, by key.
            items (Sequence[PackItem]): The merged items before this change.
            policy (LayerPolicy): What the extension may change.

        Returns:
            Optional[LayerChange]: The change to apply, or ``None`` when it no longer applies.

        Notes:
            - An ``add`` of a key the newer base now holds becomes a ``replace``, where the policy lets the item be
              replaced, and is left out otherwise.
            - An ``append`` loses the fields that were texts in the old base and are none in the newer one.
        """
        current = {item.key: item for item in items}
        if change.operation is LayerOperation.ADD and change.key in current and policy.allows(change.operation):
            gone = not policy.allows(LayerOperation.REPLACE) or change.key in policy.protected
            change = LayerChange(operation=LayerOperation.REPLACE, key=change.key, fields=change.fields)
        elif change.operation is LayerOperation.ADD:
            gone = change.after is not None and change.after not in current
        else:
            gone = change.key not in current
        if not gone and change.operation is LayerOperation.APPEND:
            old = ancestor.get(change.key)
            before = old.serialize_fields(old.fields) if old else {}
            held = current[change.key].serialize_fields(current[change.key].fields)
            fields = [
                entry
                for entry in change.fields
                if not isinstance(before.get(entry.key), str) or isinstance(held.get(entry.key), str)
            ]
            gone = not fields
            change = change.model_copy(update={"fields": fields})
        self.logger.debug("The %s of %s still applies: %s.", change.operation.value, change.key, not gone)
        return None if gone else change

    def _lost(self, change: LayerChange, overlap: PackOverlap, items: Dict[str, PackItem]) -> bool:
        """Tell whether what a change writes on one overlap no longer applies to the newer base.

        Args:
            change (LayerChange): The change of the overlap.
            overlap (PackOverlap): The overlap.
            items (Dict[str, PackItem]): The merged items, by key.

        Returns:
            bool: ``True`` when the merged items left it out, or the newer base already holds what an ``add`` writes.
        """
        item = items.get(change.key)
        match change.operation:
            case LayerOperation.ADD:
                written = change.serialize_fields(change.fields)
                lost = item is None or item.serialize_fields(item.fields) != written or overlap.offered == written
            case LayerOperation.APPEND:
                lost = item is None or not isinstance(item.serialize_fields(item.fields).get(overlap.setting), str)
            case LayerOperation.CHANGE | LayerOperation.REPLACE | LayerOperation.REMOVE | LayerOperation.OFF:
                lost = item is None and overlap.offered is None
        self.logger.debug("The %s of %s is lost: %s.", change.operation.value, change.key, lost)
        return lost

    def _replacing(self, extension: PackExtension, overlap: PackOverlap) -> PackExtension:
        """Turn the ``add`` of a key the newer base now holds into a ``replace``.

        Args:
            extension (PackExtension): The extension.
            overlap (PackOverlap): The overlap on that key.

        Returns:
            PackExtension: The copy, equal to the extension when the newer base lacks the key or no ``add`` has it.
        """
        changes = [
            LayerChange(operation=LayerOperation.REPLACE, key=change.key, fields=change.fields)
            if change.key == overlap.key and change.operation is LayerOperation.ADD and overlap.offered is not None
            else change
            for change in extension.changes
        ]
        self.logger.debug("Kept the extension on %s.", overlap.key)
        return extension.model_copy(update={"changes": changes})

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(
        self,
        ancestor: Sequence[PackItem],
        extension: PackExtension,
        offered: Sequence[PackItem],
        policy: LayerPolicy,
    ) -> PackMerge:
        """Merge an extension into a newer base, keeping the extension's side of every overlap.

        Args:
            ancestor (Sequence[PackItem]): The items of the base the extension was made against.
            extension (PackExtension): The extension.
            offered (Sequence[PackItem]): The items of the newer base.
            policy (LayerPolicy): What the extension may change.

        Returns:
            PackMerge: The merged items and the overlaps, in the order of the changes.

        Raises:
            SEPackLayerChangeError: If a change that still applies is not allowed.
            SEPackLayerControlError: If a change removes or replaces a control of the person.
        """
        old = {item.key: item for item in ancestor}
        new = {item.key: item for item in offered}
        items = list(offered)
        overlaps: List[PackOverlap] = []
        for change in extension.changes:
            overlaps.extend(self._overlaps(change, old, new, items))
            applicable = self._applicable(change, old, items, policy)
            if applicable is None:
                continue
            single = extension.model_copy(update={"changes": [applicable]})
            items = self.application.apply(items, single, policy)
        self.logger.info("Merged pack %s with its newer base: %d overlaps.", extension.name, len(overlaps))
        return PackMerge(items=items, overlaps=overlaps)

    def settle(
        self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str
    ) -> PackExtension:
        """Build the extension to write after the person's answers.

        Args:
            merge (PackMerge): The merge the person answered.
            extension (PackExtension): The extension merged.
            choices (Sequence[OverlapChoice]): One choice for each overlap, in order.
            version (str): The version of the newer base.

        Returns:
            PackExtension: The extension without what the person took from the base, on the newer version.

        Raises:
            SEPackLayerChangeError: If there is not one choice for each overlap.

        Notes:
            - The settled extension resolves on the newer base to the merged items: what no longer applies to it is
              left out whatever the choice, and a kept ``add`` of a key it now holds becomes a ``replace``.
        """
        if len(choices) != len(merge.overlaps):
            self.logger.error("Got %d choices for %d overlaps.", len(choices), len(merge.overlaps))
            raise SEPackLayerChangeError(
                f"Got {len(choices)} choices for {len(merge.overlaps)} overlaps.",
                "Give one choice for each overlap, in order.",
            )
        changes = {change.key: change for change in extension.changes}
        items = {item.key: item for item in merge.items}
        settled = extension
        for overlap, choice in zip(merge.overlaps, choices, strict=True):
            setting = None if overlap.setting == PackOverlap.WHOLE else overlap.setting
            if self._lost(changes[overlap.key], overlap, items):
                self.logger.warning("The extension on %s no longer applies, so it is left out.", overlap.key)
                settled = settled.without(overlap.key, setting)
                continue
            match choice:
                case OverlapChoice.KEEP_EXTENSION:
                    settled = self._replacing(settled, overlap)
                case OverlapChoice.TAKE_BASE:
                    settled = settled.without(overlap.key, setting)
                    self.logger.debug("Took the base on %s.", overlap.key)
        self.logger.info("Settled pack %s on version %s of its base.", extension.name, version)
        return settled.with_base(version)
