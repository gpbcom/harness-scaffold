from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ConfirmAnswer(StrEnum):
    """Answer of a confirmation.

    Attributes:
        NO: The person refused.
        UNATTENDED: Nobody could answer, so the unattended outcome applies.
        YES: The person agreed.
    """

    NO = "no"
    UNATTENDED = "unattended"
    YES = "yes"
