from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SELookupError(SEError):
    """Base class for every error raised while finding the adapters of a configuration."""


class SELookupAdapterInvalidError(SELookupError):
    """Raised when the registry gives a class that is no AI tool adapter.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid adapter, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
