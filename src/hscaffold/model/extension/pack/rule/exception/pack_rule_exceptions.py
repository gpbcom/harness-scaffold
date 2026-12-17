from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackRuleException(SEInvalidModelException):
    """Exception raised when an invalid PackRule is provided."""


class SEPackRuleInvalidEnforcers(SEInvalidPackRuleException):
    """Exception raised when invalid ``enforcers`` are provided."""


class SEPackRuleInvalidName(SEInvalidPackRuleException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackRuleInvalidStatement(SEInvalidPackRuleException):
    """Exception raised when an invalid ``statement`` is provided."""
