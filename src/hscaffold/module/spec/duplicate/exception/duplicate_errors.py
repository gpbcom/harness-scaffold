from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEDuplicateError(SEError):
    """Base class for every error raised while looking for duplicate persona or entity pages.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a duplicate failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEDuplicateAgentFailed(SEDuplicateError):
    """Raised when the agent that confirms a pair fails or answers outside its brief.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
