from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set


class BranchTicket:
    """Read the ticket a branch name or a commit subject holds.

    Attributes:
        NAME_PATTERN (ClassVar[str]): A ticket id anywhere in a branch name, with no letter, digit or dot before it
            and no digit after it.
        SUBJECT_PATTERN (ClassVar[str]): A ticket id at the start of a subject, followed by a colon or a space.
        logger (Logger): The logger of the reader.
    """

    NAME_PATTERN: ClassVar[str] = r"(?<![A-Za-z0-9.])(T\d+\.\d{2})(?!\d)"
    SUBJECT_PATTERN: ClassVar[str] = r"^(T\d+\.\d{2})(?=[: ])"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_branch(self, name: str) -> Optional[str]:
        """Read the ticket id a branch name holds.

        Args:
            name (str): The branch name.

        Returns:
            Optional[str]: The first ticket id of the name, or ``None``.
        """
        found = re.search(self.NAME_PATTERN, name)
        ticket = found.group(1) if found else None
        self.logger.debug("Branch %s holds the ticket %s.", name, ticket)
        return ticket

    def of_subject(self, subject: str) -> Optional[str]:
        """Read the ticket id a commit subject starts with.

        Args:
            subject (str): The commit subject.

        Returns:
            Optional[str]: The ticket id, or ``None``.
        """
        found = re.match(self.SUBJECT_PATTERN, subject)
        ticket = found.group(1) if found else None
        self.logger.debug("Subject %r starts with the ticket %s.", subject, ticket)
        return ticket

    def done(self, subjects: List[str]) -> Set[str]:
        """List the ticket ids that commit subjects start with.

        Args:
            subjects (List[str]): The commit subjects.

        Returns:
            Set[str]: The ticket ids.
        """
        tickets = {ticket for ticket in map(self.of_subject, subjects) if ticket}
        self.logger.debug("%d subjects hold %d ticket ids.", len(subjects), len(tickets))
        return tickets
