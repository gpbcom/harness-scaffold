from __future__ import annotations

# Standard library imports
from dataclasses import dataclass, field
from typing import Dict


@dataclass(frozen=True)
class ScopeVerdict:
    """What the plan says of the files of one hand-off that its task does not list (TKT-19).

    Attributes:
        added (Dict[str, str]): Each new path under a folder the task owns, with the task of the plan it is added to.
        refused (Dict[str, str]): Each path never applied, with its owner: another task of the plan, another open
            ticket, or nothing for a new path outside the task's folders.
        reasons (Dict[str, str]): Why each refused path is refused, in a few words.

    Notes:
        A path the task lists, and an existing file no task of the plan owns, are in none of them: they are applied as
        before.
    """

    added: Dict[str, str] = field(default_factory=dict)
    refused: Dict[str, str] = field(default_factory=dict)
    reasons: Dict[str, str] = field(default_factory=dict)
