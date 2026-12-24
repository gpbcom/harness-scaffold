from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBranchReferenceException(SEInvalidModelException):
    """Exception raised when an invalid BranchReference is provided."""


class SEBranchReferenceInvalidCommit(SEInvalidBranchReferenceException):
    """Exception raised when an invalid ``commit`` is provided."""


class SEBranchReferenceInvalidName(SEInvalidBranchReferenceException):
    """Exception raised when an invalid ``name`` is provided."""
