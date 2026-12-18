from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelProposalException(SEInvalidModelException):
    """Exception raised when an invalid PanelProposal is provided."""


class SEPanelProposalInvalidOptions(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``options`` is provided."""


class SEPanelProposalInvalidQuestion(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``question`` is provided."""


class SEPanelProposalInvalidReason(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEPanelProposalInvalidRole(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``role`` is provided."""


class SEPanelProposalInvalidTechnique(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``technique`` is provided."""


class SEPanelProposalInvalidTopicId(SEInvalidPanelProposalException):
    """Exception raised when an invalid ``topic_id`` is provided."""


class SEPanelProposalNoAuthor(SEInvalidPanelProposalException):
    """Exception raised when a proposal has neither or both of ``role`` and ``technique``."""


class SEPanelProposalOptionOrder(SEInvalidPanelProposalException):
    """Exception raised when several options are recommended or the recommended one is not first."""
