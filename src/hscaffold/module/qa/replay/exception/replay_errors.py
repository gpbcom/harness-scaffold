from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError


class SEReplayError(SEQaError):
    """Base class for every error raised while replaying a reported bug.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a replay failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayArgumentInvalid(SEReplayError):
    """Raised when neither or both of a fingerprint and an item are given to a replay.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a wrong argument, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEReplayEnvironmentAborted(SEReplayError):
    """Raised when the test environment cannot be restored.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an aborted environment, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayFingerprintUnknown(SEReplayError):
    """Raised when the ledger holds no file for the fingerprint.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown fingerprint, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayItemUnreadable(SEReplayError):
    """Raised when the filed item cannot be read or carries no fingerprint.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable item, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayScenarioMissing(SEReplayError):
    """Raised when the scenario of the finding is no longer in the project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing scenario, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayScriptMissing(SEReplayError):
    """Raised when the script of the finding is missing.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing script, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEReplayScriptUnreadable(SEReplayError):
    """Raised when the script ends without a valid attempt line, or runs past its timeout.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable script run, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
