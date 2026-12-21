from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SESpecMockupError(SESpecError):
    """Base class for every error raised while generating the mock-ups of the screen states.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a mock-up failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecMockupAgentFailed(SESpecMockupError):
    """Raised when the agent that writes a screen's mock-up fails or leaves no page.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecMockupBrowserMissing(SESpecMockupError):
    """Raised when no headless browser is installed to render the mock-ups.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecMockupPrivacyUnreadable(SESpecMockupError):
    """Raised when the privacy catalogue of the mock-ups cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecMockupRenderFailed(SESpecMockupError):
    """Raised when a mock-up cannot be rendered to an image.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecMockupUnwritable(SESpecMockupError):
    """Raised when a mock-up file cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
