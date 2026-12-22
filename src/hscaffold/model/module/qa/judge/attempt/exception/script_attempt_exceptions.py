from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScriptAttemptException(SEInvalidModelException):
    """Exception raised when an invalid ScriptAttempt is provided."""


class SEScriptAttemptFailedThenMismatch(SEInvalidScriptAttemptException):
    """Exception raised when ``failed-then`` disagrees with ``passed``."""


class SEScriptAttemptInvalidEvidence(SEInvalidScriptAttemptException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEScriptAttemptInvalidFailedThen(SEInvalidScriptAttemptException):
    """Exception raised when an invalid ``failed-then`` is provided."""


class SEScriptAttemptInvalidOutcome(SEInvalidScriptAttemptException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEScriptAttemptInvalidPassed(SEInvalidScriptAttemptException):
    """Exception raised when an invalid ``passed`` is provided."""


class SEScriptAttemptInvalidScenario(SEInvalidScriptAttemptException):
    """Exception raised when an invalid ``scenario`` is provided."""
