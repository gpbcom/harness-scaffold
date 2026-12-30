from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidRulesConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``rules``."""


class SERulesConfigInvalidBudget(SEInvalidRulesConfigException):
    """Raised when ``rules.budget`` is not a mapping."""


class SERulesConfigInvalidDir(SEInvalidRulesConfigException):
    """Raised when ``rules.dir`` is not a relative path inside the repository."""


class SERulesConfigInvalidHooks(SEInvalidRulesConfigException):
    """Raised when ``rules.hooks`` is not a mapping."""


class SERulesConfigInvalidIdPrefix(SEInvalidRulesConfigException):
    """Raised when ``rules.id-prefix`` is not upper-case letters and digits starting with a letter."""


class SERulesConfigInvalidIndexPath(SEInvalidRulesConfigException):
    """Raised when ``rules.index-path`` is not a relative path inside the repository."""


class SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException):
    """Raised when ``rules.lessons-file`` is not a relative path inside the repository."""


class SERulesConfigInvalidPacks(SEInvalidRulesConfigException):
    """Raised when ``rules.packs`` is not a list of valid packs with distinct names."""


class SERulesConfigInvalidPagesDir(SEInvalidRulesConfigException):
    """Raised when ``rules.pages-dir`` is not a relative path inside the repository."""


class SERulesConfigInvalidRegistryPath(SEInvalidRulesConfigException):
    """Raised when ``rules.registry-path`` is not a relative path inside the repository."""


class SERulesConfigInvalidStatementLinesMax(SEInvalidRulesConfigException):
    """Raised when ``rules.statement-lines-max`` is not an integer within its bounds."""


class SERulesConfigInvalidStartSeverity(SEInvalidRulesConfigException):
    """Raised when ``rules.start-severity`` is neither ``warning`` nor ``error``."""
