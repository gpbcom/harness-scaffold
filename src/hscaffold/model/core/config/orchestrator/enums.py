from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SandboxRequirement(StrEnum):
    """Whether a writing Claude Code run needs the sandbox of the AI coding tool.

    Attributes:
        REQUIRED (str): The run goes through the sandbox.
    """

    REQUIRED = "required"
