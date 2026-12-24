from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class PlannedCommand(NamedTuple):
    """One command a contender runs at one step.

    Attributes:
        step (str): The step of the catalogue the command belongs to.
        kind (str): ``command``, a program run as is, or ``agent``, a call that reaches the AI tool.
        arguments (List[str]): The program then its arguments, with their placeholders left in.
        interventions (int): The person's answers or approvals the command stands for.
    """

    step: str
    kind: str
    arguments: List[str]
    interventions: int
