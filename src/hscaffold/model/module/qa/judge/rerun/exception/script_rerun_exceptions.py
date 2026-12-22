from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScriptRerunException(SEInvalidModelException):
    """Exception raised when an invalid ScriptRerun is provided."""


class SEScriptRerunAttemptsMismatch(SEInvalidScriptRerunException):
    """Exception raised when ``attempts`` disagree with ``result``."""


class SEScriptRerunInvalidAttempts(SEInvalidScriptRerunException):
    """Exception raised when an invalid ``attempts`` is provided."""


class SEScriptRerunInvalidOutcome(SEInvalidScriptRerunException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEScriptRerunInvalidResult(SEInvalidScriptRerunException):
    """Exception raised when an invalid ``result`` is provided."""


class SEScriptRerunOutcomeMismatch(SEInvalidScriptRerunException):
    """Exception raised when ``outcome`` disagrees with the attempts or the result."""
