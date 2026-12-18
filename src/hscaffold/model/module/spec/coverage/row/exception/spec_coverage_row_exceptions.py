from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecCoverageRowException(SEInvalidModelException):
    """Exception raised when an invalid SpecCoverageRow is provided."""


class SESpecCoverageRowInvalidCoveredBy(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``covered_by`` is provided."""


class SESpecCoverageRowInvalidEvidenceLine(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``evidence_line`` is provided."""


class SESpecCoverageRowInvalidFile(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``file`` is provided."""


class SESpecCoverageRowInvalidItem(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``item`` is provided."""


class SESpecCoverageRowInvalidKind(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecCoverageRowInvalidRowLine(SEInvalidSpecCoverageRowException):
    """Exception raised when an invalid ``row_line`` is provided."""
