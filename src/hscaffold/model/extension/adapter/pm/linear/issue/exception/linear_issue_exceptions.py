from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssue is provided."""


class SELinearIssueInvalidAssignee(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``assignee`` is provided."""


class SELinearIssueInvalidDescription(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``description`` is provided."""


class SELinearIssueInvalidId(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearIssueInvalidIdentifier(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``identifier`` is provided."""


class SELinearIssueInvalidInverseRelations(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``inverse_relations`` is provided."""


class SELinearIssueInvalidLabels(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``labels`` is provided."""


class SELinearIssueInvalidParent(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``parent`` is provided."""


class SELinearIssueInvalidPriority(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``priority`` is provided."""


class SELinearIssueInvalidProject(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``project`` is provided."""


class SELinearIssueInvalidState(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``state`` is provided."""


class SELinearIssueInvalidTitle(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``title`` is provided."""


class SELinearIssueInvalidUrl(SEInvalidLinearIssueException):
    """Exception raised when an invalid ``url`` is provided."""
