from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.exception import SERuleError


class SEEfficiencyError(SERuleError):
    """Base class for every error raised while writing the efficiency report of a phase or an epic.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEEfficiencyAnalystFailedError(SEEfficiencyError):
    """Raised when the analyst agent fails or writes no report.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEEfficiencyEpicInvalidError(SEEfficiencyError):
    """Raised when an epic is not written as ``E``, a number, a dot and a number.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEEfficiencyEpicNotDoneError(SEEfficiencyError):
    """Raised when an epic still has a ticket that is not done.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEEfficiencyEpicUnknownError(SEEfficiencyError):
    """Raised when the roadmap holds no ticket of an epic.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEEfficiencyPhaseInvalidError(SEEfficiencyError):
    """Raised when a phase is not written as ``P`` and a number.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEEfficiencyPhaseNotDoneError(SEEfficiencyError):
    """Raised when a phase still has a ticket that is not done.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEEfficiencyPhaseUnknownError(SEEfficiencyError):
    """Raised when the roadmap holds no ticket of a phase.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEEfficiencyReportMissingError(SEEfficiencyError):
    """Raised when the efficiency report of a phase does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
