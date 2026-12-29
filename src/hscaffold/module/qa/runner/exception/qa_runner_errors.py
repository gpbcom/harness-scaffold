from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.qa.runner.enums import IncidentReason
from hscaffold.module.qa.exception import SEQaError


class SEQaRunnerError(SEQaError):
    """Base class for every error raised while the isolated runner prepares or runs the fleet.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a runner failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerAllowlistUnreadable(SEQaRunnerError):
    """Raised when the egress allowlist file is missing, unreadable or holds an invalid entry.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable allowlist, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerEgressFailed(SEQaRunnerError):
    """Raised when the egress path cannot be set up: the proxy cannot listen or the internal network is not created.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed egress proxy, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerEnvironmentFailed(SEQaRunnerError):
    """Raised when the ``build-environment`` command gives no test environment.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed build environment, ``ExitCode.FAILURE``.

    Notes:
        - The command cannot start, fails, or prints no accepted address and build within its time limit.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerLedgerUnreadable(SEQaRunnerError):
    """Raised when a run record cannot be read, written or locked.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable ledger, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerRuntimeMissing(SEQaRunnerError):
    """Raised when no container runtime is found.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing runtime, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerSettingsUnreadable(SEQaRunnerError):
    """Raised when the ``qa-runner`` section is missing, unreadable or refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of unreadable settings, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEQaRunnerIsolationAborted(SEQaRunnerError):
    """Raised when the isolation of a run is broken and the run is aborted.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an aborted isolation, ``ExitCode.FAILURE``.
        reason (IncidentReason): Why the isolation was broken.
        path (Optional[str]): The relative POSIX path of the offending file, never its content.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    def __init__(
        self,
        cause: str,
        action: str,
        reason: IncidentReason = IncidentReason.CODE_FILE,
        path: Optional[str] = None,
    ) -> None:
        """Create the error from its cause, its action, its reason and the offending path.

        Args:
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.
            reason (IncidentReason): Why the isolation was broken, ``IncidentReason.CODE_FILE`` by default.
            path (Optional[str]): The relative POSIX path of the offending file, or ``None``.
        """
        super().__init__(cause, action)
        self.reason = reason
        self.path = path
