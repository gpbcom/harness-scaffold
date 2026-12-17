from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SECreditError(SEError):
    """Base class for every error raised while an agent waits for credit."""


class SECreditDelayError(SECreditError):
    """Raised when a rate-limit delay is a bool, negative, not finite or not a number."""


class SECreditFolderError(SECreditError):
    """Raised when the credit folder, a lock file or a ledger file cannot be created, read or written, or is invalid."""


class SECreditLockTimeoutError(SECreditError):
    """Raised when a lock was not acquired within its timeout."""


class SECreditShareAboveBudgetError(SECreditError):
    """Raised when a share asks for more than the whole budget of the provider, so it could never start."""


class SECreditTimeoutError(SECreditError):
    """Raised when an agent waited for credit longer than the timeout it was given."""
