from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEClarificationError(SEError):
    """Base class for every error raised while a change is turned into clarifications.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a clarification failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEClarificationEditRefused(SEClarificationError):
    """Raised when an approved edit cannot be applied because its page is no longer what the person was shown.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused edit, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
