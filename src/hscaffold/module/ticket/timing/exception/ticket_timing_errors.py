from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError


class SETicketTimingError(SETicketError):
    """Base class for every error raised while keeping the timings of a ticket.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketTimingReviewNoTicket(SETicketTimingError):
    """Raised when the ticket of a review has no folder.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketTimingReviewNotStarted(SETicketTimingError):
    """Raised when a review ends without a start.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketTimingReviewRunning(SETicketTimingError):
    """Raised when a review starts while one is running.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketTimingUnreadable(SETicketTimingError):
    """Raised when a row of the timings table cannot be read back.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
