from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRequiredChangeSetException(SEInvalidModelException):
    """Exception raised when an invalid RequiredChangeSet is provided."""


class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException):
    """Exception raised when two changes of the set write the same path."""


class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException):
    """Exception raised when an invalid ``changes`` is provided."""
