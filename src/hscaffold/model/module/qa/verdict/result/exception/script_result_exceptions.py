from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScriptResultException(SEInvalidModelException):
    """Exception raised when an invalid ScriptResult is provided."""


class SEScriptResultFailedThenMismatch(SEInvalidScriptResultException):
    """Exception raised when ``failed-then`` disagrees with the ``status``."""


class SEScriptResultInvalidAttempts(SEInvalidScriptResultException):
    """Exception raised when an invalid ``attempts`` is provided."""


class SEScriptResultInvalidEvidence(SEInvalidScriptResultException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEScriptResultInvalidFailedThen(SEInvalidScriptResultException):
    """Exception raised when an invalid ``failed-then`` is provided."""


class SEScriptResultInvalidId(SEInvalidScriptResultException):
    """Exception raised when an invalid ``id`` is provided."""


class SEScriptResultInvalidStatus(SEInvalidScriptResultException):
    """Exception raised when an invalid ``status`` is provided."""
