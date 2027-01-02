from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SECarryError(SEAdoptionError):
    """Base class for every error raised while carrying the open tickets of another harness over.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a carry-over failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECarryAgentConfirmationError(SECarryError):
    """Raised when ``--yes`` is given in a process started for an agent (REQ-T08-04).

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused confirmation, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECarryLiveRunError(SECarryError):
    """Raised when a run of the other harness is live.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a live run, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECarryPlanChangedError(SECarryError):
    """Raised when a plan would not mean the same after the carry-over.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a changed plan, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECarryUnreadableError(SECarryError):
    """Raised when a ticket of the other harness cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable ticket, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECarryWriteError(SECarryError):
    """Raised when a write of the carry-over fails and the backups are restored.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed write, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
