from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple


class WorkflowMeta(NamedTuple):
    """What a workflow's script says about itself.

    Attributes:
        name (str): The name of the workflow, ``workflow`` when its script is not found.
        phases (List[str]): The titles of its phases, in order.
    """

    name: str
    phases: List[str]
