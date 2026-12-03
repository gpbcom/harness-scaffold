from __future__ import annotations


class SEReportSourceFailed(RuntimeError):
    """Raised when a source of the progress report (a command, a file of the system) gives no answer."""
