from __future__ import annotations

# Standard library imports
import fcntl
from pathlib import Path
from typing import Callable, Dict, List, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.lock.home_lock import HomeLock
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class MovingDevelopLocks(LockRebuilder):
    """The rebuild of the locks and graphs of a finish, during which ``develop`` moves on the remote, once.

    T5.22's finish drew its graphs for 21 minutes, between its check of ``origin/develop`` and its commit, while #388
    and #389 merged: this stand-in runs ``move`` at its first call made under the main checkout's ``finish.lock``, then
    rebuilds as the real one does. The calls made before the lock, which draw the graphs first (L-142), move nothing.
    """

    def __init__(self, notes: List[str], move: Callable[[], str]) -> None:
        super().__init__(notes)
        self.move = move
        self.moved: List[str] = []

    def _under_the_lock(self, home: Path) -> bool:
        path = TicketGit().common_dir(home) / TicketStates.STATE_FOLDER / HomeLock.SHARED_LOCK
        if not path.is_file():
            return False
        with path.open("a", encoding="utf-8") as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            fcntl.flock(handle, fcntl.LOCK_UN)
        return False

    def rebuilt_locks(self, home: Path, paths: List[str]) -> Tuple[Dict[str, bytes], List[str]]:
        if not self.moved and self._under_the_lock(home):
            self.moved.append(self.move())
        return super().rebuilt_locks(home, paths)
