from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.exception import SELifecycleError


class SEWorkflowError(SELifecycleError):
    """Base class for every error raised while updating, creating, checking or explaining a workflow pack.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a workflow failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEWorkflowAmbiguousPack(SEWorkflowError):
    """Raised when the name given to --rollback is pinned both as a workflow pack and as a catalogue.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an ambiguous name, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEWorkflowNoPrevious(SEWorkflowError):
    """Raised when the pin named by --rollback has no previous version.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a pin with no previous version, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEWorkflowNotPinned(SEWorkflowError):
    """Raised when no workflow or catalogue pin of the lock has the name given to --rollback.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown name, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEWorkflowPackExists(SEWorkflowError):
    """Raised when workflow new would overwrite a different pack file of the project.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a refused overwrite, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEWorkflowSnapshotFailed(SEWorkflowError):
    """Raised when the snapshot of the lock and the pack store cannot be taken or put back.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed snapshot, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
