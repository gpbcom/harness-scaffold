from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEAtomicWriteError(SEError):
    """Base class for every error raised while writing a file atomically.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a write failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAtomicWriteLeftoverStuck(SEAtomicWriteError):
    """Raised when a leftover temporary file cannot be removed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAtomicWriteUnwritable(SEAtomicWriteError):
    """Raised when a file cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
