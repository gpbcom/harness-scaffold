from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESetupStateFileError(SEError):
    """Base class for every error raised while reading or writing setup.json.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a state file failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupStateFileInvalid(SESetupStateFileError):
    """Raised when setup.json holds data that is not a valid setup state.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupStateFileUnparsable(SESetupStateFileError):
    """Raised when setup.json is not valid JSON.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupStateFileUnreadable(SESetupStateFileError):
    """Raised when setup.json exists but cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESetupStateFileUnwritable(SESetupStateFileError):
    """Raised when setup.json cannot be written or removed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
