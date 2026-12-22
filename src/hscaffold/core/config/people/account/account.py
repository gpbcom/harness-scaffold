from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, Optional, Tuple, Union

# First-party imports
from hscaffold.core.config.people.exception import SEPeopleAccountAutomation, SEPeopleAccountUnknown
from hscaffold.core.config.people.line.line import PeopleLine
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class PeopleAccounts:
    """The check that the git host knows the account of each active person of the team.

    Attributes:
        path (Path): The harness.yaml the team comes from, named in each refusal.
        team (TeamConfig): The team to check.
        find (Callable[[str], Optional[Union[GitAccount, Degradation]]]): The look-up of the host.
        logger (Logger): The logger of the check.

    Notes:
        - The look-up is given, since ``core`` never imports an adapter.
        - **No token and no value of the file is ever logged.**
    """

    def __init__(
        self,
        path: Path,
        team: TeamConfig,
        find: Callable[[str], Optional[Union[GitAccount, Degradation]]],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            path (Path): The harness.yaml the team comes from.
            team (TeamConfig): The team to check.
            find (Callable[[str], Optional[Union[GitAccount, Degradation]]]): The look-up of the host.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.path = path
        self.team = team
        self.find = find
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _where(self, index: int) -> str:
        """Name the file and the line of the account of one person.

        Args:
            index (int): The position of the person in the list.

        Returns:
            str: The path, with its line when it is found.
        """
        line = self.line_of(("team", "people", index, "git-account"))
        self.logger.debug("The account of the person %d is at line %s.", index, line)
        return f"{self.path}, line {line}" if line is not None else f"{self.path}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def line_of(self, location: Tuple[Union[str, int], ...]) -> Optional[int]:
        """Find the line of a location in the file.

        Args:
            location (Tuple[Union[str, int], ...]): The keys and item indexes from the root.

        Returns:
            Optional[int]: The line, or ``None`` when the file cannot be read or the location is not found.
        """
        self.logger.debug("Looking for a line of %s.", self.path)
        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("Cannot read %s: %s.", self.path, type(error).__name__)
            return None
        return PeopleLine().find(text, location)

    def check(self) -> None:
        """Check each active person, in order, against the host.

        Raises:
            SEPeopleAccountUnknown: If the host does not know the account of a person.
            SEPeopleAccountAutomation: If the account of a person is an automation.

        Notes:
            - A degradation is skipped, and an error of the look-up propagates.
        """
        for index, person in enumerate(self.team.people):
            if not person.active:
                self.logger.debug("Skipped the person %s, who is not active.", person.id)
                continue
            account = self.find(person.git_account)
            if account is None:
                self.logger.error("The host does not know the account of the person %s.", person.id)
                raise SEPeopleAccountUnknown(
                    f"{self._where(index)}: the host does not know the account {person.git_account!r} "  # noqa: E501
                    f"of the person {person.id!r}.",
                    "Write the login of an account the host knows.",
                )
            if isinstance(account, GitAccount) and account.kind == GitAccountKind.AUTOMATION:
                self.logger.error("The account of the person %s is an automation.", person.id)
                raise SEPeopleAccountAutomation(
                    f"{self._where(index)}: the account {person.git_account!r} "  # noqa: E501
                    f"of the person {person.id!r} is an automation.",
                    "Write the login of the account of a person.",
                )
            self.logger.debug("The account of the person %s is known.", person.id)
        self.logger.info("Checked the accounts of %d people.", len(self.team.people))
