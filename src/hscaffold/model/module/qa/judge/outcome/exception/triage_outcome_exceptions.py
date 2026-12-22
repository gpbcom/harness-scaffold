from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTriageOutcomeException(SEInvalidModelException):
    """Exception raised when an invalid TriageOutcome is provided."""


class SETriageOutcomeBugUncited(SEInvalidTriageOutcomeException):
    """Exception raised when a bug outcome has no ``spec_refs`` or no ``quote``."""


class SETriageOutcomeInvalidCandidate(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``candidate`` is provided."""


class SETriageOutcomeInvalidImpact(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``impact`` is provided."""


class SETriageOutcomeInvalidIntermittent(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``intermittent`` is provided."""


class SETriageOutcomeInvalidKind(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``kind`` is provided."""


class SETriageOutcomeInvalidPersona(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``persona`` is provided."""


class SETriageOutcomeInvalidQuote(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``quote`` is provided."""


class SETriageOutcomeInvalidSeverity(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``severity`` is provided."""


class SETriageOutcomeInvalidSpecRefs(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``spec_refs`` is provided."""


class SETriageOutcomeInvalidStatus(SEInvalidTriageOutcomeException):
    """Exception raised when an invalid ``status`` is provided."""


class SETriageOutcomeKindMismatch(SEInvalidTriageOutcomeException):
    """Exception raised when ``kind`` disagrees with ``status``."""


class SETriageOutcomeNoImpact(SEInvalidTriageOutcomeException):
    """Exception raised when a usability issue outcome has no ``impact``."""


class SETriageOutcomeNoSeverity(SEInvalidTriageOutcomeException):
    """Exception raised when a bug outcome has no ``severity``."""
