from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SETerminalError(SEError):
    """Base class for every error raised by the terminal kit."""


class SETerminalNonInteractiveError(SETerminalError):
    """Raised when a prompt is reached with nobody to answer it.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a prompt nobody answers, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SETerminalProgressError(SETerminalError):
    """Raised when a progress step is misused, such as ended with none running or begun past the step count."""


class SETerminalUnknownIconError(SETerminalError):
    """Raised when an icon is asked for a command the icon set does not hold."""
