from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMockupResultException(SEInvalidModelException):
    """Exception raised when an invalid MockupResult is provided."""


class SEMockupResultInvalidDevice(SEInvalidMockupResultException):
    """Exception raised when an invalid ``device`` is provided."""


class SEMockupResultInvalidMessage(SEInvalidMockupResultException):
    """Exception raised when an invalid ``message`` is provided."""


class SEMockupResultInvalidOutcome(SEInvalidMockupResultException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEMockupResultInvalidPath(SEInvalidMockupResultException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMockupResultInvalidPersona(SEInvalidMockupResultException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEMockupResultInvalidScreen(SEInvalidMockupResultException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEMockupResultInvalidState(SEInvalidMockupResultException):
    """Exception raised when an invalid ``state`` is provided."""
