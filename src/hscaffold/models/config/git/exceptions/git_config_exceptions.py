from __future__ import annotations

# First-party imports
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException


class SEInvalidGitConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the git section of harness.yaml."""


class SEGitConfigInvalidDevelopmentBranch(SEInvalidGitConfigException):
    """Raised when the ``git.development-branch`` of harness.yaml is invalid."""


class SEGitConfigInvalidHost(SEInvalidGitConfigException):
    """Raised when the ``git.host`` of harness.yaml is invalid."""


class SEGitConfigInvalidMainBranch(SEInvalidGitConfigException):
    """Raised when the ``git.main-branch`` of harness.yaml is invalid."""


class SEGitConfigSameBranches(SEInvalidGitConfigException):
    """Raised when the main and development branches of harness.yaml are the same."""
