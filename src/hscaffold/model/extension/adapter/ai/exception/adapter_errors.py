from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEAdapterError(SEError):
    """Base class for every error raised by an AI coding tool adapter.

    Attributes:
        adapter_id (str): The id of the adapter that failed.
    """

    def __init__(self, adapter_id: str, cause: str, action: str) -> None:
        """Create one adapter error from the adapter's id, its cause and its action.

        Args:
            adapter_id (str): The id of the adapter that failed.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.adapter_id = adapter_id.strip()
        super().__init__(cause, action)


class SEAdapterHeadlessUnavailable(SEAdapterError):
    """Raised when a tool has no headless mode or is not installed."""


class SEAdapterHookEventUnreadable(SEAdapterError):
    """Raised when an adapter cannot read the event a tool sent to a hook.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable event, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEAdapterKindUnsupported(SEAdapterError):
    """Raised when an adapter cannot write a kind of file."""


class SEAdapterOutputUnreadable(SEAdapterError):
    """Raised when the output of a tool cannot be read."""


class SEAdapterScopeUnsupported(SEAdapterError):
    """Raised when an adapter does not support the scope asked for.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unsupported scope, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEAdapterTierUnknown(SEAdapterError):
    """Raised when a model tier is not known to the adapter.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown tier, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
