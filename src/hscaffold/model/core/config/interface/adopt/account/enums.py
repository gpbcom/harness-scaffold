from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AccountKind(StrEnum):
    """What kind of account an entry of ``gui.adopt.accounts`` is.

    Attributes:
        REAL: An account marked real.
        TEST: A test account.
    """

    REAL = "real"
    TEST = "test"
