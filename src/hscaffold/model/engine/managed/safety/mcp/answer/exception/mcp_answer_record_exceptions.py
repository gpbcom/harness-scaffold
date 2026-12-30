from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpAnswerRecordException(SEInvalidModelException):
    """Exception raised when an invalid McpAnswerRecord is provided."""


class SEMcpAnswerRecordInvalidAnswer(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``answer`` is provided."""


class SEMcpAnswerRecordInvalidDigest(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEMcpAnswerRecordInvalidKind(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEMcpAnswerRecordInvalidPath(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMcpAnswerRecordInvalidServer(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``server`` is provided."""


class SEMcpAnswerRecordInvalidSubject(SEInvalidMcpAnswerRecordException):
    """Exception raised when an invalid ``subject`` is provided."""
