from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.layout.mergeable_files import MergeableFiles
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class PushScope:
    """The files a ticket's finish may push: its own, its folder and the generated files it writes (TKT-5, L-123).

    Attributes:
        OWNER (str): The owner every allowed path is given, for ``TicketStates.owner_of``.
        git (TicketGit): Runs git.
        states (TicketStates): Reads the tickets' folders and matches a file to a folder.
        mergeable (MergeableFiles): Tells a generated file: a lock file, or a file of a graph folder.
        logger (Logger): Logger instance.

    Notes:
        - **Finish refuses to push, and pushes nothing, when a commit it would publish changes a file outside the
          ticket's scope**: its own files, its folder ``docs/tickets/<ID>/``, the lock files and the importers map that
          finish writes again, the graphs (generated files, which no ticket commits since TKT-29 draws them when the
          phase ends), and the files of the ticket's commits the remote branch already
          holds, which a rebuild only replays.
        - **A ticket in its own home owns its whole worktree** (``["."]``, TKT-16): every file of its branch is its
          own, so nothing is outside. ``TicketFinisher`` refuses ``["."]`` on the shared branch before any push.
        - The commits judged are those ``origin/develop`` and the published head both lack, whose subject is the
          ticket's (``<ID>:``) or names no ticket: another ticket's commit on the shared branch was judged by its own
          finish, and a rebuild only replays it.
        - On 2026-12-18 T5.22's second finish committed the whole shared checkout, 74 files of other tickets and of
          the person, and pushed it to GitHub: nothing looked at what the push carried.
    """

    OWNER: ClassVar[str] = "own"

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        mergeable: Optional[MergeableFiles] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scope of a push.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): The states. Defaults to new ones on ``git``.
            mergeable (Optional[MergeableFiles]): Tells a generated file. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.mergeable = mergeable if mergeable else MergeableFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _commit_files(self, home: Path, commit: str) -> List[str]:
        """Return the files a commit changes.

        Args:
            home (Path): The ticket's home.
            commit (str): The commit.

        Returns:
            List[str]: The files, relative to the repository.
        """
        listed = self.git.command(home, "diff-tree", "--no-commit-id", "--no-renames", "-r", "--name-only", commit)[1]
        return [line for line in listed.splitlines() if line]

    def _ticket_commits(self, home: Path, ticket: str, tip: str, exclude: List[str]) -> List[str]:
        """Return the commits of ``tip`` the excluded heads lack, whose subject is the ticket's or names no ticket.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            tip (str): The head whose commits are listed.
            exclude (List[str]): The heads whose commits are left out.

        Returns:
            List[str]: The commits, oldest first.
        """
        listed = self.git.command(home, "log", "--reverse", "--no-merges", "--format=%H %s", tip, "--not", *exclude)[1]
        commits: List[str] = []
        for line in listed.splitlines():
            sha, _, subject = line.partition(" ")
            named = subject.split(":", 1)[0].strip()
            if subject.startswith(f"{ticket}:") or not self.states.TICKET_PATTERN.match(named):
                commits.append(sha)
        self.logger.debug("%d commits of %s on %s.", len(commits), ticket, tip)
        return commits

    def _allowed(self, home: Path, ticket: str, own: List[str], published: str) -> Dict[str, str]:
        """Return the files and folders a push of the ticket may change, each with the same owner.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.
            own (List[str]): The ticket's own files and folders, from its state; empty when it has none.
            published (str): The head the remote had for the branch before the finish fetched, or an empty string.

        Returns:
            Dict[str, str]: Each allowed file or folder, with ``OWNER``.
        """
        allowed: Set[str] = set(own)
        allowed.add(self.states.ticket_folder(ticket))
        if published:
            onto = f"{self.git.REMOTE}/{self.git.DEVELOP}"
            for commit in self._ticket_commits(home, ticket, published, [onto]):
                allowed.update(self._commit_files(home, commit))
        self.logger.debug("%d paths are in the scope of %s.", len(allowed), ticket)
        return {path: self.OWNER for path in allowed}

    ############################
    # Publicly Exposed Methods #
    ############################

    def outside(self, home: Path, ticket: str, own: List[str], published: str) -> List[str]:
        """Return the files the commits to push change outside the ticket's scope.

        Args:
            home (Path): The ticket's home, its branch landed on ``origin/develop``.
            ticket (str): The ticket ID.
            own (List[str]): The ticket's own files and folders, from its state; empty when it has none.
            published (str): The head the remote had for the branch before the finish fetched, or an empty string.

        Returns:
            List[str]: The files, sorted; empty when the push holds only the ticket's scope.

        Notes:
            - ``["."]``, the paths of a ticket in its own home, allows every file: its worktree holds no other work.
        """
        if any(path.strip().rstrip("/") in ("", ".") for path in own):
            self.logger.debug("%s owns its whole worktree: no file is outside.", ticket)
            return []
        allowed = self._allowed(home, ticket, own, published)
        exclude = [f"{self.git.REMOTE}/{self.git.DEVELOP}", *([published] if published else [])]
        found: Set[str] = set()
        for commit in self._ticket_commits(home, ticket, "HEAD", exclude):
            for name in self._commit_files(home, commit):
                generated = self.mergeable.is_generated(name) or name == DerivedFiles.IMPORTERS
                if not generated and not self.states.owner_of(name, allowed):
                    found.add(name)
        self.logger.debug("%d files of the push are outside the scope of %s.", len(found), ticket)
        return sorted(found)

    def refuse_outside(self, home: Path, ticket: str, own: List[str], published: str) -> None:
        """Refuse a push whose commits change a file outside the ticket's scope, before anything is pushed.

        Args:
            home (Path): The ticket's home, its branch landed on ``origin/develop``.
            ticket (str): The ticket ID.
            own (List[str]): The ticket's own files and folders, from its state; empty when it has none.
            published (str): The head the remote had for the branch before the finish fetched, or an empty string.

        Raises:
            SETicketTreeError: When a commit to push changes a file outside the scope. Nothing is pushed.
        """
        found = self.outside(home, ticket, own, published)
        if found:
            self.logger.error("Refused the push of %s: %d files are outside its scope.", ticket, len(found))
            raise SETicketTreeError(
                f"The commits of {ticket} to push change files that are not its own: {', '.join(found)}. "  # noqa: E501
                f"Nothing was pushed. "
                f"A finish pushes only the ticket's own files, its folder and the files it draws again (TKT-5). "
                f"Take these files out of the commits of {self.git.current_branch(home)} that develop lacks, "
                f"keeping them uncommitted in the checkout, then run finish again."
            )
        self.logger.info("The push of %s holds only its own files.", ticket)
