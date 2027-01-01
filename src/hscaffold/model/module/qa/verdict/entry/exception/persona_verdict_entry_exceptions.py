from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPersonaVerdictEntryException(SEInvalidModelException):
    """Exception raised when an invalid PersonaVerdictEntry is provided."""


class SEPersonaVerdictEntryInvalidPersonaId(SEInvalidPersonaVerdictEntryException):
    """Exception raised when an invalid ``persona-id`` is provided."""


class SEPersonaVerdictEntryInvalidVerdict(SEInvalidPersonaVerdictEntryException):
    """Exception raised when an invalid ``verdict`` is provided."""
