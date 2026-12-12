from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SpecTemplateKind(StrEnum):
    """Kind of specification template the tool ships.

    Attributes:
        PAGE: A page of the specifications.
        README: A README of a folder.
    """

    PAGE = "page"
    README = "readme"
