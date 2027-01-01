from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSandboxPolicyException(SEInvalidModelException):
    """Exception raised when an invalid SandboxPolicy is provided."""


class SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException):
    """Exception raised when an invalid ``hosts`` is provided."""


class SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException):
    """Exception raised when an invalid ``required`` is provided."""
