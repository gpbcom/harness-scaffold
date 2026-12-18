from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBranchReportException(SEInvalidModelException):
    """Exception raised when an invalid BranchReport is provided."""


class SEBranchReportInvalidBase(SEInvalidBranchReportException):
    """Exception raised when an invalid ``base`` is provided."""


class SEBranchReportInvalidBaseReference(SEInvalidBranchReportException):
    """Exception raised when an invalid ``base_reference`` is provided."""


class SEBranchReportInvalidNotes(SEInvalidBranchReportException):
    """Exception raised when an invalid ``notes`` is provided."""


class SEBranchReportInvalidRemote(SEInvalidBranchReportException):
    """Exception raised when an invalid ``remote`` is provided."""


class SEBranchReportInvalidVerdicts(SEInvalidBranchReportException):
    """Exception raised when an invalid ``verdicts`` is provided."""
