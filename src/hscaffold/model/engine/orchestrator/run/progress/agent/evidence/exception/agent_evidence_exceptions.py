from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentEvidenceException(SEInvalidModelException):
    """Exception raised when an invalid AgentEvidence is provided."""


class SEAgentEvidenceInvalidBlockedBy(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEAgentEvidenceInvalidCallStartedAt(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``call_started_at`` is provided."""


class SEAgentEvidenceInvalidCallTimeoutS(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``call_timeout_s`` is provided."""


class SEAgentEvidenceInvalidFailed(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``failed`` is provided."""


class SEAgentEvidenceInvalidLastRowAt(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``last_row_at`` is provided."""


class SEAgentEvidenceInvalidTaskId(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``task_id`` is provided."""


class SEAgentEvidenceInvalidTurnLimit(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``turn_limit`` is provided."""


class SEAgentEvidenceInvalidTurns(SEInvalidAgentEvidenceException):
    """Exception raised when an invalid ``turns`` is provided."""
