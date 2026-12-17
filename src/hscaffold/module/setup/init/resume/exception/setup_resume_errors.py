from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupResumeError(SEError):
    """Base class for every error raised while an interrupted setup is resumed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a resume failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupResumeConfigChanged(SESetupResumeError):
    """Raised when harness.yaml is missing or changed since the setup began.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupResumeFinished(SESetupResumeError):
    """Raised when there is no setup state but the project holds a manifest, so its setup is finished.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupResumeStateDamaged(SESetupResumeError):
    """Raised when the setup state cannot be read or is invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
