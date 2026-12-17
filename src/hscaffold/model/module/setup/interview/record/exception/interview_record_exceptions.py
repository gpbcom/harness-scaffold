from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInterviewRecordException(SEInvalidModelException):
    """Exception raised when an invalid InterviewRecord is provided."""


class SEInterviewRecordDuplicateTopic(SEInvalidInterviewRecordException):
    """Exception raised when two topics of a record share one ``id``."""


class SEInterviewRecordInvalidAiTool(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``ai_tool`` is provided."""


class SEInterviewRecordInvalidCatalogueVersion(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``catalogue_version`` is provided."""


class SEInterviewRecordInvalidConfirmation(SEInvalidInterviewRecordException):
    """Exception raised when the confirmation does not match the ``status``."""


class SEInterviewRecordInvalidConfirmedBy(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``confirmed_by`` is provided."""


class SEInterviewRecordInvalidConfirmedOn(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``confirmed_on`` is provided."""


class SEInterviewRecordInvalidProjectName(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``project_name`` is provided."""


class SEInterviewRecordInvalidStarted(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``started`` is provided."""


class SEInterviewRecordInvalidStatus(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``status`` is provided."""


class SEInterviewRecordInvalidTopics(SEInvalidInterviewRecordException):
    """Exception raised when an invalid ``topics`` is provided."""
