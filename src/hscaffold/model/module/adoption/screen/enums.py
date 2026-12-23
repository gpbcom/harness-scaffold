from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ScreenOrigin(StrEnum):
    """How a screen of a running application was found.

    Attributes:
        LINK: Reached by following a link from a page.
        ROUTE: Found from a route a language pack scanned.
    """

    LINK = "link"
    ROUTE = "route"
