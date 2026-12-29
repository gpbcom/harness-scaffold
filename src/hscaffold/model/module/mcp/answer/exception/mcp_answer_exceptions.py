from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpAnswerException(SEInvalidModelException):
    """Exception raised when an invalid McpAnswer is provided."""


class SEMcpAnswerInvalidResult(SEInvalidMcpAnswerException):
    """Exception raised when an invalid ``result`` is provided."""


class SEMcpAnswerInvalidTool(SEInvalidMcpAnswerException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEMcpAnswerInvalidUntrusted(SEInvalidMcpAnswerException):
    """Exception raised when an invalid ``untrusted`` is provided."""
