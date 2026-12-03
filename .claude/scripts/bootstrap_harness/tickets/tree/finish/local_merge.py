from __future__ import annotations

# Standard library imports
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.tickets.tree.finish.commit_trailers import CommitTrailers
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class LocalMerge:
    """The merge of the shared branch into ``develop``, with ``--no-ff``, when there is no remote to publish to (TKT-5).

    Attributes:
        ERROR_NAME (str): The name the note of a stopped merge gives its error.
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        git (TicketGit): Runs git.
        signature (CommitTrailers): Writes the sign-off and the co-author lines that end the merge commit.
        logger (Logger): Logger instance.

    Notes:
        - ``develop`` is merged in the main checkout when it is checked out there and clean, else in a temporary
          worktree, which is always removed.
        - The note of a stopped merge names its error ``TicketTreeError``, as it did before the error became
          ``SETicketTreeError`` (TKT-33): the stderr of the command does not change.
        - The merge commit ends with the sign-off and the co-author lines, as the ticket's commit does (DCO, D376).
    """

    ERROR_NAME: ClassVar[str] = "TicketTreeError"

    def __init__(
        self,
        notes: List[str],
        git: Optional[TicketGit] = None,
        signature: Optional[CommitTrailers] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the local merge.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the command.
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            signature (Optional[CommitTrailers]): Writes the last lines of the merge commit. Defaults to new ones on
                ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.git = git if git else TicketGit()
        self.signature = signature if signature else CommitTrailers(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge_locally(self, home: Path, ticket: str) -> str:
        """Merge the ticket's branch into ``develop`` with ``--no-ff``.

        Args:
            home (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            str: The merge commit.

        Raises:
            SETicketTreeError: When ``develop`` has changes, does not merge the branch cleanly, or git has no identity
                to sign the merge off with.
        """
        develop = self.git.DEVELOP
        branch = self.git.current_branch(home)
        message = f"{ticket}: merge {branch} into {develop}"
        trailers = self.signature.trailers(home)
        main = self.git.main_checkout(home)
        if self.git.current_branch(main) == develop:
            if not self.git.is_clean(main):
                self.logger.error("Refused the local merge: %s has changes.", develop)
                raise SETicketTreeError(
                    f"The ticket is committed on {branch}, but {develop} has changes: merge it by hand."
                )
            target = main
        else:
            target = Path(tempfile.mkdtemp(prefix="erp-develop-"))
            target.rmdir()
            self.git.command(main, "worktree", "add", "--quiet", str(target), develop)
        try:
            code, output = self.git.command(
                target, "merge", "--no-ff", "--quiet", branch, "-m", message, "-m", trailers, check=False
            )
            if code != 0:
                self.git.command(target, "merge", "--abort", check=False)
                self.logger.error("%s does not merge %s cleanly.", develop, branch)
                raise SETicketTreeError(f"{develop} does not merge {branch} cleanly: {output}")
            merged = self.git.head(target)
            self.logger.info("Merged %s into %s.", branch, develop)
            return merged
        except SETicketTreeError:
            self.logger.error("The merge of %s into %s stopped.", branch, develop)
            self.notes.append(f"note: the merge into {develop} stopped ({self.ERROR_NAME}).")
            raise
        finally:
            if target != main:
                self.git.command(main, "worktree", "remove", "--force", str(target), check=False)
