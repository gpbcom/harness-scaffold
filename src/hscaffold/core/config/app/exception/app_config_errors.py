from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEAppConfigError(SEError):
    """Base class for every error raised while reading app.yaml."""


class SEAppConfigSectionMissing(SEAppConfigError):
    """Raised when a section of app.yaml does not exist under the keys asked."""


class SEAppConfigUnreadable(SEAppConfigError):
    """Raised when app.yaml is missing, cannot be read or is not valid YAML."""
