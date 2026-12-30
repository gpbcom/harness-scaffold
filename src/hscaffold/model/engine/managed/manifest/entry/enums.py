from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ManifestOwner(StrEnum):
    """Who owns a file listed in a manifest.

    Attributes:
        ENGINE (str): The engine generates the file and keeps it up to date.
        TEAM (str): The team wrote the file, and the engine never rewrites it.
    """

    ENGINE = "engine"
    TEAM = "team"
