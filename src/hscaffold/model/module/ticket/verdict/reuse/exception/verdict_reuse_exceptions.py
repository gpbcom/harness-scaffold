from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictReuseException(SEInvalidModelException):
    """Exception raised when an invalid VerdictReuse is provided."""


class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException):
    """Exception raised when an invalid ``merge_commit`` is provided."""


class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException):
    """Exception raised when an invalid ``run`` is provided."""
