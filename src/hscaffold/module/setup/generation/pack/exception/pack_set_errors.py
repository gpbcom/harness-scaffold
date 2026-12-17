from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEPackSetError(SEError):
    """Base class for every error raised while loading the language packs of a configuration.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPackSetPackInvalid(SEPackSetError):
    """Raised when a registered class is no language pack.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPackSetPackUnknown(SEPackSetError):
    """Raised when the configuration does not list a language pack.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
