from __future__ import annotations

# Standard library imports
from typing import Optional

# First-party imports
from hscaffold.core.exception import SEError


class SEProjectToolError(SEError):
    """Base class for every error raised by a project-management adapter.

    Attributes:
        adapter_id (str): The id of the adapter that failed.
        operation (str): The operation that failed.
        wait_s (Optional[float]): The wait in seconds the service asked for before the call is sent again.
    """

    def __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None:
        """Create one error from the adapter's id, the operation, its cause and its action.

        Args:
            adapter_id (str): The id of the adapter that failed.
            operation (str): The operation that failed.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.adapter_id = adapter_id.strip()
        self.operation = operation.strip()
        self.wait_s: Optional[float] = None
        super().__init__(cause, action)


class SEProjectToolClaimedError(SEProjectToolError):
    """Raised when an item is assigned to another account."""


class SEProjectToolColumnError(SEProjectToolError):
    """Raised when a mapped column or status does not exist, or the adapter has no column mapping."""


class SEProjectToolRateLimitedError(SEProjectToolError):
    """Raised when the tool rate-limits the calls."""


class SEProjectToolRefusedError(SEProjectToolError):
    """Raised when the tool refuses a call, an item not found included."""


class SEProjectToolTransitionError(SEProjectToolError):
    """Raised when the workflow of the tool forbids a move."""


class SEProjectToolUnauthorizedError(SEProjectToolError):
    """Raised when the credential is missing, expired or without the permission."""


class SEProjectToolUnreachableError(SEProjectToolError):
    """Raised when there is no network, DNS or a timeout."""
