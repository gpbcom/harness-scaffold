from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class CommitTrailers:
    """The last lines of a ticket's commit: its sign-off (DCO), then its co-author (TKT-5, D376).

    Attributes:
        SIGN_OFF (str): The key of the sign-off line.
        CO_AUTHOR (str): The co-author line, the very last line of every ticket commit.
        IDENTITY_VARIABLE (str): The ``git var`` that gives the identity git commits with.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - **The sign-off names the identity git commits with**, read with ``git var GIT_COMMITTER_IDENT`` in the
          ticket's home: its ``user.name`` and ``user.email`` (or the ``GIT_COMMITTER_*`` variables), as
          ``git commit -s`` does. No person is ever written in the harness.
        - Without an identity, git refuses, and so does the commit: an empty sign-off would certify nothing.
        - ``CO_AUTHOR`` is the one place that names the model: a change of model is one edit.
    """

    SIGN_OFF: ClassVar[str] = "Signed-off-by"
    CO_AUTHOR: ClassVar[str] = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    IDENTITY_VARIABLE: ClassVar[str] = "GIT_COMMITTER_IDENT"

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the trailers.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _identity(self, home: Path) -> str:
        """Return the identity git commits with in the home, without its date.

        Args:
            home (Path): The ticket's home.

        Returns:
            str: The identity, ``Name <email>``.

        Raises:
            SETicketTreeError: When git has no identity to commit with.
        """
        code, ident = self.git.command(home, "var", self.IDENTITY_VARIABLE, check=False)
        identity = ident.rsplit(" ", 2)[0] if code == 0 and ident.count(" ") >= 2 else ""
        if not identity.partition(" <")[0].strip():
            self.logger.error("Refused the commit: git has no identity to sign it off with.")
            raise SETicketTreeError(
                "Git has no identity to sign the commit off with. "  # noqa: E501
                "Set user.name and user.email in the repository's git config, then run finish again."
            )
        self.logger.debug("Read the identity the commit is signed off with.")
        return identity

    ############################
    # Publicly Exposed Methods #
    ############################

    def trailers(self, home: Path) -> str:
        """Return the last paragraph of a ticket's commit: its sign-off line, then its co-author line.

        Args:
            home (Path): The ticket's home.

        Returns:
            str: ``Signed-off-by: <name> <email>`` and the co-author line, one per line.

        Raises:
            SETicketTreeError: When git has no identity to commit with.
        """
        return f"{self.SIGN_OFF}: {self._identity(home)}\n{self.CO_AUTHOR}"
