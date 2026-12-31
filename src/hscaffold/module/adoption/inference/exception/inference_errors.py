from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEInferenceError(SEAdoptionError):
    """Base class for every error raised while inferring the code conventions of a project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an inference failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceAgentUnavailableError(SEInferenceError):
    """Raised when the AI coding tool cannot run the agent.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unavailable agent, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceAnswerUnreadableError(SEInferenceError):
    """Raised when the answer of the agent is not structured data.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable answer, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceRunFailedError(SEInferenceError):
    """Raised when the run of the agent ends without a usable result.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed run, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInferenceTimeoutError(SEInferenceError):
    """Raised when the run of the agent times out.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a run that timed out, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
