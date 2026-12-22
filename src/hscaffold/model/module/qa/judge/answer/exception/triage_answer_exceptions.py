from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTriageAnswerException(SEInvalidModelException):
    """Exception raised when an invalid TriageAnswer is provided."""


class SETriageAnswerInvalidCandidate(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``candidate`` is provided."""


class SETriageAnswerInvalidImpact(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``impact`` is provided."""


class SETriageAnswerInvalidKind(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``kind`` is provided."""


class SETriageAnswerInvalidQuote(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``quote`` is provided."""


class SETriageAnswerInvalidSeverity(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``severity`` is provided."""


class SETriageAnswerInvalidSpecRefs(SEInvalidTriageAnswerException):
    """Exception raised when an invalid ``spec_refs`` is provided."""


class SETriageAnswerNoQuote(SEInvalidTriageAnswerException):
    """Exception raised when a bug answer has no ``quote``."""


class SETriageAnswerNoSeverity(SEInvalidTriageAnswerException):
    """Exception raised when a bug answer has no ``severity``."""


class SETriageAnswerNoSpecRefs(SEInvalidTriageAnswerException):
    """Exception raised when a bug answer cites no specification."""


class SETriageAnswerUnknownSpecRef(SEInvalidTriageAnswerException):
    """Exception raised when an answer cites an ID that the validation context does not know."""
