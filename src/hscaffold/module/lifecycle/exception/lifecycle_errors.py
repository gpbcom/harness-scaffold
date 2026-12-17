from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SELifecycleError(SEError):
    """Base class for every error raised while upgrading, diagnosing or uninstalling.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a lifecycle failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SELifecycleAdapterInvalid(SELifecycleError):
    """Raised when the registry gives a class that is no AI tool adapter.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid adapter, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SELifecycleBackupFailed(SELifecycleError):
    """Raised when a backup copy cannot be read or written.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed backup, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SELifecycleConfigRefused(SELifecycleError):
    """Raised when ``harness.yaml`` is missing, unreadable, unparsable or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused configuration, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SELifecycleManifestUnreadable(SELifecycleError):
    """Raised when the manifest of a scope cannot be read or parsed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable manifest, ``ExitCode.FAILURE``.

    Notes:
        - The action names ``hscaffold doctor``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SELifecyclePathOutsideScope(SELifecycleError):
    """Raised when a manifest entry resolves outside the scope root.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a path outside the scope, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SELifecycleScopeMissing(SELifecycleError):
    """Raised when an uninstall is asked for without ``--scope``.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing scope, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
