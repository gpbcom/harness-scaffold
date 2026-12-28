from __future__ import annotations

# Standard library imports
from html.parser import HTMLParser
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple


class LinkParser(HTMLParser):
    """Parser that collects the links of one HTML page.

    Attributes:
        TAGS (Dict[str, str]): The attribute holding the link, by element name.
        links (List[str]): The collected values, in document order.
        logger (Logger): Logger of the parser.
    """

    TAGS: ClassVar[Dict[str, str]] = {"a": "href", "link": "href", "img": "src", "script": "src"}

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create a parser that has collected no link.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.links: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        """Collect the link of a start tag, when it holds one.

        Args:
            tag (str): Name of the element, in lower case.
            attrs (List[Tuple[str, Optional[str]]]): The attributes of the tag, by name and value.

        Notes:
            - Runs for every event: the outcome is logged by ``SiteLinkCheck.broken``.
        """
        wanted = self.TAGS.get(tag)
        if wanted is None:
            return
        self.links.extend(value for name, value in attrs if name == wanted and value is not None)
