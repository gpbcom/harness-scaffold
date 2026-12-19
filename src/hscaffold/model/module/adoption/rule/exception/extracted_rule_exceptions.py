from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidExtractedRuleException(SEInvalidModelException):
    """Exception raised when an invalid ExtractedRule is provided."""


class SEExtractedRuleInvalidConflictsWith(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``conflicts-with`` is provided."""


class SEExtractedRuleInvalidDecidedBy(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``decided-by`` is provided."""


class SEExtractedRuleInvalidEnforced(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``enforced`` is provided."""


class SEExtractedRuleInvalidEnforcers(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``enforcers`` is provided."""


class SEExtractedRuleInvalidId(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``id`` is provided."""


class SEExtractedRuleInvalidLanguage(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``language`` is provided."""


class SEExtractedRuleInvalidOrigin(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``origin`` is provided."""


class SEExtractedRuleInvalidOriginalStatement(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``original-statement`` is provided."""


class SEExtractedRuleInvalidSources(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``sources`` is provided."""


class SEExtractedRuleInvalidStatement(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``statement`` is provided."""


class SEExtractedRuleInvalidStatus(SEInvalidExtractedRuleException):
    """Exception raised when an invalid ``status`` is provided."""
