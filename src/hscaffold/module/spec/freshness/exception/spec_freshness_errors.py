from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SESpecFreshnessError(SESpecError):
    """Base class for every error raised while checking that mock-ups and screenshots are fresh.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a freshness failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecFreshnessOptionsInvalid(SESpecFreshnessError):
    """Raised when the options of the freshness check are used wrongly.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a wrong use of the options, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
