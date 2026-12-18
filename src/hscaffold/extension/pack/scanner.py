from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class CodeItemScanner:
    """The scanner of a pack that scans nothing, and the base of every pack's scanner.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of item the scanner finds, none here.
        logger (Logger): Logger of the scanner.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = ()

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """List the items of one source file.

        Args:
            path (str): The path of the file.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The items found, none here.
        """
        self.logger.debug("Scanned nothing in %s, a scan of %d characters.", path, len(source))
        return []
