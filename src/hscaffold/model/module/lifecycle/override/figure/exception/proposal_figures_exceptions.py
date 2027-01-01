from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProposalFiguresException(SEInvalidModelException):
    """Exception raised when an invalid ProposalFigures is provided."""


class SEProposalFiguresInvalidOthers(SEInvalidProposalFiguresException):
    """Exception raised when an invalid ``others`` is provided."""


class SEProposalFiguresInvalidShaped(SEInvalidProposalFiguresException):
    """Exception raised when an invalid ``shaped`` is provided."""


class SEProposalFiguresSharedTicket(SEInvalidProposalFiguresException):
    """Exception raised when a ticket is on both sides of the figures."""
