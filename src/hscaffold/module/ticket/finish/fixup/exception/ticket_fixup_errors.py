from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.finish.exception import SETicketFinishError


class SETicketFixupError(SETicketFinishError):
    """Base class for every error raised while fixing up a finished ticket.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupCheckFailed(SETicketFixupError):
    """Raised when the done check of the fix, merged onto the development branch, fails.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupConflict(SETicketFixupError):
    """Raised when merging the development branch meets a conflict no mergeable rule resolves.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupNotFinished(SETicketFixupError):
    """Raised when the ticket to fix up is merged or not finished.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupPathHeld(SETicketFixupError):
    """Raised when another open ticket holds a path named for the fix-up.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupPathUnchanged(SETicketFixupError):
    """Raised when a path named has no change against the ticket's branch, or no path is named.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupRefused(SETicketFixupError):
    """Raised when an agent starts the fix-up, which only a person runs.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupRemoteMoved(SETicketFixupError):
    """Raised when the remote branch moved since the fetch.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketFixupSubjectEmpty(SETicketFixupError):
    """Raised when the subject of the fix-up is empty or blank.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
