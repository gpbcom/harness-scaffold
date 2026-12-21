"""A ``refresh``, ``finish`` or ``fixup`` in a ticket's own home holds that home's lock only (TKT-16).

Before it, every one of them took ``<git common dir>/erp/finish.lock``: on 2026-12-21 T3.10's ``refresh --push`` in its
own home waited more than 40 minutes behind the finishes of T8.03, T7.06 and T7.03, each in a home of its own, while
its pull request #421 conflicted with ``develop``.
"""

from __future__ import annotations

import fcntl
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple

from tests.harness.ticket_tree.helpers import OTHER, TICKET, fake_gh, git, script_path
from tests.harness.ticket_tree.refresh.helpers import commit_ticket_work, develop_moves, tickets_at_work

OWN_BRANCH = f"feature/{TICKET}"
SHARED_LOCK = "finish.lock"
HOME_LOCK = f"finish-{TICKET}.lock"
# Long enough for a run that waits for no lock, on a loaded machine; a run that waits for one never ends.
FREE_RUN_S = 90.0
# How long a run that must wait for a held lock is watched: it must still be waiting at the end.
WAITING_RUN_S = 4.0


def gh(tmp_path: Path) -> Dict[str, str]:
    return fake_gh(tmp_path / "bin", open_pull_request=True, api_fails=False)


def lock_folder(checkout: Path) -> Path:
    common = Path(git(checkout, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    folder = common / "erp"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


@contextmanager
def held(path: Path) -> Iterator[None]:
    """Hold a lock as another run of the harness does, for the time of the block."""
    with path.open("w", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def run_for(
    cwd: Path, timeout_s: float, env: Dict[str, str], *args: str, ticket: str = TICKET
) -> Optional[subprocess.CompletedProcess[str]]:
    """Run ``ticket_tree.py`` for ``ticket`` and return its result, or ``None`` when it still runs after ``timeout_s``.

    A run for a ticket that has a home of its own works in that home, wherever it is started (``TicketHomes.home_of``).
    """
    try:
        return subprocess.run(
            [sys.executable, str(script_path()), *args, "--ticket", ticket],
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return None


def published_home(tmp_path: Path) -> Tuple[Path, Path]:
    """Return the main checkout and a ticket's own home on ``feature/<ID>``, pushed, its pull request open."""
    main, _ = tickets_at_work(tmp_path)
    home = main.parent / f"{main.name}-tickets" / TICKET
    git(main, "worktree", "add", "-q", "-b", OWN_BRANCH, str(home), "origin/develop")
    commit_ticket_work(home, {"committed.txt": "finished ticket\n"})
    git(home, "push", "-q", "-u", "origin", OWN_BRANCH)
    return main, home


class TestTicketTreeHomeLock:
    def test_a_refresh_in_a_tickets_own_home_never_waits_for_the_main_checkout(self, tmp_path: Path) -> None:
        main, home = published_home(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(home, "fetch", "-q", "origin")
        with held(lock_folder(main) / SHARED_LOCK):
            result = run_for(home, FREE_RUN_S, gh(tmp_path), "refresh", "--push")
        assert result is not None, "refresh in the ticket's own home waited for the main checkout's finish.lock"
        assert result.returncode == 0, result.stderr
        head = git(home, "rev-parse", "HEAD")
        git(home, "merge-base", "--is-ancestor", target, head)
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == head

    def test_a_fixup_in_a_tickets_own_home_never_waits_for_the_main_checkout(self, tmp_path: Path) -> None:
        main, home = published_home(tmp_path)
        (home / "committed.txt").write_text("finished ticket, fixed\n", encoding="utf-8")
        with held(lock_folder(main) / SHARED_LOCK):
            result = run_for(home, FREE_RUN_S, gh(tmp_path), "fixup", "--subject", "Fix it", "--path", "committed.txt")
        assert result is not None, "fixup in the ticket's own home waited for the main checkout's finish.lock"
        assert result.returncode == 0, result.stderr
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == git(home, "rev-parse", "HEAD")

    def test_a_finish_in_a_tickets_own_home_never_waits_for_the_main_checkout(self, tmp_path: Path) -> None:
        main, home = published_home(tmp_path)
        folder = home / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True)
        (folder / "TICKET.md").write_text(f"# {TICKET}: A ticket\n", encoding="utf-8")
        git(home, "add", "docs")
        git(home, "commit", "-q", "-m", f"{TICKET}: Its commit, never pushed")
        with held(lock_folder(main) / SHARED_LOCK):
            result = run_for(home, FREE_RUN_S, gh(tmp_path), "finish")
        assert result is not None, "finish in the ticket's own home waited for the main checkout's finish.lock"
        assert result.returncode == 0, result.stderr
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == git(home, "rev-parse", "HEAD")

    def test_two_runs_in_one_home_still_go_one_at_a_time(self, tmp_path: Path) -> None:
        main, home = published_home(tmp_path)
        published = git(home, "rev-parse", "HEAD")
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(home, "fetch", "-q", "origin")
        with held(lock_folder(main) / HOME_LOCK):
            assert run_for(home, WAITING_RUN_S, gh(tmp_path), "refresh", "--push") is None
        assert git(tmp_path / "remote.git", "rev-parse", OWN_BRANCH) == published

    def test_a_refresh_in_the_main_checkout_still_waits_for_its_lock(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin")
        before = git(main, "rev-parse", "HEAD")
        with held(lock_folder(main) / SHARED_LOCK):
            assert run_for(main, WAITING_RUN_S, gh(tmp_path), "refresh") is None
        assert git(main, "rev-parse", "HEAD") == before

    def test_a_refresh_in_the_main_checkout_never_waits_for_a_tickets_own_home(self, tmp_path: Path) -> None:
        main, _ = published_home(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin")
        with held(lock_folder(main) / HOME_LOCK):
            result = run_for(main, FREE_RUN_S, gh(tmp_path), "refresh", ticket=OTHER)
        assert result is not None, "refresh in the main checkout waited for a ticket's own home"
        assert result.returncode == 0, result.stderr
        git(main, "merge-base", "--is-ancestor", target, "HEAD")
