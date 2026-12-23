from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.module.adoption.screen.exception import SEScreenInventoryUnwritableError


class ScreenInventoryFile:
    """The inventory of the screens of a project, read and written by this class only.

    Attributes:
        NAME (ClassVar[str]): The name of the inventory file.
        INDENT_SPACES (ClassVar[int]): The spaces of one level of the JSON.
        file (Path): The inventory file.
        files (TextFile): The reader and writer of the text.
        logger (Logger): The logger of the file.

    Notes:
        - **The same inventory gives the same bytes**, and a file that holds them is not touched (REQ-T01-03).
    """

    NAME: ClassVar[str] = "screen-inventory.json"
    INDENT_SPACES: ClassVar[int] = 2

    def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None:
        """Create the inventory file, without reading it.

        Args:
            root (Path): The root of the project.
            folder (str): The retro-specs folder, relative to the root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.files = TextFile()
        self.file = root / folder / self.NAME

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Give the inventory file.

        Returns:
            Path: The file, ``NAME`` below the retro-specs folder.
        """
        return self.file

    def read(self) -> Optional[ScreenInventory]:
        """Read the inventory.

        Returns:
            Optional[ScreenInventory]: The inventory, ``None`` when the file does not exist.

        Raises:
            SEScreenInventoryUnwritableError: If the file cannot be read or parsed.
        """
        if not self.path.exists():
            self.logger.debug("%s does not exist.", self.path)
            return None
        try:
            inventory = ScreenInventory.model_validate(json.loads(self.files.read(self.path)))
        except (SETextFileUnreadable, SEInvalidModelException, ValueError) as error:
            self.logger.error("Cannot read %s: %s.", self.path, type(error).__name__)
            raise SEScreenInventoryUnwritableError(
                f"Cannot read the screen inventory {self.path.as_posix()}.",
                "Repair it or remove it, then run the command again.",
            ) from error
        self.logger.info("Read %d screens from %s.", len(inventory.screens), self.path)
        return inventory

    def write(self, inventory: ScreenInventory) -> bool:
        """Write the inventory in its stable order, creating the folder when needed.

        Args:
            inventory (ScreenInventory): The inventory.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held the content.

        Raises:
            SEScreenInventoryUnwritableError: If the file cannot be written.
        """
        data = inventory.ordered().model_dump(mode="json", by_alias=True)
        text = json.dumps(data, indent=self.INDENT_SPACES, sort_keys=True, ensure_ascii=False) + "\n"
        try:
            written = self.files.replace_text(self.path, text)
        except (SETextFileUnwritable, OSError) as error:
            self.logger.error("Cannot write %s: %s.", self.path, type(error).__name__)
            raise SEScreenInventoryUnwritableError(
                f"Cannot write the screen inventory {self.path.as_posix()}.",
                "Check that its folder can be created and written, then run the command again.",
            ) from error
        self.logger.info("Saved the inventory to %s (written: %s).", self.path, written)
        return written
