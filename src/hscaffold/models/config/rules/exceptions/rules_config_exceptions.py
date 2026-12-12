from __future__ import annotations

# First-party imports
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException


class SEInvalidRulesConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``rules``."""


class SERulesConfigInvalidIdPrefix(SEInvalidRulesConfigException):
    """Raised when ``rules.id-prefix`` is not upper-case letters and digits starting with a letter."""


class SERulesConfigInvalidIndexPath(SEInvalidRulesConfigException):
    """Raised when ``rules.index-path`` is not a relative path inside the repository."""


class SERulesConfigInvalidPagesDir(SEInvalidRulesConfigException):
    """Raised when ``rules.pages-dir`` is not a relative path inside the repository."""


class SERulesConfigInvalidRegistryPath(SEInvalidRulesConfigException):
    """Raised when ``rules.registry-path`` is not a relative path inside the repository."""


class SERulesConfigInvalidStatementLinesMax(SEInvalidRulesConfigException):
    """Raised when ``rules.statement-lines-max`` is not an integer within its bounds."""
