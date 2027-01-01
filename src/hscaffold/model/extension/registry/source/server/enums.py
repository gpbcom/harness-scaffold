from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PackServerShape(StrEnum):
    """Shape of the MCP server settings an AI tool reads.

    Attributes:
        COMBINED: The servers share a file with other settings of the tool.
        STANDARD: The servers have a file of their own.
    """

    COMBINED = "combined"
    STANDARD = "standard"
