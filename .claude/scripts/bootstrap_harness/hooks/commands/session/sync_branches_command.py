from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class SyncBranchesCommand(HarnessCommand):
    """The ``SessionStart`` hook ``session/sync_branches.py``: start ``tickets.py sync`` in the background (TKT-25).

    Attributes:
        SWITCH_ENV (str): The variable that turns the sync off when it is ``0``.
        CI_ENV (str): The variable CI sets: no sync there.
        LOG_FILE (str): The log of the syncs, in the state folder of git's common directory.
        SYNC_SCRIPT (Path): The command file of ``tickets.py``, of the checkout this hook belongs to.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        Why at a session start: a pull request is merged on GitHub, and the local repository only learns of it the
        next time it fetches. So every session start fetches and syncs the local branches: the 🧹 ones, workers'
        branches of finished runs included, are deleted after a backup, and the 🌱 live ones are rebased onto
        ``origin/develop``. The GitHub side, the rebase of the open pull requests' branches, is a workflow.

        Usage: Claude Code runs it at every session start: ``python3 .claude/hooks/session/sync_branches.py``.

        - **It never holds the session**: it starts ``tickets.py sync`` detached (its own session), its output
          appended to ``<git common dir>/erp/sync.log``, and returns at once, with exit code 0 and nothing on stdout
          (which Claude Code would add to the session), whatever happens.
        - It does nothing when ``HS_BRANCH_SYNC=0``, in CI (``CI`` set), outside a repository, or in a linked
          worktree: the sync belongs to the main checkout.
        - ``tickets.py sync`` takes a machine-wide lock, so two sessions starting together run one sync.
    """

    SWITCH_ENV: ClassVar[str] = "HS_BRANCH_SYNC"
    CI_ENV: ClassVar[str] = "CI"
    LOG_FILE: ClassVar[str] = "sync.log"
    SYNC_SCRIPT: ClassVar[Path] = HarnessCommand.REPOSITORY / ".claude" / "scripts" / "tickets" / "tickets.py"

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.git = git if git else TicketGit()

    ############################
    # Internal Helpers Methods #
    ############################

    def _skipped(self) -> Optional[str]:
        """Return why the environment turns the sync off, or None.

        Returns:
            Optional[str]: The reason, or None when the sync may start.
        """
        self.logger.debug("Checking whether the environment turns the sync off.")
        if os.environ.get(self.SWITCH_ENV, "").strip() == "0":
            return f"{self.SWITCH_ENV}=0"
        if os.environ.get(self.CI_ENV, "").strip():
            return "it runs in CI"
        return None

    def _start(self, cwd: Path) -> None:
        """Start ``tickets.py sync`` detached from the main checkout that holds ``cwd``, its output in the sync log.

        Args:
            cwd (Path): The folder the session starts in.
        """
        code, out = self.git.command(cwd, "rev-parse", "--show-toplevel", check=False)
        if code != 0 or not out:
            self.logger.info("No repository at %s: no sync.", cwd)
            return
        top = Path(out)
        if self.git.is_linked_worktree(top):
            self.logger.info("%s is a linked worktree: no sync.", top)
            return
        log = self.git.common_dir(top) / TicketStates.STATE_FOLDER / self.LOG_FILE
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as output:
            output.write(f"\n=== {datetime.now(UTC).isoformat(timespec='seconds')} session start: sync\n")
            output.flush()
            subprocess.Popen(
                [sys.executable, str(self.SYNC_SCRIPT), "sync"],
                cwd=top,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        self.logger.info("Started tickets.py sync in %s, its output in %s.", top, log)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Start the sync of the branches in the background, unless the environment turns it off.

        Args:
            argv (List[str]): The arguments of the hook, unused.

        Returns:
            int: 0, whatever happens.

        Notes:
            The broad ``except`` is deliberate: a failure to start the sync must never fail the session start, so it
            is logged and the hook still exits 0.
        """
        reason = self._skipped()
        if reason is not None:
            self.logger.info("No branch sync: %s.", reason)
            return 0
        try:
            self._start(Path.cwd())
        except Exception as error:
            self.logger.warning("The branch sync could not start: %s.", type(error).__name__)
        return 0
