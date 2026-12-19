from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEAdoptionError(SEError):
    """Base class for every error raised while adopting an existing project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an adoption failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAdoptionDuplicateStepError(SEAdoptionError):
    """Raised when two steps of the adoption claim one stage.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a duplicate step, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAdoptionMissingStepError(SEAdoptionError):
    """Raised when the module of a stage holds no step of that stage.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing step, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEAdoptionNothingFoundError(SEAdoptionError):
    """Raised when the scan finds nothing to adopt.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an empty scan, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
