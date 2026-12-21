from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidContradictionCandidateException(SEInvalidModelException):
    """Exception raised when an invalid ContradictionCandidate is provided."""


class SEContradictionCandidateInvalidFirst(SEInvalidContradictionCandidateException):
    """Exception raised when an invalid ``first`` is provided."""


class SEContradictionCandidateInvalidSecond(SEInvalidContradictionCandidateException):
    """Exception raised when an invalid ``second`` is provided."""


class SEContradictionCandidateInvalidSharedIds(SEInvalidContradictionCandidateException):
    """Exception raised when invalid ``shared_ids`` are provided."""


class SEContradictionCandidateInvalidStatus(SEInvalidContradictionCandidateException):
    """Exception raised when an invalid ``status`` is provided."""


class SEContradictionCandidateSamePage(SEInvalidContradictionCandidateException):
    """Exception raised when both statements of a candidate are on the same page."""
