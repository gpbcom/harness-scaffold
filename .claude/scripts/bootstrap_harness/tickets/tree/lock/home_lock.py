from __future__ import annotations

# Standard library imports
import fcntl
from contextlib import contextmanager
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Iterator, Optional

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class HomeLock:
    """The lock a ``refresh``, a ``finish`` or a ``fixup`` holds on the home it runs in (TKT-16).

    Attributes:
        SHARED_LOCK (str): The lock of the main checkout and its shared branch ``feature/tickets``, in the state folder.
        HOME_LOCK (str): The name of the lock of a ticket's own home, in the state folder, with the name git gives its
            worktree.
        git (TicketGit): Runs git.
        homes (TicketHomes): Tells the main checkout from a ticket's own home.
        logger (Logger): Logger instance.

    Notes:
        - **A run in the main checkout holds ``finish.lock``**: every running ticket shares that checkout and
          ``feature/tickets``, which a rebuild moves (``SharedBranch.move_to``) and a finish commits on, so these runs
          go one at a time, as ``prepare`` and the sync (``CheckoutFollower``) expect.
        - **A run in a ticket's own home holds that home's lock only**, ``finish-<worktree>.lock``, ``<worktree>``
          being the folder git gives the linked worktree under ``.git/worktrees/``, unique in the repository: two runs
          in one home still go one at a time, and a run never waits for another home nor for the main checkout. On
          2026-12-21 T3.10's ``refresh --push`` in its own home waited more than 40 minutes behind the finishes of
          T8.03, T7.06 and T7.03, each in a home of its own, while its pull request #421 conflicted with ``develop``.
        - What a run in an own home shares with the others is git's: the objects, the refs, which git locks one by one
          (``origin/develop`` fetched, ``feature/<ID>`` pushed with its lease), and the worktree list, where each
          temporary worktree has a name of its own (``tempfile.mkdtemp``). Its moves, commits, states and patches are
          its home's and its tickets'; the link to its folder in the main checkout is removed by its own finish, as
          ``prepare`` made it, under neither lock.
        - **A step that changes the main checkout or a shared branch from an own home holds ``finish.lock`` around it
          alone** (``shared``): the local merge into ``develop`` when the repository has no remote.
        - ``fcntl.flock`` belongs to the open file, so the kernel releases a lock whose holder dies, killed or not.
    """

    SHARED_LOCK: ClassVar[str] = "finish.lock"
    HOME_LOCK: ClassVar[str] = "finish-{worktree}.lock"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the lock.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            homes (Optional[TicketHomes]): The homes. Defaults to new ones on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.homes = homes if homes else TicketHomes(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _folder(self, home: Path) -> Path:
        """Return the state folder that holds the locks, made if it is missing.

        Args:
            home (Path): A checkout of the repository.

        Returns:
            Path: ``<git common dir>/erp``.
        """
        folder = self.git.common_dir(home) / TicketStates.STATE_FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        self.logger.debug("The locks of %s are in %s.", home, folder)
        return folder

    @contextmanager
    def _locked(self, path: Path, what: str) -> Iterator[Path]:
        """Hold a lock file, waiting for its holder, and release it whatever happens.

        Args:
            path (Path): The lock file.
            what (str): What the lock covers, for the logs.

        Yields:
            Path: The lock file held.
        """
        with path.open("w", encoding="utf-8") as lock:
            self.logger.debug("Waiting for the lock %s of %s.", path.name, what)
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.logger.info("Holding the lock %s of %s.", path.name, what)
            yield path

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_own_home(self, home: Path) -> bool:
        """Tell whether a checkout is a ticket's own home rather than the main checkout and its shared branch.

        Args:
            home (Path): The checkout a run works in.

        Returns:
            bool: ``True`` for a linked worktree that is not on ``feature/tickets``.
        """
        own = self.git.is_linked_worktree(home) and self.git.current_branch(home) != self.homes.SHARED_BRANCH
        self.logger.debug("%s is a ticket's own home: %s.", home, own)
        return own

    def path(self, home: Path) -> Path:
        """Return the lock a run in a checkout holds.

        Args:
            home (Path): The checkout a run works in.

        Returns:
            Path: ``finish-<worktree>.lock`` for a ticket's own home, else ``finish.lock``.
        """
        if not self.is_own_home(home):
            return self._folder(home) / self.SHARED_LOCK
        name = self.HOME_LOCK.format(worktree=self.git.git_dir(home).name)
        self.logger.debug("A run in %s holds %s.", home, name)
        return self._folder(home) / name

    @contextmanager
    def held(self, home: Path) -> Iterator[Path]:
        """Hold the lock of the home a run works in, for the whole run.

        Args:
            home (Path): The checkout a run works in.

        Yields:
            Path: The lock file held.
        """
        with self._locked(self.path(home), str(home)) as path:
            yield path

    @contextmanager
    def shared(self, home: Path) -> Iterator[Path]:
        """Hold the main checkout's lock around one step that changes it or a shared branch, inside ``held``.

        Args:
            home (Path): The checkout the run holds with ``held``.

        Yields:
            Path: The main checkout's lock.

        Notes:
            - A run in the main checkout already holds it through ``held``: it is not taken twice, since a second
              ``flock`` on a new open file would wait for the run itself.
        """
        path = self._folder(home) / self.SHARED_LOCK
        if not self.is_own_home(home):
            self.logger.debug("The run in %s already holds %s.", home, path.name)
            yield path
            return
        with self._locked(path, "the main checkout") as held:
            yield held
