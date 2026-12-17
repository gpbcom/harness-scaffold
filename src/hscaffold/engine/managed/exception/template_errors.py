from __future__ import annotations

from hscaffold.core.exception import SEError


class SETemplateError(SEError):
    """Base class for every error raised while finding or rendering a template."""


class SETemplateNotFound(SETemplateError):
    """Raised when no template given holds the template id asked for."""


class SETemplateVariableInvalid(SETemplateError):
    """Raised when a template variable holds a mapping or a list, not a scalar."""


class SETemplateVariableMissing(SETemplateError):
    """Raised when a template variable is not in the configuration."""
