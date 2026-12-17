from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProgressAgentLineException(SEInvalidModelException):
    """Exception raised when an invalid ProgressAgentLine is provided."""


class SEProgressAgentLineInvalidAgent(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEProgressAgentLineInvalidDoing(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``doing`` is provided."""


class SEProgressAgentLineInvalidResult(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``result`` is provided."""


class SEProgressAgentLineInvalidState(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``state`` is provided."""


class SEProgressAgentLineInvalidTaskId(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``task_id`` is provided."""


class SEProgressAgentLineInvalidTier(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``tier`` is provided."""


class SEProgressAgentLineInvalidTokens(SEInvalidProgressAgentLineException):
    """Exception raised when an invalid ``tokens`` is provided."""
