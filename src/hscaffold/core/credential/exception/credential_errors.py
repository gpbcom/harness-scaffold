from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SECredentialError(SEError):
    """Base class for every error raised while reading, storing or removing a credential."""


class SECredentialEmptyError(SECredentialError):
    """Raised when an empty or whitespace-only token is given to be stored.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SECredentialKeyringError(SECredentialError):
    """Raised when the keyring is unavailable or fails."""


class SECredentialMissingError(SECredentialError):
    """Raised when neither the variable nor the keyring holds the credential."""


class SECredentialUnusableError(SECredentialMissingError):
    """Raised when a token is found or given, but cannot be sent in a request.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a usage error.

    Notes:
        - It is a missing credential for an adapter, which then raises its own unauthorised error.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
