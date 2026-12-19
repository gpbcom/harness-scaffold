from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecChangeProposalException(SEInvalidModelException):
    """Exception raised when an invalid SpecChangeProposal is provided."""


class SESpecChangeProposalDuplicateId(SEInvalidSpecChangeProposalException):
    """Exception raised when an ID is listed twice in a proposal."""


class SESpecChangeProposalInvalidAdded(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``added`` is provided."""


class SESpecChangeProposalInvalidBase(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``base`` is provided."""


class SESpecChangeProposalInvalidMergedAt(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``merged_at`` is provided."""


class SESpecChangeProposalInvalidModified(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``modified`` is provided."""


class SESpecChangeProposalInvalidRemoved(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``removed`` is provided."""


class SESpecChangeProposalInvalidState(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``state`` is provided."""


class SESpecChangeProposalInvalidTicket(SEInvalidSpecChangeProposalException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SESpecChangeProposalNoItem(SEInvalidSpecChangeProposalException):
    """Exception raised when a proposal changes nothing."""
