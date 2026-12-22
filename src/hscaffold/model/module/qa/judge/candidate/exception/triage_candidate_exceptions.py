from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTriageCandidateException(SEInvalidModelException):
    """Exception raised when an invalid TriageCandidate is provided."""


class SETriageCandidateInvalidEvidence(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SETriageCandidateInvalidId(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``id`` is provided."""


class SETriageCandidateInvalidIntermittent(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``intermittent`` is provided."""


class SETriageCandidateInvalidPersona(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``persona`` is provided."""


class SETriageCandidateInvalidReproduced(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``reproduced`` is provided."""


class SETriageCandidateInvalidScenario(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``scenario`` is provided."""


class SETriageCandidateInvalidSeverity(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``severity`` is provided."""


class SETriageCandidateInvalidSource(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``source`` is provided."""


class SETriageCandidateInvalidSpecRefs(SEInvalidTriageCandidateException):
    """Exception raised when an invalid ``spec_refs`` is provided."""


class SETriageCandidateNoScenario(SEInvalidTriageCandidateException):
    """Exception raised when a reproduced candidate has no ``scenario``."""


class SETriageCandidateNotReproduced(SEInvalidTriageCandidateException):
    """Exception raised when an intermittent candidate is not ``reproduced``."""
