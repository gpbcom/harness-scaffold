from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Dict, Optional, Tuple, Union

# First-party imports
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.models.json_types import JsonTypes


@dataclass(frozen=True)
class CheckEntry:
    """One check of the done check's verdict file (REQ-T06-12).

    Attributes:
        name (str): The check's name.
        command (str): The command line that ran it.
        exit_code (Optional[int]): Its exit code, or ``None`` when it did not finish.
        status (CheckStatus): Its status.
        output (str): The path of its full output, relative to the repository, in POSIX form, or ``""`` when none.
        reason (str): Why it was skipped or timed out, or ``""``.
        failures (Tuple[Dict[str, Union[str, bool]], ...]): Its failures, each with ``check``, ``file``, ``detail``
            and ``environment``.
        started (str): When its command started, in local time with its offset, or ``""`` for a check with no command.
        ended (str): When its command ended, or ``""``.
        duration_s (Optional[float]): How long its command ran, in seconds, or ``None``.
    """

    name: str
    command: str
    exit_code: Optional[int]
    status: CheckStatus
    output: str
    reason: str = ""
    failures: Tuple[Dict[str, Union[str, bool]], ...] = ()
    started: str = ""
    ended: str = ""
    duration_s: Optional[float] = None

    @property
    def passed(self) -> bool:
        """Tell whether the check passed.

        Returns:
            bool: ``True`` only when the status is ``CheckStatus.PASSED``.
        """
        return self.status == CheckStatus.PASSED

    def to_json(self) -> JsonTypes.Object:
        """Write the entry as a JSON object.

        Returns:
            JsonTypes.Object: The entry, with its status as its value string, and its times when its command ran.
        """
        written: JsonTypes.Object = {
            "name": self.name,
            "command": self.command,
            "exit_code": self.exit_code,
            "status": self.status.value,
            "output": self.output,
            "reason": self.reason,
            "failures": [dict(failure) for failure in self.failures],
        }
        if self.duration_s is not None:
            written.update(started=self.started, ended=self.ended, duration_s=self.duration_s)
        return written
