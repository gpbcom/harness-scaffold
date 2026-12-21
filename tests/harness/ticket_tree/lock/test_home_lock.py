"""``HomeLock``: the main checkout's runs share ``finish.lock``, each own home has a lock of its own (TKT-16)."""

from __future__ import annotations

# Standard library imports
import fcntl
from pathlib import Path
from typing import Tuple

# First-party imports
from bootstrap_harness.tickets.tree.lock.home_lock import HomeLock
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET, git, make_repo


def homes(tmp_path: Path) -> Tuple[Path, Path]:
    """Return the main checkout on the shared branch and a ticket's own home on ``feature/<ID>``."""
    main = make_repo(tmp_path)
    git(main, "checkout", "-q", "-b", SHARED_BRANCH)
    home = main.parent / f"{main.name}-tickets" / TICKET
    git(main, "worktree", "add", "-q", "-b", f"feature/{TICKET}", str(home), "develop")
    return main, home


def is_free(path: Path) -> bool:
    """Tell whether another run could take a lock now: ``flock`` conflicts between two opens, in one process too."""
    with path.open("a", encoding="utf-8") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        fcntl.flock(handle, fcntl.LOCK_UN)
        return True


class TestHomeLock:
    def test_the_main_checkout_holds_the_shared_lock_and_an_own_home_its_own(self, tmp_path: Path) -> None:
        main, home = homes(tmp_path)
        lock = HomeLock()
        assert lock.path(main) == main / ".git" / "erp" / HomeLock.SHARED_LOCK
        assert lock.path(home) == main / ".git" / "erp" / f"finish-{TICKET}.lock"

    def test_a_run_in_an_own_home_leaves_the_shared_lock_free(self, tmp_path: Path) -> None:
        main, home = homes(tmp_path)
        lock = HomeLock()
        with lock.held(home) as held:
            assert not is_free(held)
            assert is_free(lock.path(main))
        assert is_free(held)

    def test_a_step_of_an_own_home_on_the_main_checkout_holds_the_shared_lock(self, tmp_path: Path) -> None:
        main, home = homes(tmp_path)
        lock = HomeLock()
        with lock.held(home), lock.shared(home) as shared:
            assert shared == lock.path(main)
            assert not is_free(shared)
        assert is_free(lock.path(main))

    def test_a_run_in_the_main_checkout_never_waits_for_itself(self, tmp_path: Path) -> None:
        main, _ = homes(tmp_path)
        lock = HomeLock()
        with lock.held(main) as held, lock.shared(main) as shared:
            assert shared == held
            assert not is_free(held)
        assert is_free(held)
