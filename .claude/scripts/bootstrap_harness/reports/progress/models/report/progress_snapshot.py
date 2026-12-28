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
        working (Tuple[str, ...]): The labels of the agents of the followed run still working (🔄), empty when it
            follows none or none works.

    Notes:
        - **A quiet journal is no stall while ``working`` is not empty**: an agent inside one long tool call (a full
          test suite) writes nothing to the journal until the call ends, so ``progress.py watch`` goes on reporting.
    """

    text: str
    startable: Tuple[str, ...]
    group_ended: bool
    run_ended: bool
    working: Tuple[str, ...] = ()
