from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``project-management.columns``."""


class SEProjectManagementColumnsConfigInvalidBacklog(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.backlog`` is invalid."""


class SEProjectManagementColumnsConfigInvalidDone(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.done`` is invalid."""


class SEProjectManagementColumnsConfigInvalidInReview(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.in-review`` is invalid."""


class SEProjectManagementColumnsConfigInvalidPlanned(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.planned`` is invalid."""


class SEProjectManagementColumnsConfigInvalidReady(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.ready`` is invalid."""


class SEProjectManagementColumnsConfigInvalidRunning(SEInvalidProjectManagementColumnsConfigException):
    """Raised when ``project-management.columns.running`` is invalid."""
