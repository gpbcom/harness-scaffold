from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProviderReasoningException(SEInvalidModelException):
    """Exception raised when an invalid ProviderReasoning is provided."""


class SEProviderReasoningInvalidSetting(SEInvalidProviderReasoningException):
    """Exception raised when an invalid ``setting`` is provided."""
