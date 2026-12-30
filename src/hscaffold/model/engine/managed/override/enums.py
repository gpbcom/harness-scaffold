from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class OverrideFormat(StrEnum):
    """Format of the text an override holds.

    Attributes:
        JSON: A JSON document.
        TEXT: Plain text.
        TOML: A TOML document.
        YAML: A YAML document.
    """

    JSON = "json"
    TEXT = "text"
    TOML = "toml"
    YAML = "yaml"


@unique
class OverrideMode(StrEnum):
    """How an override is applied to the generated file.

    Attributes:
        EXTEND: The override extends the generated text.
        REPLACE: The override replaces the generated text.
        THREE_WAY: The override is the team's whole file, merged three ways with the engine's new render at upgrade.
    """

    EXTEND = "extend"
    REPLACE = "replace"
    THREE_WAY = "three-way"
