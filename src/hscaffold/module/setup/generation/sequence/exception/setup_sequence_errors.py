from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupSequenceError(SEError):
    """Base class for every error raised while a setup sequence runs.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a sequence failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupSequenceConfigUnreadable(SESetupSequenceError):
    """Raised when harness.yaml cannot be read to compute its hash.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupSequenceStepFailed(SESetupSequenceError):
    """Raised when a step fails, after it is recorded as failed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
