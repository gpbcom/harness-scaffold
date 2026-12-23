from __future__ import annotations

# Standard library imports
from html.parser import HTMLParser
from typing import ClassVar, List, Optional, Tuple


class AnchorParser(HTMLParser):
    """Collect the ``href`` of every ``<a>`` element of a page.

    Attributes:
        TAG (ClassVar[str]): The element whose links are kept.
        ATTRIBUTE (ClassVar[str]): The attribute that holds the link.
        hrefs (List[str]): The links found, stripped, in page order.
    """

    TAG: ClassVar[str] = "a"
    ATTRIBUTE: ClassVar[str] = "href"

    def __init__(self) -> None:
        """Create a parser with no link found."""
        super().__init__()
        self.hrefs: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        """Keep the link of an ``<a>`` element.

        Args:
            tag (str): The name of the element, in lower case.
            attrs (List[Tuple[str, Optional[str]]]): The name and value of each attribute.

        Notes:
            - Runs for every event: the number of links is logged by ``ScreenLinks.links_of``.
        """
        if tag == self.TAG:
            self.hrefs.extend(value.strip() for name, value in attrs if name == self.ATTRIBUTE and value is not None)
