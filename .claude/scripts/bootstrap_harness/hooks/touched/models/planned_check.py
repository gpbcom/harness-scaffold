from __future__ import annotations

# Standard library imports
from typing import Dict, List, NamedTuple


class PlannedCheck(NamedTuple):
    """One command the SubagentStop hook runs on a worker's changes (TKT-13).

    Attributes:
        name (str): The name of the check, its rule's ``name`` with the captured groups put in.
        argv (List[str]): The command line, run from the root of the tree checked.
        env (Dict[str, str]): The variables it adds to the environment.
        classify (str): The classifier of its failures (``pytest``, ``pytest-collect``, ``typescript``,
            ``mypy``), or empty.
    """

    name: str
    argv: List[str]
    env: Dict[str, str]
    classify: str
