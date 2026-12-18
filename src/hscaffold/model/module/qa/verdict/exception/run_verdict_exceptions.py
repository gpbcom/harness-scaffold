from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunVerdictException(SEInvalidModelException):
    """Exception raised when an invalid RunVerdict is provided."""


class SERunVerdictDegradedPass(SEInvalidRunVerdictException):
    """Exception raised when a degraded run has the ``pass`` status."""


class SERunVerdictInvalidCost(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``cost`` is provided."""


class SERunVerdictInvalidCoverage(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``coverage`` is provided."""


class SERunVerdictInvalidDegraded(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``degraded`` is provided."""


class SERunVerdictInvalidProvisional(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``provisional`` is provided."""


class SERunVerdictInvalidRunKey(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``run-key`` is provided."""


class SERunVerdictInvalidScriptResults(SEInvalidRunVerdictException):
    """Exception raised when an invalid ``script-results`` is provided."""


class SERunVerdictNoFinding(SEInvalidRunVerdictException):
    """Exception raised when ``pass-with-findings`` has no persona with workarounds."""


class SERunVerdictRunKeyMismatch(SEInvalidRunVerdictException):
    """Exception raised when the ``run-key`` is not the one of the ``run-id``."""
