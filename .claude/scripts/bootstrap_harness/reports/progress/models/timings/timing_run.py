from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import List

# First-party imports
from bootstrap_harness.reports.progress.models.timings.timing_step import TimingStep


@dataclass(frozen=True)
class TimingRun:
    """One workflow run that worked on a ticket.

    Attributes:
        run (str): The run identifier.
        name (str): The name of the workflow.
        phases (List[str]): The titles of its phases.
        steps (List[TimingStep]): Its steps, in journal order.
        start (float): The first moment of its steps.
        end (float): The last moment of its steps.
    """

    run: str
    name: str
    phases: List[str]
    steps: List[TimingStep]
    start: float
    end: float
