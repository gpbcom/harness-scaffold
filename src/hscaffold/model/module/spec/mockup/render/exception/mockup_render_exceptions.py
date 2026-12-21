from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMockupRenderException(SEInvalidModelException):
    """Exception raised when an invalid MockupRender is provided."""


class SEMockupRenderInvalidBlockedRequests(SEInvalidMockupRenderException):
    """Exception raised when an invalid ``blocked_requests`` is provided."""


class SEMockupRenderInvalidConsoleErrors(SEInvalidMockupRenderException):
    """Exception raised when an invalid ``console_errors`` is provided."""


class SEMockupRenderInvalidFailedRequests(SEInvalidMockupRenderException):
    """Exception raised when an invalid ``failed_requests`` is provided."""


class SEMockupRenderInvalidPath(SEInvalidMockupRenderException):
    """Exception raised when an invalid ``path`` is provided."""
