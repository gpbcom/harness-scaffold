from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.model.core.config.interface.picture.config import PictureConfig


class MockupConfig(PictureConfig):
    """The ``gui.mockups`` section of harness.yaml, which says where the mock-ups are written.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.mockups``.
    """

    SECTION: ClassVar[str] = "gui.mockups"
