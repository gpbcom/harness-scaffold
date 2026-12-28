from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class BrokenLink(NamedTuple):
    """An internal link of the built site that leads to no file of it.

    Attributes:
        page (str): The HTML page holding the link, relative to the site folder, with POSIX separators.
        target (str): The link exactly as written in the page.
    """

    page: str
    target: str

    ############################
    # Publicly Exposed Methods #
    ############################

    def line(self) -> str:
        """Write the line that reports the link.

        Returns:
            str: The page, a colon and the target.
        """
        return f"{self.page}: {self.target}"
