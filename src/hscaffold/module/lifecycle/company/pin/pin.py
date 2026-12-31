from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class CompanyPins:
    """The packs a company configuration pins, installed where the project pins none of the same name.

    Attributes:
        root (Path): The project root.
        source (PackSource): What previews and installs the packs.
        locks (PackLockFile): The reader of the company's lock.
        logger (Logger): Logger instance.

    Notes:
        - **A pin of the project is never replaced.**
        - **A pack whose content differs from the hash of the company's lock is refused.**
        - **No URL is logged.**
    """

    def __init__(
        self,
        root: Path,
        source: Optional[PackSource] = None,
        locks: Optional[PackLockFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the company pins of a project, reading nothing.

        Args:
            root (Path): The project root.
            source (Optional[PackSource]): What previews and installs, a new one on the root when ``None``.
            locks (Optional[PackLockFile]): The reader of the company's lock, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.source = source if source else PackSource(root)
        self.locks = locks if locks else PackLockFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _base_first(self, pins: List[PackPin]) -> List[PackPin]:
        """Order pins so that a base is installed before the packs that extend it.

        Args:
            pins (List[PackPin]): The pins.

        Returns:
            List[PackPin]: The pins, each after its base when the base is among them.
        """
        waiting = list(pins)
        ordered: List[PackPin] = []
        while waiting:
            names = {(pin.kind, pin.name) for pin in waiting}
            ready = [pin for pin in waiting if pin.base is None or (pin.kind, pin.base.rsplit("@", 1)[0]) not in names]
            ready = ready if ready else list(waiting)
            ordered.extend(ready)
            waiting = [pin for pin in waiting if pin not in ready]
        self.logger.debug("Ordered %d company pins.", len(ordered))
        return ordered

    async def _install_one(self, pin: PackPin) -> PackPin:
        """Fetch one company pin, check its content and install it.

        Args:
            pin (PackPin): The pin of the company's lock.

        Returns:
            PackPin: The pin written to the project's lock.

        Raises:
            SEPackSourceLockError: When the fetched content differs from the hash of the company's lock.
            SEPackSourceError: When the pack cannot be fetched or installed (raised by the source).
        """
        preview = await self.source.preview(pin.kind, pin.source, pin.version)
        if preview.pin.hash != pin.hash:
            self.source.discard(preview)
            self.logger.error("The pack %s differs from the hash of the company lock.", pin.name)
            raise SEPackSourceLockError(
                f"The pack {pin.name} does not match the field hash of the company lock.",
                "Ask the owner of the company configuration to pin the pack again.",
            )
        return self.source.install(preview)

    ############################
    # Publicly Exposed Methods #
    ############################

    def missing(self, company_folder: Path) -> List[PackPin]:
        """List the company's pins that the project's lock does not hold.

        Args:
            company_folder (Path): The folder of the company configuration, with its lock.

        Returns:
            List[PackPin]: The missing pins, never one of a company, ``[]`` when the company has no lock.

        Raises:
            SEPackSourceLockError: When a lock is invalid, or the store does not match the project's lock.
        """
        offered = [pin for pin in self.locks.read(company_folder).packs if pin.kind != PackKind.COMPANY]
        if not offered:
            self.logger.debug("The company pins no pack.")
            return []
        held = {(pin.kind, pin.name) for pin in self.source.pinned()}
        missing = [pin for pin in offered if (pin.kind, pin.name) not in held]
        self.logger.debug("The project lacks %d company pins.", len(missing))
        return missing

    def remove(self, pins: List[PackPin]) -> None:
        """Remove pins that were installed, the last one first.

        Args:
            pins (List[PackPin]): The pins to remove.

        Raises:
            SEPackSourceError: When a pin cannot be removed (raised by the source).
        """
        for pin in reversed(pins):
            self.source.remove(pin.kind, pin.name)
        self.logger.info("Removed %d company pins.", len(pins))

    async def install(self, company_folder: Path) -> List[PackPin]:
        """Install the company's pins that the project lacks.

        Args:
            company_folder (Path): The folder of the company configuration, with its lock.

        Returns:
            List[PackPin]: The installed pins.

        Raises:
            SEPackSourceError: When a pack cannot be fetched, checked or installed.

        Notes:
            - On a failure, the pins installed by this call are removed again.
        """
        installed: List[PackPin] = []
        try:
            for pin in self._base_first(self.missing(company_folder)):
                installed.append(await self._install_one(pin))
        except SEException:
            self.logger.error("A company pin failed, so the %d installed ones are removed.", len(installed))
            self.remove(installed)
            raise
        self.logger.info("Installed %d company pins.", len(installed))
        return installed
