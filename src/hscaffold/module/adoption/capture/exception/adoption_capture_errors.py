from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEAdoptionCaptureError(SEAdoptionError):
    """Base class for every error raised while capturing the screens of an application.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a capture failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError):
    """Raised when a capture is given an account not declared as a test account.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused account, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEAdoptionCaptureSourceError(SEAdoptionCaptureError):
    """Raised when the source of a capture cannot be used.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unusable source, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
