from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidGitConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the git section of harness.yaml."""


class SEGitConfigInvalidAutomergeLabel(SEInvalidGitConfigException):
    """Raised when the ``git.automerge-label`` of harness.yaml is invalid."""


class SEGitConfigInvalidDevelopmentBranch(SEInvalidGitConfigException):
    """Raised when the ``git.development-branch`` of harness.yaml is invalid."""


class SEGitConfigInvalidHost(SEInvalidGitConfigException):
    """Raised when the ``git.host`` of harness.yaml is invalid."""


class SEGitConfigInvalidMainBranch(SEInvalidGitConfigException):
    """Raised when the ``git.main-branch`` of harness.yaml is invalid."""


class SEGitConfigInvalidPipeline(SEInvalidGitConfigException):
    """Raised when the ``git.pipeline`` of harness.yaml is invalid."""


class SEGitConfigInvalidRebaseAfterMerge(SEInvalidGitConfigException):
    """Exception raised when an invalid ``rebase-after-merge`` is provided."""


class SEGitConfigInvalidRepository(SEInvalidGitConfigException):
    """Raised when the ``git.repository`` of harness.yaml is invalid."""


class SEGitConfigInvalidSite(SEInvalidGitConfigException):
    """Raised when the ``git.site`` of harness.yaml is invalid."""


class SEGitConfigInvalidTestShards(SEInvalidGitConfigException):
    """Raised when the ``git.test-shards`` of harness.yaml is invalid."""


class SEGitConfigSameBranches(SEInvalidGitConfigException):
    """Raised when the main and development branches of harness.yaml are the same."""
