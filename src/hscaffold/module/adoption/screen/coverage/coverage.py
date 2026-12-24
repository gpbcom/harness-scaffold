from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.screen.owner.owner import OwnerScreens
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile


class ScreenCoverage:
    """The screen rows of the coverage files (E-F4-03), each proposed until a person confirms it (BR-F10-05).

    Attributes:
        PROPOSED (ClassVar[str]): The text that ends the name of a proposed screen.
        root (Path): The root of the project.
        folder (str): The retro-specs folder, relative to the root.
        logger (Logger): The logger of the rows.
    """

    PROPOSED: ClassVar[str] = " (Proposed)"

    def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None:
        """Create the writer of the screen rows.

        Args:
            root (Path): The root of the project.
            folder (str): The retro-specs folder, relative to the root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _owner(self, name: str, interfaces: Sequence[InterfaceConfig]) -> str:
        """Give the owner of the screens of one interface.

        Args:
            name (str): The name of the interface.
            interfaces (Sequence[InterfaceConfig]): The configured interfaces.

        Returns:
            str: The ``screens-owner`` of the interface, else its name when a row may be owned by it, else
                ``unowned``.
        """
        owner = next((item.screens_owner for item in interfaces if item.name == name), None) or name
        if re.match(SpecInventoryItem.OWNER_PATTERN, owner):
            return owner
        self.logger.debug("The interface %s names no owner of a coverage file.", name)
        return SpecInventoryItem.UNOWNED

    ############################
    # Publicly Exposed Methods #
    ############################

    def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> List[OwnerScreens]:
        """Give the coverage item of each screen found from a route, by owner.

        Args:
            inventory (ScreenInventory): The screens found.
            interfaces (Sequence[InterfaceConfig]): The configured interfaces.

        Returns:
            List[OwnerScreens]: The items of each owner, sorted by owner, then by file, line and name.
        """
        items: Dict[str, List[SpecInventoryItem]] = {}
        for screen in inventory.from_routes():
            owner = self._owner(screen.interface, interfaces)
            items.setdefault(owner, []).append(
                SpecInventoryItem.model_validate(
                    {
                        "kind": CodeItemKind.SCREEN,
                        "name": screen.route + self.PROPOSED,
                        "file": screen.file,
                        "line": screen.line,
                        "owner": owner,
                        "pack": screen.pack,
                    }
                )
            )
        screens = [
            OwnerScreens(owner=owner, items=sorted(owned, key=lambda item: (item.file, item.line, item.name)))
            for owner, owned in sorted(items.items())
        ]
        self.logger.debug("Built screen items for %d owners.", len(screens))
        return screens

    def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int:
        """Add the screen rows each coverage file lacks.

        Args:
            inventory (ScreenInventory): The screens found.
            interfaces (Sequence[InterfaceConfig]): The configured interfaces.

        Returns:
            int: The number of rows added.
        """
        added = 0
        for screens in self.items(inventory, interfaces):
            added += SpecCoverageFile(self.root, self.folder, screens.owner).write(screens.items, [CodeItemKind.SCREEN])
        self.logger.info("Added %d screen rows to the coverage files.", added)
        return added
