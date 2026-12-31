"""The layering of one kind of pack on its base, written once for every kind (REQ-T06-26)."""

from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Generic, List, Optional, Sequence, TypeVar

# First-party imports
from hscaffold.engine.managed.layer.application.application import LayerApplication
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError
from hscaffold.engine.managed.layer.merge.merge import ThreeWayPackMerge
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy

PackT = TypeVar("PackT")


class PackLayering(ABC, Generic[PackT]):
    """The layering of one kind of pack: its extensions applied on its base, or merged with a newer one.

    Attributes:
        application (LayerApplication): What applies the changes of an extension.
        merger (ThreeWayPackMerge): What merges an extension with a newer base.
        logger (Logger): The logger of the layering.

    Notes:
        - A kind of pack says what its items are, what an extension may change and how the items become a pack.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the layering.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.application = LayerApplication()
        self.merger = ThreeWayPackMerge()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def items(self, pack: PackT, origin: str) -> List[PackItem]:
        """Split a pack into its keyed items.

        Args:
            pack (PackT): The pack.
            origin (str): The name of the pack.

        Returns:
            List[PackItem]: The items, in the order of the pack.
        """

    @abstractmethod
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy:
        """Say what an extension of these items may change.

        Args:
            base (Sequence[PackItem]): The items the extension applies to.

        Returns:
            LayerPolicy: The operations, settings and controls of the kind of pack.
        """

    @abstractmethod
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT:
        """Build the resolved pack of an extension from its items.

        Args:
            extension (PackExtension): The extension that names the pack.
            items (Sequence[PackItem]): The resolved items.

        Returns:
            PackT: The pack, validated whole.

        Raises:
            SEPackLayerChangeError: If the items make no valid pack.
            SEPackLayerControlError: If the items remove a control of the person.
        """

    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]:
        """Apply each extension in order, from the deepest up.

        Args:
            base (Sequence[PackItem]): The items of the base, left as they are.
            extensions (Sequence[PackExtension]): The extensions, the deepest first.

        Returns:
            List[PackItem]: The items, each with the name of the pack that set it as origin.

        Raises:
            SEPackLayerChangeError: If a change is not allowed or does not apply.
            SEPackLayerControlError: If a change removes or replaces a control of the person.
        """
        items = list(base)
        for extension in extensions:
            items = self.application.apply(items, extension, self.policy(items))
        self.logger.debug("Layered %d extensions on %d items.", len(extensions), len(base))
        return items

    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT:
        """Resolve the pack that a chain of extensions makes of its base.

        Args:
            base (PackT): The pack at the bottom of the chain.
            origin (str): The name of the base.
            extensions (Sequence[PackExtension]): The extensions, the deepest first.

        Returns:
            PackT: The pack of the last extension.

        Raises:
            SEPackLayerChangeError: If there is no extension, a change does not apply or the pack is not valid.
            SEPackLayerControlError: If a change removes a control of the person.
        """
        if not extensions:
            self.logger.error("Got no extension to apply on pack %s.", origin)
            raise SEPackLayerChangeError(f"No extension applies on {origin!r}.", "Give at least one extension.")
        resolved = self.pack(extensions[-1], self.layered(self.items(base, origin), extensions))
        self.logger.info("Resolved pack %s on its base %s.", extensions[-1].name, origin)
        return resolved

    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge:
        """Merge an extension with a newer base.

        Args:
            ancestor (PackT): The base the extension was made against.
            extension (PackExtension): The extension.
            offered (PackT): The newer base.
            origin (str): The name of the base.

        Returns:
            PackMerge: The merged items and the overlaps, under the policy of the newer base.

        Raises:
            SEPackLayerChangeError: If a change that still applies is not allowed.
            SEPackLayerControlError: If a change removes or replaces a control of the person.
        """
        items = self.items(offered, origin)
        merge = self.merger.merge(self.items(ancestor, origin), extension, items, self.policy(items))
        self.logger.debug("Merged pack %s on its base %s.", extension.name, origin)
        return merge
