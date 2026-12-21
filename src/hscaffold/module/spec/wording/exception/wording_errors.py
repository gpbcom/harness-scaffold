from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEWordingError(SEError):
    """Base class for every error raised while the wording of a change is checked.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a wording failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEWordingCatalogUnreadable(SEWordingError):
    """Raised when the settings of the wording checks cannot be read from ``app.yaml``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable catalogue, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
