from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunSnapshotException(SEInvalidModelException):
    """Exception raised when an invalid RunSnapshot is provided."""


class SERunSnapshotIntegratedAboveTasks(SEInvalidRunSnapshotException):
    """Exception raised when more tasks are integrated than there are."""


class SERunSnapshotInvalidAgents(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``agents`` is provided."""


class SERunSnapshotInvalidElapsed(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``elapsed_s`` is provided."""


class SERunSnapshotInvalidIntegrated(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``integrated`` is provided."""


class SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``stopped`` is provided."""


class SERunSnapshotInvalidTasks(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``tasks`` is provided."""


class SERunSnapshotInvalidTicketId(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``ticket_id`` is provided."""


class SERunSnapshotInvalidTitle(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``title`` is provided."""


class SERunSnapshotInvalidWave(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``wave`` is provided."""


class SERunSnapshotInvalidWaves(SEInvalidRunSnapshotException):
    """Exception raised when an invalid ``waves`` is provided."""


class SERunSnapshotWaveAboveWaves(SEInvalidRunSnapshotException):
    """Exception raised when the wave is above the number of waves."""
