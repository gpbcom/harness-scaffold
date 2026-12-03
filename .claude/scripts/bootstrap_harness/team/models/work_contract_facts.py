from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Dict, List

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


@dataclass(frozen=True)
class WorkContractFacts:
    """What a worker needs from an approved work contract.

    Attributes:
        path (str): The contract file.
        version (JsonTypes.Value): The version of the contract.
        starting_commit (str): The full sha of the starting commit.
        ownership (Dict[str, List[str]]): The files of each role.
        tasks (Dict[str, List[str]]): The task IDs of each role with tasks.
        required_checks (Dict[str, List[str]]): The required checks of each role with tasks.
    """

    path: str
    version: JsonTypes.Value
    starting_commit: str
    ownership: Dict[str, List[str]]
    tasks: Dict[str, List[str]]
    required_checks: Dict[str, List[str]]
