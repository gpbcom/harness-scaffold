from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidUntrustedBriefsException(SEInvalidModelException):
    """Exception raised when an invalid UntrustedBriefs is provided."""


class SEUntrustedBriefsInvalidTemplates(SEInvalidUntrustedBriefsException):
    """Exception raised when an invalid ``templates`` is provided."""


class SEUntrustedTemplateInvalidFields(SEInvalidUntrustedBriefsException):
    """Exception raised when an invalid ``fields`` is provided."""


class SEUntrustedTemplateInvalidPath(SEInvalidUntrustedBriefsException):
    """Exception raised when an invalid ``path`` is provided."""
