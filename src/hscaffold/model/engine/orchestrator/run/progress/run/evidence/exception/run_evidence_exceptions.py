from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunEvidenceException(SEInvalidModelException):
    """Exception raised when an invalid RunEvidence is provided."""


class SERunEvidenceDuplicateTask(SEInvalidRunEvidenceException):
    """Exception raised when two agents have the same task id."""


class SERunEvidenceInvalidAgents(SEInvalidRunEvidenceException):
    """Exception raised when an invalid ``agents`` is provided."""


class SERunEvidenceInvalidLive(SEInvalidRunEvidenceException):
    """Exception raised when an invalid ``live`` is provided."""
