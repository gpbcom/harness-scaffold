from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidShapingInputException(SEInvalidModelException):
    """Exception raised when an invalid ShapingInput is provided."""


class SEShapingInputInvalidHash(SEInvalidShapingInputException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEShapingInputInvalidKind(SEInvalidShapingInputException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEShapingInputInvalidName(SEInvalidShapingInputException):
    """Exception raised when an invalid ``name`` is provided."""


class SEShapingInputInvalidPath(SEInvalidShapingInputException):
    """Exception raised when an invalid ``path`` is provided."""


class SEShapingInputInvalidVersion(SEInvalidShapingInputException):
    """Exception raised when an invalid ``version`` is provided."""


class SEShapingInputMissingName(SEInvalidShapingInputException):
    """Exception raised when a pack or a catalogue has no ``name``."""
