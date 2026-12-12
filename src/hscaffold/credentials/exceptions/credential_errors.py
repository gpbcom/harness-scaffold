from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.exceptions import SEError
from hscaffold.exceptions.enums import ExitCode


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
