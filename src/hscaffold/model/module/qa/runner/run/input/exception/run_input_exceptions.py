from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunInputException(SEInvalidModelException):
    """Exception raised when an invalid RunInput is provided."""


class SERunInputInvalidBuild(SEInvalidRunInputException):
    """Exception raised when an invalid ``build`` is provided."""


class SERunInputInvalidFleetVersion(SEInvalidRunInputException):
    """Exception raised when an invalid ``fleet-version`` is provided."""


class SERunInputInvalidRelease(SEInvalidRunInputException):
    """Exception raised when an invalid ``release`` is provided."""


class SERunInputInvalidSeed(SEInvalidRunInputException):
    """Exception raised when an invalid ``seed`` is provided."""


class SERunInputInvalidSpecChecksum(SEInvalidRunInputException):
    """Exception raised when an invalid ``spec-checksum`` is provided."""
