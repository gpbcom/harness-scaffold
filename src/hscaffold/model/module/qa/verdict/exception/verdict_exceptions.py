from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictException(SEInvalidModelException):
    """Exception raised when an invalid VerdictModel is provided."""


class SEVerdictInvalidCounts(SEInvalidVerdictException):
    """Exception raised when an invalid ``counts`` is provided."""


class SEVerdictInvalidPersonaVerdicts(SEInvalidVerdictException):
    """Exception raised when an invalid ``persona-verdicts`` is provided."""


class SEVerdictInvalidReleaseStatus(SEInvalidVerdictException):
    """Exception raised when an invalid ``release-status`` is provided."""


class SEVerdictInvalidRunId(SEInvalidVerdictException):
    """Exception raised when an invalid ``run-id`` is provided."""


class SEVerdictStatusMismatch(SEInvalidVerdictException):
    """Exception raised when the ``release-status`` disagrees with the findings."""
