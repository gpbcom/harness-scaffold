from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAddProjectItemAnswerException(SEInvalidModelException):
    """Exception raised when an invalid AddProjectItemAnswer is provided."""


class SEAddProjectItemAnswerInvalidAddProjectV2ItemById(SEInvalidAddProjectItemAnswerException):
    """Exception raised when an invalid ``add_project_v2_item_by_id`` is provided."""
