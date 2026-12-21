from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMockupException(SEInvalidModelException):
    """Exception raised when an invalid Mockup is provided."""


class SEMockupInvalidDevice(SEInvalidMockupException):
    """Exception raised when an invalid ``device`` is provided."""


class SEMockupInvalidGeneratedBy(SEInvalidMockupException):
    """Exception raised when an invalid ``generated_by`` is provided."""


class SEMockupInvalidInterface(SEInvalidMockupException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEMockupInvalidPath(SEInvalidMockupException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMockupInvalidPersona(SEInvalidMockupException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEMockupInvalidScreen(SEInvalidMockupException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEMockupInvalidSources(SEInvalidMockupException):
    """Exception raised when an invalid ``sources`` is provided."""


class SEMockupInvalidState(SEInvalidMockupException):
    """Exception raised when an invalid ``state`` is provided."""
