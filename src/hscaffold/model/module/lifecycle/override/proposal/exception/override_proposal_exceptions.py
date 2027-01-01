from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOverrideProposalException(SEInvalidModelException):
    """Exception raised when an invalid OverrideProposal is provided."""


class SEOverrideProposalInvalidBase(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``base`` is provided."""


class SEOverrideProposalInvalidBranch(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEOverrideProposalInvalidDifference(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``difference`` is provided."""


class SEOverrideProposalInvalidFigures(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``figures`` is provided."""


class SEOverrideProposalInvalidHash(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEOverrideProposalInvalidIssueUrl(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``issue_url`` is provided."""


class SEOverrideProposalInvalidLevel(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``level`` is provided."""


class SEOverrideProposalInvalidRepository(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``repository`` is provided."""


class SEOverrideProposalInvalidSource(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``source`` is provided."""


class SEOverrideProposalInvalidTarget(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``target`` is provided."""


class SEOverrideProposalInvalidText(SEInvalidOverrideProposalException):
    """Exception raised when an invalid ``text`` is provided."""


class SEOverrideProposalLevelMismatch(SEInvalidOverrideProposalException):
    """Exception raised when the base, branch or issue address do not fit the level."""
