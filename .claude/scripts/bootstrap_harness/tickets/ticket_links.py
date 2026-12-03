from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple


class TicketLinks:
    """The Markdown links of a ticket's documents, and where they lead from ``docs/tickets/<ID>/``.

    Attributes:
        LINK (re.Pattern[str]): A Markdown link, with its text and its target.
        EXTERNAL (Tuple[str, ...]): The starts of a target that leaves the repository.
        TICKETS (str): The folder of the tickets' documents, relative to the root.
        logger (Logger): Logger instance.

    Notes:
        - Runs for every event: its callers log the outcome of each check.
    """

    LINK: ClassVar[re.Pattern[str]] = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http://", "https://", "mailto:")
    TICKETS: ClassVar[str] = "docs/tickets"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of ticket links.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def links(self, text: str) -> List[Tuple[str, str]]:
        """Return every link of a text.

        Args:
            text (str): The text.

        Returns:
            List[Tuple[str, str]]: The text and the target of each link, in order.
        """
        return self.LINK.findall(text)

    def split_target(self, target: str) -> Tuple[str, str]:
        """Split a link target into its path and its anchor.

        Args:
            target (str): The target of a link.

        Returns:
            Tuple[str, str]: The path, and the anchor without its ``#`` (empty when there is none).
        """
        self.logger.debug("Split target: target %s.", target)
        path, _, anchor = target.partition("#")
        return path, anchor

    def is_external(self, target: str) -> bool:
        """Tell whether a link leaves the repository.

        Args:
            target (str): The target of a link.

        Returns:
            bool: ``True`` for a web or mail address.
        """
        return target.startswith(self.EXTERNAL)

    def logical_target(self, ticket_id: str, path: str) -> str:
        """Return the path of a link of ``docs/tickets/<ID>/`` as a normalised path relative to the root.

        Args:
            ticket_id (str): The ticket whose folder holds the document.
            path (str): The path of the link, without its anchor.

        Returns:
            str: The path relative to the root, with forward slashes.
        """
        return os.path.normpath(f"{self.TICKETS}/{ticket_id}/{path}").replace(os.sep, "/")
