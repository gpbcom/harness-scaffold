from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseRecordException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseRecord is provided."""


class SEReleaseRecordInvalidArtefacts(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``artefacts`` is provided."""


class SEReleaseRecordInvalidBranch(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEReleaseRecordInvalidCommit(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``from_commit`` is provided."""


class SEReleaseRecordInvalidDefinition(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``definition`` is provided."""


class SEReleaseRecordInvalidPath(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``notes_path``, ``report_path`` or ``raw_reports_dir`` is provided."""


class SEReleaseRecordInvalidSuites(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``suites`` is provided."""


class SEReleaseRecordInvalidTag(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``tag`` is provided."""


class SEReleaseRecordInvalidVerdict(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``verdict`` is provided."""


class SEReleaseRecordInvalidVersion(SEInvalidReleaseRecordException):
    """Exception raised when an invalid ``version`` is provided."""
