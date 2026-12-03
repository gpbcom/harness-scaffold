from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class LessonStatus(StrEnum):
    """Where a lesson of the harness stands (TKT-22).

    Attributes:
        BY_DESIGN (str): Expected behaviour, recorded so that nobody "fixes" it.
        CLOSED (str): Fixed, with a test that fails without the fix and the rule that lists the test (TKT-22).
        OPEN (str): Not fixed: the next run can meet it again.
        WORKED_AROUND (str): Handled by hand or by a habit of the session, with no test or rule behind it.
    """

    BY_DESIGN = "by-design"
    CLOSED = "closed"
    OPEN = "open"
    WORKED_AROUND = "worked-around"
