from __future__ import annotations

# Standard library imports
from typing import Dict, NamedTuple, Set


class FailureOwners(NamedTuple):
    """Who holds the files a failed check names, so that a failure is sent back only to its own worker (TKT-13, TKT-19).

    Attributes:
        own (Set[str]): The worker's own files.
        other_tests (Set[str]): The test files of the ticket's other tasks.
        other_files (Set[str]): Every file of the other tasks, their tests included: in the tree the worker started
            from, not in ``HEAD``.
        open_tickets (Dict[str, str]): Each file or folder another open ticket owns, with that ticket.
    """

    own: Set[str]
    other_tests: Set[str]
    other_files: Set[str]
    open_tickets: Dict[str, str]
