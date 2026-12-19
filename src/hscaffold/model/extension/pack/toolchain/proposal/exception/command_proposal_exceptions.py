from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCommandProposalException(SEInvalidModelException):
    """Exception raised when an invalid CommandProposal is provided."""


class SECommandProposalInvalidCommand(SEInvalidCommandProposalException):
    """Exception raised when an invalid ``command`` is provided."""


class SECommandProposalInvalidFile(SEInvalidCommandProposalException):
    """Exception raised when an invalid ``file`` is provided."""


class SECommandProposalInvalidLine(SEInvalidCommandProposalException):
    """Exception raised when an invalid ``line`` is provided."""


class SECommandProposalInvalidName(SEInvalidCommandProposalException):
    """Exception raised when an invalid ``name`` is provided."""


class SECommandProposalInvalidWorkingFolder(SEInvalidCommandProposalException):
    """Exception raised when an invalid ``working_folder`` is provided."""
