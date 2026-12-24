from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.screen.exception import SEScreenError


class SEDrawingError(SEScreenError):
    """Base class for every error raised while drawing the screen specifications.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a drawing failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDrawingAgentFailedError(SEDrawingError):
    """Raised when the agent fails, times out, does not finish or answers no page.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed agent, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDrawingInputMissingError(SEDrawingError):
    """Raised when there is no inventory of the screens or no screenshot.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing input, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEDrawingRecordUnreadableError(SEDrawingError):
    """Raised when the record of the drawing cannot be read or written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDrawingWriteRefusedError(SEDrawingError):
    """Raised when a file of the project changed while the read-only agent ran.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused write, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
