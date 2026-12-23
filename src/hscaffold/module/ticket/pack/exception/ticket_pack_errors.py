from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketError


class SETicketPackError(SETicketError):
    """Raised when the workflow pack of a ticket cannot be chosen, and the base of the family.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SETicketPackRefused(SETicketPackError):
    """Raised when a pack that was named, set or confirmed cannot be used.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.

    Notes:
        - The cause names the pack and the problem.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
