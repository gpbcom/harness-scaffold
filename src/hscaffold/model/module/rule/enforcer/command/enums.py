from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class OutputFormat(StrEnum):
    """Format in which a command reports its findings.

    Attributes:
        EXIT_CODE: The exit code alone: a non-zero code flags the file.
        JSON: A JSON document whose entries name the files by a key.
        LINE: One line per finding, the file read by a pattern.
        SARIF: A SARIF document.
    """

    EXIT_CODE = "exit-code"
    JSON = "json"
    LINE = "line"
    SARIF = "sarif"
