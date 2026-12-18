from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CommandOutcome(StrEnum):
    """How a command ended.

    Attributes:
        FAILED (str): The command ran and failed.
        OK (str): The command ran and succeeded.
        REFUSED (str): The command refused to run.
    """

    FAILED = "failed"
    OK = "ok"
    REFUSED = "refused"


@unique
class SystemFamily(StrEnum):
    """The family of operating system the engine runs on.

    Attributes:
        LINUX (str): Linux.
        MACOS (str): macOS.
        OTHER (str): Any other system.
        WINDOWS (str): Windows.
    """

    LINUX = "linux"
    MACOS = "macos"
    OTHER = "other"
    WINDOWS = "windows"


@unique
class TelemetryConsent(StrEnum):
    """The answer a person gave to the telemetry question.

    Attributes:
        GRANTED (str): The person agreed to share usage data.
        REFUSED (str): The person refused to share usage data.
    """

    GRANTED = "granted"
    REFUSED = "refused"
