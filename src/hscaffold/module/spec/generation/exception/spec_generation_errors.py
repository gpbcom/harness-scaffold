from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.exception import SESpecError


class SESpecGenerationError(SESpecError):
    """Base class for every error raised while generating the specifications from the interview record.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a generation failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationAgentFailed(SESpecGenerationError):
    """Raised when a writer or reviewer run fails.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.

    Notes:
        - The run does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it
          may not change.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationCheckFailed(SESpecGenerationError):
    """Raised when the specification check still finds breaches after the last try.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationLedgerUnreadable(SESpecGenerationError):
    """Raised when the generation ledger cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationLedgerUnwritable(SESpecGenerationError):
    """Raised when the generation ledger cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationPageRefused(SESpecGenerationError):
    """Raised when a reviewer still refuses a page after the last try.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecGenerationRecordRefused(SESpecGenerationError):
    """Raised when the interview record is missing, unreadable, conflicted, unparsable or not confirmed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecGenerationToolMissing(SESpecGenerationError):
    """Raised when no AI coding tool is configured.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of this failure, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
