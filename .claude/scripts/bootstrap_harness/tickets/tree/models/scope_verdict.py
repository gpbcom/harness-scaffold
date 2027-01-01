from __future__ import annotations

# Standard library imports
from dataclasses import dataclass, field
from typing import Dict


@dataclass(frozen=True)
class ScopeVerdict:
    """What the plan says of the files of one hand-off that its task does not list (TKT-19).

    Attributes:
        added (Dict[str, str]): Each new path under a folder the task owns, with the task of the plan it is added to.
        refused (Dict[str, str]): Each path that refuses the whole hand-off, with its owner: another task of the plan
            for a path new in the ticket, another open ticket, or nothing for a new path outside the task's folders.
        sent (Dict[str, str]): Each existing file another task of the plan owns, with that task: never applied, and
            sent to its owner, while the rest of the hand-off is applied (L-69).
        reasons (Dict[str, str]): Why each refused or sent path is not applied, in a few words.
        behind (Dict[str, str]): Each refused path that ``origin/develop`` changed after the shared branch's base, with
            that reference: the shared branch lacks develop's version, and is refreshed onto it (TKT-16).
        tests_only (Dict[str, str]): Each refused path that is no test, asked for a test-writer, with the tasks of the
            plan whose folder holds it, joined by ``, `` (TKT-4).
        held (Dict[str, str]): Each refused path another open ticket holds, with that ticket (TKT-16): ``adopt`` judges
            it before any guard, so that a guard test another ticket holds is never taken for this ticket's (L-221).

    Notes:
        A path the task lists, and an existing file no task of the plan owns, are in none of them: they are applied as
        before. A guard test no task owns (``GuardTests``) is refused, new or not (TKT-19), and so is a document of
        the ticket (``PLAN.md``...) its task does not list (TKT-11), a file ``origin/develop`` changed after the shared
        branch's base (TKT-16), and a file that is no test, for a test-writer (TKT-4).
    """

    added: Dict[str, str] = field(default_factory=dict)
    refused: Dict[str, str] = field(default_factory=dict)
    sent: Dict[str, str] = field(default_factory=dict)
    reasons: Dict[str, str] = field(default_factory=dict)
    behind: Dict[str, str] = field(default_factory=dict)
    tests_only: Dict[str, str] = field(default_factory=dict)
    held: Dict[str, str] = field(default_factory=dict)
