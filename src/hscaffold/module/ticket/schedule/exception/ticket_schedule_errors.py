from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError


class SETicketScheduleError(SETicketError):
    """Base class for every error raised while drawing the roadmap's parallel plan.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketScheduleCalibrationError(SETicketScheduleError):
    """Raised when no merged ticket of the phase has its agent time measured.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SETicketScheduleOptionError(SETicketScheduleError):
    """Raised when options that cannot go together are given.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SETicketSchedulePhaseError(SETicketScheduleError):
    """Raised when a phase is not written ``P<n>``, or names no ticket of the graph.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SETicketScheduleRoadmapError(SETicketScheduleError):
    """Raised when a phase page or the ticket graph is missing or mistyped, or the two name different tickets.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SETicketScheduleWriteError(SETicketScheduleError):
    """Raised when an output cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
