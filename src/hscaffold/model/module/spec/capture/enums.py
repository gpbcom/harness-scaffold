from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CaptureFeature(StrEnum):
    """An optional thing a capture tool can do.

    Attributes:
        FULL_PAGE: The tool photographs the whole page, not only the visible part.
        GESTURES: The tool plays gestures, such as a tap or a swipe, before it photographs.
    """

    FULL_PAGE = "full-page"
    GESTURES = "gestures"


@unique
class CaptureOrigin(StrEnum):
    """What a capture photographs.

    Attributes:
        APPLICATION: The running application.
        MOCK_UP: A mock-up file.
    """

    APPLICATION = "application"
    MOCK_UP = "mock-up"
