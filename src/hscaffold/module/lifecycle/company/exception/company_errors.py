from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SECompanyError(SEError):
    """Base class for every error raised while choosing or updating a company configuration."""


class SECompanyNoPreviousError(SECompanyError):
    """Raised when a rollback finds no previous company pin."""


class SECompanyNotExtendedError(SECompanyError):
    """Raised when ``harness.yaml`` has no ``extends``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid input.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
