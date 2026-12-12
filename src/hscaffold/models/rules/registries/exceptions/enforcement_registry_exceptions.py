from __future__ import annotations

from hscaffold.exceptions import SEInvalidModelException


class SEInvalidEnforcementRegistryException(SEInvalidModelException):
    """Exception raised when an invalid EnforcementRegistry is provided."""


class SEEnforcementRegistryInvalidRules(SEInvalidEnforcementRegistryException):
    """Exception raised when an invalid ``rules`` is provided."""
