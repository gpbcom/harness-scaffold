from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, Optional, Tuple, Union

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.people.exception import SEPeopleAccountAutomation, SEPeopleAccountUnknown
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class People:
    """The people of a harness.yaml: the line of each in the file, and the check of their git accounts.

    Attributes:
        path (Path): The harness.yaml the people come from, named in each refusal.
        logger (Logger): The logger of the people.

    Notes:
        - The host look-up is given to ``check``, since ``core`` never imports an adapter.
        - **No token and no value of the file is ever logged.**
    """

    def __init__(self, path: Path, logger: Optional[Logger] = None) -> None:
        """Create the people of a file.

        Args:
            path (Path): The harness.yaml the people come from.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.path = path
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

    def find(self, text: str, location: Tuple[Union[str, int], ...]) -> Optional[int]:
        """Find the line, from 1, of the key or list item a location leads to.

        Args:
            text (str): The YAML text.
            location (Tuple[Union[str, int], ...]): The keys and item indexes from the root.

        Returns:
            Optional[int]: The line of the last step found, or ``None`` for an empty location, a first step that
                is missing or a text that holds no YAML node.
        """
        self.logger.debug("Looking for a line at a location of %d steps.", len(location))
        try:
            node = yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError as error:
            self.logger.warning("The text holds no readable YAML: %s.", type(error).__name__)
            return None
        line: Optional[int] = None
        for step in location:
            if isinstance(step, str) and isinstance(node, yaml.MappingNode):
                found = [(key, value) for key, value in node.value if key.value == step]
                if not found:
                    break
                line = found[0][0].start_mark.line + 1
                node = found[0][1]
            elif isinstance(step, int) and isinstance(node, yaml.SequenceNode) and 0 <= step < len(node.value):
                node = node.value[step]
                line = node.start_mark.line + 1
            else:
                break
        self.logger.debug("Found the line %s.", line)
        return line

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
        return self.find(text, location)

    def check(self, team: TeamConfig, find: Callable[[str], Optional[Union[GitAccount, Degradation]]]) -> None:
        """Check each active person, in order, against the host.

        Args:
            team (TeamConfig): The team to check.
            find (Callable[[str], Optional[Union[GitAccount, Degradation]]]): The look-up of the host.

        Raises:
            SEPeopleAccountUnknown: If the host does not know the account of a person.
            SEPeopleAccountAutomation: If the account of a person is an automation.

        Notes:
            - A degradation is skipped, and an error of the look-up propagates.
        """
        for index, person in enumerate(team.people):
            if not person.active:
                self.logger.debug("Skipped the person %s, who is not active.", person.id)
                continue
            account = find(person.git_account)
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
        self.logger.info("Checked the accounts of %d people.", len(team.people))
