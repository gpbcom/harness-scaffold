from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog


class CommentSorter:
    """Sort review comments by their author and tell the engine's own answers (BR-F6-08).

    Attributes:
        team (Optional[TeamConfig]): The people of the project, ``None`` when it names none.
        watch (BoardWatchConfig): The ``board.watch`` section, which lists the review bots.
        catalog(BoardWatchCatalog): The catalogue, which holds the marker of the engine's answers.
        logger (Logger): The logger of the sorter.

    Notes:
        - **The account the host gives decides, never a name written in a comment.**
        - **The body of a comment is never logged.**
    """

    def __init__(
        self,
        team: Optional[TeamConfig],
        watch: BoardWatchConfig,
        catalog: BoardWatchCatalog,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the sorter.

        Args:
            team (Optional[TeamConfig]): The people of the project, ``None`` when it names none.
            watch (BoardWatchConfig): The ``board.watch`` section.
            catalog(BoardWatchCatalog): The catalogue of the watch.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.team = team
        self.watch = watch
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def person_of(self, login: str) -> Optional[TeamPerson]:
        """Find the active person of an account.

        Args:
            login (str): The login the git host gives.

        Returns:
            Optional[TeamPerson]: The active person whose ``git_account`` is the login, whatever its case, ``None``
            when there is none or no team.
        """
        people = self.team.people if self.team else []
        wanted = login.lower()
        found = next((person for person in people if person.active and person.git_account.lower() == wanted), None)
        self.logger.debug("An active person %s the account.", "has" if found else "does not have")
        return found

    def allowed(self, author: str) -> bool:
        """Tell whether the comments of an account may be acted on.

        Args:
            author (str): The login of the author.

        Returns:
            bool: ``True`` for the account of an active person or a listed review bot, whatever its case.
        """
        wanted = author.lower()
        allowed = self.person_of(author) is not None or any(bot.lower() == wanted for bot in self.watch.review_bots)
        self.logger.debug("The author is %s.", "allowed" if allowed else "not allowed")
        return allowed

    def own(self, comment: ReviewComment) -> bool:
        """Tell whether a comment is an answer the engine posted.

        Args:
            comment (ReviewComment): The comment.

        Returns:
            bool: ``True`` when its body holds the marker of the engine.
        """
        return self.catalog.own_marker in comment.body
