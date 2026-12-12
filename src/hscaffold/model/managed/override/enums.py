from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class OverrideFormat(StrEnum):
    """Format of the text an override holds.

    Attributes:
        JSON: A JSON document.
        TEXT: Plain text.
        YAML: A YAML document.
    """

    JSON = "json"
    TEXT = "text"
    YAML = "yaml"


@unique
class OverrideMode(StrEnum):
    """How an override is applied to the generated file.

    Attributes:
        EXTEND: The override extends the generated text.
        REPLACE: The override replaces the generated text.
    """

    EXTEND = "extend"
    REPLACE = "replace"
