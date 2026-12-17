from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHandoffException(SEInvalidModelException):
    """Exception raised when an invalid Handoff is provided."""


class SEHandoffBlockedWithoutBlockers(SEInvalidHandoffException):
    """Exception raised when a blocked hand-off lists no ``blocked_by``."""


class SEHandoffInvalidAssumptions(SEInvalidHandoffException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SEHandoffInvalidBaseTree(SEInvalidHandoffException):
    """Exception raised when an invalid ``base_tree`` is provided."""


class SEHandoffInvalidBlockedBy(SEInvalidHandoffException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEHandoffInvalidFiles(SEInvalidHandoffException):
    """Exception raised when an invalid ``files`` is provided."""


class SEHandoffInvalidPatch(SEInvalidHandoffException):
    """Exception raised when an invalid ``patch`` is provided."""


class SEHandoffInvalidStatus(SEInvalidHandoffException):
    """Exception raised when an invalid ``status`` is provided."""


class SEHandoffInvalidTask(SEInvalidHandoffException):
    """Exception raised when an invalid ``task`` is provided."""
