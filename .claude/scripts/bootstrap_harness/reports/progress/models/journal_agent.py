from __future__ import annotations

# Standard library imports
from dataclasses import dataclass

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


@dataclass(frozen=True)
class JournalAgent:
    """One agent of a workflow, as its journal tells it.

    Attributes:
        label (JsonTypes.Value): The label the workflow gave it.
        phase (JsonTypes.Value): The phase it works in.
        agent_id (JsonTypes.Value): The identifier of its transcript.
        done (bool): Whether its result came back.
        result (JsonTypes.Value): Its result, ``None`` until it is done.
    """

    label: JsonTypes.Value
    phase: JsonTypes.Value
    agent_id: JsonTypes.Value
    done: bool
    result: JsonTypes.Value
