from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRetryPolicyEntryException(SEInvalidModelException):
    """Base class of every exception raised while validating a retry policy entry."""


class SERetryPolicyEntryInvalidKey(SEInvalidRetryPolicyEntryException):
    """Raised when the ``key`` of a retry policy entry is invalid."""


class SERetryPolicyEntryInvalidPolicy(SEInvalidRetryPolicyEntryException):
    """Raised when the ``policy`` of a retry policy entry is invalid."""
