from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SESpecScreenshotError(SESpecError):
    """Base class for every error raised while taking the screenshots of the mock-ups.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a screenshot failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecScreenshotManifestUnreadable(SESpecScreenshotError):
    """Raised when ``gui-manifest.json`` cannot be read or is invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecScreenshotMockupMissing(SESpecScreenshotError):
    """Raised when the mock-up of a screenshot is not a file.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecScreenshotUnwritable(SESpecScreenshotError):
    """Raised when a screenshot or the manifest cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
