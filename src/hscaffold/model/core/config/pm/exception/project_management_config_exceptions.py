from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidProjectManagementConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``project-management``."""


class SEProjectManagementConfigInvalidProject(SEInvalidProjectManagementConfigException):
    """Raised when ``project-management.project`` is invalid."""


class SEProjectManagementConfigInvalidSite(SEInvalidProjectManagementConfigException):
    """Raised when ``project-management.site`` is invalid."""


class SEProjectManagementConfigInvalidTool(SEInvalidProjectManagementConfigException):
    """Raised when ``project-management.tool`` is invalid."""
