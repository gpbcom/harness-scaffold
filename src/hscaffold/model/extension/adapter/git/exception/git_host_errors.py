from __future__ import annotations

# Standard library imports
from typing import Optional

# First-party imports
from hscaffold.core.exception import SEError


class SEGitHostError(SEError):
    """Base class for every error raised by a Git host adapter.

    Attributes:
        adapter_id (str): The id of the adapter that failed.
        operation (str): The operation that failed.
        wait_s (Optional[float]): The wait in seconds the service asked for before the call is sent again.
    """

    def __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None:
        """Create one Git host error from the adapter, the operation, its cause and its action.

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


class SEGitHostNotFoundError(SEGitHostError):
    """Raised when a pull request, a branch or a run does not exist."""


class SEGitHostRateLimitedError(SEGitHostError):
    """Raised when the host rate-limits the calls."""


class SEGitHostRefusedError(SEGitHostError):
    """Raised when the host refuses, by a protection rule or for lack of anything to compare."""


class SEGitHostReservedError(SEGitHostError):
    """Raised when an agent calls an operation reserved to a person, or a caller touches a long-lived branch.

    Notes:
        - A caller touches a long-lived branch by pushing to it or by deleting it.
    """


class SEGitHostUnauthorizedError(SEGitHostError):
    """Raised when a credential is missing, expired or without the scope."""


class SEGitHostUnreachableError(SEGitHostError):
    """Raised when the host cannot be reached, for lack of network, DNS or by a timeout."""
