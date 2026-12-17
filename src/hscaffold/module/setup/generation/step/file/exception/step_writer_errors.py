from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEStepWriterError(SEError):
    """Base class for every error raised while writing the files of a step.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a write failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEStepWriterUnmanagedFile(SEStepWriterError):
    """Raised when a file to write exists, holds other bytes and is listed by no manifest.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEStepWriterUnwritable(SEStepWriterError):
    """Raised when a file of a step cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
