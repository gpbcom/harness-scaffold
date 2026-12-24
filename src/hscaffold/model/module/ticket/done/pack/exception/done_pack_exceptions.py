from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDonePackException(SEInvalidModelException):
    """Exception raised when an invalid DonePack is provided."""


class SEDonePackInvalidPack(SEInvalidDonePackException):
    """Exception raised when an invalid ``pack`` is provided."""


class SEDonePackInvalidSteps(SEInvalidDonePackException):
    """Exception raised when an invalid ``steps`` is provided."""


class SEDonePackStepMismatch(SEInvalidDonePackException):
    """Exception raised when a step belongs to another pack."""
