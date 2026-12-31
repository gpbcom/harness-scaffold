from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackLicenceException(SEInvalidModelException):
    """Exception raised when an invalid PackLicence is provided."""


class SEPackLicenceInvalidText(SEInvalidPackLicenceException):
    """Exception raised when an invalid ``text`` is provided."""
