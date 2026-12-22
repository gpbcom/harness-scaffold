from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ImportSource(StrEnum):
    """The kind of project ``adopt --from`` imports.

    Attributes:
        BMAD: A BMAD project.
        OPENSPEC: An OpenSpec project.
    """

    BMAD = "bmad"
    OPENSPEC = "openspec"
