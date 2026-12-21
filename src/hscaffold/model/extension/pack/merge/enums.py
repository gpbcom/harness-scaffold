from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class MergeKind(StrEnum):
    """How a mergeable file merges when tickets change it at once.

    Attributes:
        GENERATED: A file a toolchain command writes again.
        LIST: A file made of independent entries, merged line by line.
    """

    GENERATED = "generated"
    LIST = "list"
