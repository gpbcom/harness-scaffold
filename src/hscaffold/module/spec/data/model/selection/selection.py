from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.module.spec.data.model.check.check import DataModelCheck


class DataModelSelection:
    """The choice of the data model check for the entity pages a change touches.

    Attributes:
        PAGE_PATTERN (ClassVar[str]): The pattern of the path of an entity page.
        logger (Logger): The logger of the selection.
    """

    PAGE_PATTERN: ClassVar[str] = r"(^|/)data/e-[^/]+\.md$"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def pages(self, changed: Sequence[str], folder: str) -> List[str]:
        """Pick the changed entity pages below the specifications folder.

        Args:
            changed (Sequence[str]): The changed paths.
            folder (str): The specifications folder, as a path of the changed paths.

        Returns:
            List[str]: The paths of the entity pages relative to the folder, sorted and distinct.
        """
        prefix = folder.rstrip("/") + "/"
        found = {
            path[len(prefix) :]
            for path in changed
            if path.startswith(prefix) and re.search(self.PAGE_PATTERN, path[len(prefix) :])
        }
        self.logger.debug("Picked %d changed entity pages.", len(found))
        return sorted(found)

    def check(
        self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None
    ) -> Optional[DataModelCheck]:
        """Choose the data model check for a change.

        Args:
            root (Path): The folder of the project.
            changed (Sequence[str]): The changed paths.
            folder (str): The specifications folder, as a path of the changed paths.
            packs (Optional[Sequence[LanguagePack]]): The packs that read the code, those of the configuration by
                default.

        Returns:
            Optional[DataModelCheck]: The check limited to the changed entity pages, ``None`` when none changed.
        """
        pages = self.pages(changed, folder)
        if not pages:
            self.logger.debug("No entity page changed, so no data model check.")
            return None
        self.logger.info("The data model check covers %d entity pages.", len(pages))
        return DataModelCheck(root, packs, pages)
