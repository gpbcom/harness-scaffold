from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAdoptionReportException(SEInvalidModelException):
    """Exception raised when an invalid AdoptionReport is provided."""


class SEAdoptionReportHoldsSecret(SEInvalidAdoptionReportException):
    """Exception raised when a text of the report holds a secret."""


class SEAdoptionReportInvalidBackups(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``backups`` is provided."""


class SEAdoptionReportInvalidClashes(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``clashes`` is provided."""


class SEAdoptionReportInvalidCounts(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``counts`` is provided."""


class SEAdoptionReportInvalidDoctor(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``doctor`` is provided."""


class SEAdoptionReportInvalidFailure(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``failure`` is provided."""


class SEAdoptionReportInvalidFinishedAt(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``finished_at`` is provided."""


class SEAdoptionReportInvalidInstalled(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``installed`` is provided."""


class SEAdoptionReportInvalidNotRead(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``not_read`` is provided."""


class SEAdoptionReportInvalidOutcome(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEAdoptionReportInvalidProjectRoot(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``project_root`` is provided."""


class SEAdoptionReportInvalidRules(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``rules`` is provided."""


class SEAdoptionReportInvalidRunId(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``run_id`` is provided."""


class SEAdoptionReportInvalidScan(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``scan`` is provided."""


class SEAdoptionReportInvalidStartedAt(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``started_at`` is provided."""


class SEAdoptionReportInvalidTeamOwned(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``team_owned`` is provided."""


class SEAdoptionReportInvalidToolVersion(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``tool_version`` is provided."""


class SEAdoptionReportInvalidUnenforced(SEInvalidAdoptionReportException):
    """Exception raised when an invalid ``unenforced`` is provided."""
