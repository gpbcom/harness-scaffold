from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDataModelDraftException(SEInvalidModelException):
    """Exception raised when an invalid DataModelDraft is provided."""


class SEDataModelDraftDuplicateEntity(SEInvalidDataModelDraftException):
    """Exception raised when two entities of a draft share one name ignoring case."""


class SEDataModelDraftInvalidEntities(SEInvalidDataModelDraftException):
    """Exception raised when an invalid ``entities`` is provided."""
