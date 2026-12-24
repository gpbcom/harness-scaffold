from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRulePackSnapshotException(SEInvalidModelException):
    """Exception raised when an invalid RulePackSnapshot is provided."""


class SERulePackSnapshotInvalidContent(SEInvalidRulePackSnapshotException):
    """Exception raised when an invalid ``content`` is provided."""


class SERulePackSnapshotInvalidPath(SEInvalidRulePackSnapshotException):
    """Exception raised when an invalid ``path`` is provided."""
