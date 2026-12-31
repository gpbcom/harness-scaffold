from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidResolvedWorkflowPackException(SEInvalidModelException):
    """Exception raised when an invalid ResolvedWorkflowPack is provided."""


class SEResolvedWorkflowPackInvalidChain(SEInvalidResolvedWorkflowPackException):
    """Exception raised when an invalid ``chain`` is provided."""


class SEResolvedWorkflowPackInvalidOrigins(SEInvalidResolvedWorkflowPackException):
    """Exception raised when an invalid ``origins`` is provided."""
