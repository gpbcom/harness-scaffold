from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackPinException(SEInvalidModelException):
    """Exception raised when an invalid PackPin is provided."""


class SEPackPinInvalidBase(SEInvalidPackPinException):
    """Exception raised when an invalid ``base`` is provided."""


class SEPackPinInvalidEngine(SEInvalidPackPinException):
    """Exception raised when an invalid ``engine`` is provided."""


class SEPackPinInvalidHash(SEInvalidPackPinException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEPackPinInvalidIndex(SEInvalidPackPinException):
    """Exception raised when an invalid ``index`` is provided."""


class SEPackPinInvalidKind(SEInvalidPackPinException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPackPinInvalidLicence(SEInvalidPackPinException):
    """Exception raised when an invalid ``licence`` is provided."""


class SEPackPinInvalidName(SEInvalidPackPinException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackPinInvalidPrevious(SEInvalidPackPinException):
    """Exception raised when an invalid ``previous`` is provided."""


class SEPackPinInvalidSignature(SEInvalidPackPinException):
    """Exception raised when an invalid ``signature`` is provided."""


class SEPackPinInvalidSource(SEInvalidPackPinException):
    """Exception raised when an invalid ``source`` is provided."""


class SEPackPinInvalidVersion(SEInvalidPackPinException):
    """Exception raised when an invalid ``version`` is provided."""
