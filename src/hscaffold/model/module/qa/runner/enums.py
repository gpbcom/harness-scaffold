from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class IncidentReason(StrEnum):
    """Reason why a run was aborted for a breach of isolation.

    Attributes:
        CANARY_FOUND: A canary of the code was found in what the fleet read or wrote.
        CHECKSUM_MISMATCH: The checksum of the specifications changed during the run.
        CODE_FILE: A code file was found in the folder of the fleet.
    """

    CANARY_FOUND = "canary-found"
    CHECKSUM_MISMATCH = "checksum-mismatch"
    CODE_FILE = "code-file"


@unique
class RunStatus(StrEnum):
    """Status of one run of the fleet.

    Attributes:
        ABORTED_ENV: The run stopped because the test environment was not usable.
        ABORTED_ISOLATION: The run stopped because the isolation was breached.
        COMPLETED: The run ended and wrote its verdict.
        RUNNING: The run is in progress.
    """

    ABORTED_ENV = "aborted-env"
    ABORTED_ISOLATION = "aborted-isolation"
    COMPLETED = "completed"
    RUNNING = "running"
