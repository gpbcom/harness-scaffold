from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.model.core.config.interface.picture.config import PictureConfig


class ScreenshotConfig(PictureConfig):
    """The ``gui.screenshots`` section of harness.yaml, which says where the screenshots are written.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.screenshots``.
    """

    SECTION: ClassVar[str] = "gui.screenshots"
