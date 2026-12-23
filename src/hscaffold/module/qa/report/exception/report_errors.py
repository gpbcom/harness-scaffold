from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError


class SEReportError(SEQaError):
    """Base class for every error raised while reporting a run.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a report failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReportUnwritable(SEReportError):
    """Raised when ``REPORT.md`` cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable report, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReportVerdictUnreadable(SEReportError):
    """Raised when ``verdicts.json`` of the run is missing, unreadable or refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable verdict, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
