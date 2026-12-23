from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CodeModelKind(StrEnum):
    """The kind of a data model found in code.

    Attributes:
        MIGRATION: A table created by a migration.
        MODEL: A class that models data.
    """

    MIGRATION = "migration"
    MODEL = "model"
