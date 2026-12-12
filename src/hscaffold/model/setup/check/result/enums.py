from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckStatus(StrEnum):
    """The outcome of one machine check of the wizard.

    Attributes:
        FAIL (str): The check failed.
        OK (str): The check passed.
        WARN (str): The check found something worth a warning.
    """

    FAIL = "fail"
    OK = "ok"
    WARN = "warn"
