from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Tuple

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, GitHostCapability


class Identity:
    """Tell who the user of the machine is in the team, from the verified account or from what they stated.

    Attributes:
        team (TeamConfig): The team of the project.
        adapter (GitHostAdapter): The Git host adapter, never named here.
        settings (PersonalSettingsFile): The personal settings of the machine.
        logger (Logger): The logger of the identity.

    Notes:
        - **Nothing typed, no name and no account is logged**, only ids of people.
        - ``git config`` is never read.
    """

    def __init__(
        self,
        team: TeamConfig,
        adapter: GitHostAdapter,
        settings: PersonalSettingsFile,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the identity.

        Args:
            team (TeamConfig): The team of the project.
            adapter (GitHostAdapter): The Git host adapter.
            settings (PersonalSettingsFile): The personal settings of the machine.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.team = team
        self.adapter = adapter
        self.settings = settings
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _stated(self) -> Optional[TeamPerson]:
        """Find the active person whose id the personal settings hold.

        Returns:
            Optional[TeamPerson]: The person, or ``None`` when nobody is stated or the id is of no active person.
        """
        stated = self.settings.read().team.me
        person = self.team.person(stated) if stated is not None else None
        if person is None or not person.active:
            self.logger.debug("No active person is stated in the personal settings.")
            return None
        return person

    ############################
    # Publicly Exposed Methods #
    ############################

    def self_stated(self) -> bool:
        """Tell whether the host cannot verify who the user is.

        Returns:
            bool: ``True`` when the adapter has no ``ACCOUNTS`` capability.
        """
        return GitHostCapability.ACCOUNTS not in self.adapter.CAPABILITIES

    async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]:
        """Resolve the account and the person of the user.

        Returns:
            Tuple[Optional[GitAccount], Optional[TeamPerson]]: The verified account, ``None`` on a self-stated host or
                when the host cannot tell, and the active person, ``None`` when there is none.

        Raises:
            SEGitHostError: When the host fails, as it is not caught here.
        """
        if self.self_stated():
            self.logger.debug("The host has no accounts, so the personal settings decide.")
            return None, self._stated()
        account = await self.adapter.current_account()
        if isinstance(account, Degradation):
            self.logger.warning("The host cannot tell the account of the credential.")
            return None, None
        person = self.team.person_of(account.login) if account.kind == GitAccountKind.PERSON else None
        if person is None or not person.active:
            self.logger.info("The verified account is the account of no active person.")
            return account, None
        self.logger.info("The verified account is the person %s.", person.id)
        return account, person
