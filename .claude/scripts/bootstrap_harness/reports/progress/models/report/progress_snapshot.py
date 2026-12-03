from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class ProgressSnapshot:
    """One progress report and what the watch that printed it needs to decide whether to go on (TKT-9).

    Attributes:
        text (str): The report, as one Markdown block.
        startable (Tuple[str, ...]): The approved tickets of the milestone that may start now.
        group_ended (bool): Whether the milestone's group is merged or waits for the person.
        run_ended (bool): Whether the run the report follows has ended, false when it follows none.
    """

    text: str
    startable: Tuple[str, ...]
    group_ended: bool
    run_ended: bool
