from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem


class SpecInventoryOwner:
    """Find the owner of an item of the code, from the IDs it cites and from the folder of its file.

    Attributes:
        CITED_OWNER (ClassVar[str]): The pattern of an ID that names an owner, such as ``UC-F4-01``.
        ROOT_FOLDER (ClassVar[str]): The folder that holds every file.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        owners (Dict[str, str]): The owner of each code folder, ``specs.owners``.
        logger (Logger): Logger instance.
    """

    CITED_OWNER: ClassVar[str] = r"^[A-Z]+-([FT]\d+)-\d+$"
    ROOT_FOLDER: ClassVar[str] = "."
    PATH_SEPARATOR: ClassVar[str] = "/"

    def __init__(self, owners: Dict[str, str], logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            owners (Dict[str, str]): The owner of each code folder, ``specs.owners``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.owners = owners
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cited(self, citations: List[str]) -> Optional[str]:
        """Find the owner the citations name most, the first cited on a tie.

        Args:
            citations (List[str]): The cited IDs, in order.

        Returns:
            Optional[str]: The owner, or ``None`` when no ID names one.
        """
        counts: Dict[str, int] = {}
        for citation in citations:
            found = re.match(self.CITED_OWNER, citation)
            if found:
                counts[found.group(1)] = counts.get(found.group(1), 0) + 1
        if not counts:
            self.logger.debug("No citation names an owner.")
            return None
        best = max(counts.values())
        return next(owner for owner, count in counts.items() if count == best)

    def _folder(self, file: str) -> Optional[str]:
        """Find the owner of the longest folder of the owners that holds a file.

        Args:
            file (str): The file, relative to the project root, with ``/`` separators.

        Returns:
            Optional[str]: The owner, or ``None`` when no folder holds the file.
        """
        best: Optional[str] = None
        best_length = -1
        for folder, owner in self.owners.items():
            holds = folder == self.ROOT_FOLDER or file.startswith(folder + self.PATH_SEPARATOR)
            length = 0 if folder == self.ROOT_FOLDER else len(folder.split(self.PATH_SEPARATOR))
            if holds and length > best_length:
                best, best_length = owner, length
        self.logger.debug("The longest folder of %s names %s.", file, best)
        return best

    ############################
    # Publicly Exposed Methods #
    ############################

    def owner_of(self, file: str, citations: List[str]) -> str:
        """Find the owner of an item.

        Args:
            file (str): The file of the item, relative to the project root, with ``/`` separators.
            citations (List[str]): The IDs the item cites, in order.

        Returns:
            str: The owner the IDs name most, else the owner of the longest folder that holds the file, else
                ``unowned``.
        """
        cited = self._cited(citations)
        if cited is not None:
            self.logger.debug("The citations of %s name the owner %s.", file, cited)
            return cited
        folder = self._folder(file)
        if folder is not None:
            self.logger.debug("The folder of %s names the owner %s.", file, folder)
            return folder
        self.logger.debug("Nothing names an owner of %s.", file)
        return SpecInventoryItem.UNOWNED
