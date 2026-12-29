from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRetryPolicyException(SEInvalidModelException):
    """Base class of every exception raised while validating a retry policy."""


class SERetryPolicyInvalidAttempts(SEInvalidRetryPolicyException):
    """Raised when the ``attempts`` of a retry policy is invalid."""


class SERetryPolicyInvalidFactor(SEInvalidRetryPolicyException):
    """Raised when the ``factor`` of a retry policy is invalid."""


class SERetryPolicyInvalidRetried(SEInvalidRetryPolicyException):
    """Raised when the ``retried`` of a retry policy is invalid."""


class SERetryPolicyInvalidWaitS(SEInvalidRetryPolicyException):
    """Raised when the ``wait-s`` of a retry policy is invalid."""


class SERetryPolicyInvalidWaitSMax(SEInvalidRetryPolicyException):
    """Raised when the ``wait-s-max`` of a retry policy is invalid."""


class SERetryPolicyWaitAboveMax(SEInvalidRetryPolicyException):
    """Raised when the ``wait-s`` of a retry policy is above its ``wait-s-max``."""
