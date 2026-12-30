from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SettingsFormat(StrEnum):
    """Format of a key-managed file.

    Attributes:
        JSON: A JSON document.
        TOML: A TOML document.
    """

    JSON = "json"
    TOML = "toml"
