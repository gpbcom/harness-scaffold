from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEContradictionError(SEError):
    """Base class for every error raised while searching the specifications for contradictions.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a contradiction failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEContradictionAgentFailed(SEContradictionError):
    """Raised when the agent that confirms a contradiction fails or gives an answer outside its brief.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
