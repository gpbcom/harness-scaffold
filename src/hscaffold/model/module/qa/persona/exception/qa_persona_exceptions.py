from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidQaPersonaException(SEInvalidModelException):
    """Exception raised when an invalid QaPersona is provided."""


class SEQaPersonaInvalidDevice(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``device`` is provided."""


class SEQaPersonaInvalidHabits(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``habits`` is provided."""


class SEQaPersonaInvalidId(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``id`` is provided."""


class SEQaPersonaInvalidKind(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEQaPersonaInvalidLanguage(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``language`` is provided."""


class SEQaPersonaInvalidNeverDoes(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``never-does`` is provided."""


class SEQaPersonaInvalidPriority(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``priority`` is provided."""


class SEQaPersonaInvalidSkill(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``skill`` is provided."""


class SEQaPersonaInvalidSpecName(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``spec-name`` is provided."""


class SEQaPersonaInvalidSpecRefs(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``spec-refs`` is provided."""


class SEQaPersonaInvalidStatus(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``status`` is provided."""


class SEQaPersonaInvalidSurfaces(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``surfaces`` is provided."""


class SEQaPersonaInvalidVocabulary(SEInvalidQaPersonaException):
    """Exception raised when an invalid ``vocabulary`` is provided."""


class SEQaPersonaUnknownSpecRef(SEInvalidQaPersonaException):
    """Exception raised when a ``spec-refs`` ID is absent from the known IDs."""
