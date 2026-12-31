from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEPersonalVariantError(SEError):
    """Base class for every error raised while applying a personal variant.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a personal variant failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonalVariantInsideRepository(SEPersonalVariantError):
    """Raised when a file of a personal variant is inside the repository.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonalVariantRefused(SEPersonalVariantError):
    """Raised when a personal variant holds a part that it may not change.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEPersonalVariantUnreadable(SEPersonalVariantError):
    """Raised when a file of a personal variant cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
