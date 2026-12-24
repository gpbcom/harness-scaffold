from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAdoptOptionsException(SEInvalidModelException):
    """Exception raised when an invalid AdoptOptions is provided."""


class SEAdoptOptionsInvalidAssumeYes(SEInvalidAdoptOptionsException):
    """Exception raised when an invalid ``assume_yes`` is provided."""


class SEAdoptOptionsInvalidDryRun(SEInvalidAdoptOptionsException):
    """Exception raised when an invalid ``dry_run`` is provided."""
