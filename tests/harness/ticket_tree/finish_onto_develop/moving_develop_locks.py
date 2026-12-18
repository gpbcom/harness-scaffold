from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder


class MovingDevelopLocks(LockRebuilder):
    """The rebuild of the locks and graphs of a finish, during which ``develop`` moves on the remote, once.

    T5.22's finish drew its graphs for 21 minutes, between its check of ``origin/develop`` and its commit, while #388
    and #389 merged: this stand-in runs ``move`` at its first call, then rebuilds as the real one does.
    """

    def __init__(self, notes: List[str], move: Callable[[], str]) -> None:
        super().__init__(notes)
        self.move = move
        self.moved: List[str] = []

    def rebuilt_locks(self, home: Path, paths: List[str]) -> Tuple[Dict[str, bytes], List[str]]:
        if not self.moved:
            self.moved.append(self.move())
        return super().rebuilt_locks(home, paths)
