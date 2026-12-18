from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClarificationOptionException(SEInvalidModelException):
    """Exception raised when an invalid ClarificationOption is provided."""


class SEClarificationOptionFreeWithEdit(SEInvalidClarificationOptionException):
    """Exception raised when a free option carries an edit."""


class SEClarificationOptionInvalidEdit(SEInvalidClarificationOptionException):
    """Exception raised when an invalid ``edit`` is provided."""


class SEClarificationOptionInvalidFree(SEInvalidClarificationOptionException):
    """Exception raised when an invalid ``free`` is provided."""


class SEClarificationOptionInvalidLabel(SEInvalidClarificationOptionException):
    """Exception raised when an invalid ``label`` is provided."""


class SEClarificationOptionInvalidReason(SEInvalidClarificationOptionException):
    """Exception raised when an invalid ``reason`` is provided."""
