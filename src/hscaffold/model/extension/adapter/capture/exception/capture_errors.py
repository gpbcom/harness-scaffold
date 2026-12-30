from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SECaptureError(SEError):
    """Base class for every error raised while capturing a screenshot.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a capture failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECaptureDriverUnknownError(SECaptureError):
    """Raised when no installed package registers the name of ``gui.capture.driver``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SECaptureDriverUnloadableError(SECaptureError):
    """Raised when a registered capture driver cannot be imported or fails the capture contract.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SECaptureRefusedError(SECaptureError):
    """Raised when a page shows real-looking personal data, so no screenshot is taken.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SECaptureStateNotReachedError(SECaptureError):
    """Raised when the state of a screen cannot be reached before the screenshot.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECaptureTargetUnreachableError(SECaptureError):
    """Raised when the target of a capture does not exist or cannot be opened.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECaptureTimeoutError(SECaptureError):
    """Raised when a page does not settle within the time allowed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SECaptureUnavailableError(SECaptureError):
    """Raised when no tool is available to capture.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SECaptureUnsupportedInterfaceError(SECaptureError):
    """Raised when the capture tool cannot photograph the kind, engine or origin asked.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
