from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupVerificationError(SEError):
    """Base class for every error raised while verifying what the setup generated.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a verification failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupVerificationProblems(SESetupVerificationError):
    """Raised when ``hscaffold doctor`` finds problems in what the setup generated.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
