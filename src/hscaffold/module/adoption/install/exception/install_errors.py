from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError


class SEInstallError(SEAdoptionError):
    """Base class for every error raised while installing the harness on an adopted project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an installation failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInstallAgentConfirmationError(SEInstallError):
    """Raised when an agent gives ``--yes`` to the installation (REQ-T08-04).

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused confirmation, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInstallBackupError(SEInstallError):
    """Raised when the copy of a file to replace, or its hash check, fails.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed backup, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInstallReportError(SEInstallError):
    """Raised when the adoption report holds a secret or cannot be written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused report, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEInstallWriteError(SEInstallError):
    """Raised when a write fails midway, after the write is undone.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed write, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
