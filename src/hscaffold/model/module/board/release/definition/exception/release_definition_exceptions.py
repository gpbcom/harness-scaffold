from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseDefinitionException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseDefinition is provided."""


class SEReleaseDefinitionInvalidArtefacts(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``artefacts`` is provided."""


class SEReleaseDefinitionInvalidLine(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``line`` is provided."""


class SEReleaseDefinitionInvalidName(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``name`` is provided."""


class SEReleaseDefinitionInvalidStep(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``step`` is provided."""


class SEReleaseDefinitionInvalidStepKind(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``step_kind`` is provided."""


class SEReleaseDefinitionInvalidVersion(SEInvalidReleaseDefinitionException):
    """Exception raised when an invalid ``version`` is provided."""


class SEReleaseDefinitionMixedStep(SEInvalidReleaseDefinitionException):
    """Exception raised when the IDs of ``step`` do not match ``step_kind``."""
