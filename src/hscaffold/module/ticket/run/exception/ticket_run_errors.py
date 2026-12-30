from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError


class SETicketRunError(SETicketError):
    """Base class for every error raised while running a ticket.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunConflictUnresolved(SETicketRunError):
    """Raised when the integrator agent does not resolve a conflict.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunDocumentClaimed(SETicketRunError):
    """Raised when a task's files, a fix or an adoption would give a ticket's own document to a task whose plan entry does not list it.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """  # noqa: E501

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunDoneFailed(SETicketRunError):
    """Raised when the done check after the explanation documents has not passed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunPathMissing(SETicketRunError):
    """Raised when a path the plan reads as existing is missing.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunPlanChangeNeeded(SETicketRunError):
    """Raised when a proved claim asks for a file that no task of the plan may take, so the person changes and approves the plan.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """  # noqa: E501

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunRebuildNeeded(SETicketRunError):
    """Raised when a claimed file no task owns has changed on the development branch since the ticket started, so the ticket is rebuilt on it.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """  # noqa: E501

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketRunTaskFailed(SETicketRunError):
    """Raised when a task fails twice.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
