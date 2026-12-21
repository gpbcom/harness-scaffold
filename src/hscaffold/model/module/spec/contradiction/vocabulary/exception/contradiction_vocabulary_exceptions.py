from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidContradictionVocabularyException(SEInvalidModelException):
    """Exception raised when an invalid ContradictionVocabulary is provided."""


class SEContradictionVocabularyInvalidLimits(SEInvalidContradictionVocabularyException):
    """Exception raised when invalid ``limits`` are provided."""


class SEContradictionVocabularyInvalidModals(SEInvalidContradictionVocabularyException):
    """Exception raised when invalid ``modals`` are provided."""


class SEContradictionVocabularyInvalidUnits(SEInvalidContradictionVocabularyException):
    """Exception raised when invalid ``units`` are provided."""
