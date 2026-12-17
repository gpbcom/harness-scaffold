from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentResultException(SEInvalidModelException):
    """Exception raised when an invalid AgentResult is provided."""


class SEAgentResultEndedBeforeStarted(SEInvalidAgentResultException):
    """Exception raised when ``ended`` is earlier than ``started``."""


class SEAgentResultInvalidEnded(SEInvalidAgentResultException):
    """Exception raised when an invalid ``ended`` is provided."""


class SEAgentResultInvalidLacks(SEInvalidAgentResultException):
    """Exception raised when an invalid ``lacks`` is provided."""


class SEAgentResultInvalidOutput(SEInvalidAgentResultException):
    """Exception raised when an invalid ``output`` is provided."""


class SEAgentResultInvalidStarted(SEInvalidAgentResultException):
    """Exception raised when an invalid ``started`` is provided."""


class SEAgentResultInvalidStatus(SEInvalidAgentResultException):
    """Exception raised when an invalid ``status`` is provided."""


class SEAgentResultInvalidTaskId(SEInvalidAgentResultException):
    """Exception raised when an invalid ``task_id`` is provided."""
