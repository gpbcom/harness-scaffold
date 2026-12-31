from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackPreviewException(SEInvalidModelException):
    """Exception raised when an invalid PackPreview is provided."""


class SEPackPreviewInvalidCheckout(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``checkout`` is provided."""


class SEPackPreviewInvalidFiles(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``files`` is provided."""


class SEPackPreviewInvalidHomepage(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``homepage`` is provided."""


class SEPackPreviewInvalidLicenceChanged(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``licence_changed`` is provided."""


class SEPackPreviewInvalidPin(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``pin`` is provided."""


class SEPackPreviewInvalidPreviousLicence(SEInvalidPackPreviewException):
    """Exception raised when an invalid ``previous_licence`` is provided."""
