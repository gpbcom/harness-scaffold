from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class InterfaceKind(StrEnum):
    """The kinds of graphical interface harness.yaml can declare.

    Attributes:
        DESKTOP: A desktop application.
        MOBILE: A mobile application.
        WEB: A web application.
    """

    DESKTOP = "desktop"
    MOBILE = "mobile"
    WEB = "web"
