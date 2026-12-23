from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.module.ticket.approval.exception import (
    SEApprovalByAgent,
    SEApprovalCredentialMissing,
    SEApprovalNotInTeam,
)


class Approver:
    """Find the person behind an approval, never an agent.

    Attributes:
        AGENT_VARIABLE (ClassVar[str]): The environment variable an agent session sets.
        GIT_CONFIG_ACCOUNT (ClassVar[str]): The account name given when the Git user is the source.
        root (Path): The project folder.
        team (TeamConfig): The team of the project.
        adapter (GitHostAdapter): The Git host adapter.
        environment (Mapping[str, str]): The environment variables to read.
        git (GitProcess): The Git process runner.
        logger (Logger): The logger of the approver.

    Notes:
        - **Nothing typed, no email, login or token is logged**, only ids of people.
    """

    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    GIT_CONFIG_ACCOUNT: ClassVar[str] = "git config"

    def __init__(
        self,
        root: Path,
        team: TeamConfig,
        adapter: GitHostAdapter,
        environment: Mapping[str, str],
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the approver.

        Args:
            root (Path): The project folder.
            team (TeamConfig): The team of the project.
            adapter (GitHostAdapter): The Git host adapter.
            environment (Mapping[str, str]): The environment variables to read.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.team = team
        self.adapter = adapter
        self.environment = environment
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _not_in_team(self, cause: str) -> SEApprovalNotInTeam:
        """Build the refusal of an identity that is no active person.

        Args:
            cause (str): What was found.

        Returns:
            SEApprovalNotInTeam: The error to raise.
        """
        return SEApprovalNotInTeam(
            cause,
            "Ask a person of the team to add you to ``team.people``, or sign in with your own account.",
        )

    async def _verified(self) -> Optional[Tuple[TeamPerson, str]]:
        """Find the person from the verified account of the host.

        Returns:
            Optional[Tuple[TeamPerson, str]]: The person and their login, ``None`` when the host cannot tell.

        Raises:
            SEApprovalCredentialMissing: When the credential is missing or refused.
            SEApprovalNotInTeam: When the account is no active person.
        """
        try:
            account = await asyncio.to_thread(self.adapter.current_account)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            self.logger.error("The credential cannot be used (%s).", type(error).__name__)
            raise SEApprovalCredentialMissing(
                "The credential of the host is missing or refused.",
                "Run ``hscaffold credentials set`` to store your own credential.",
            ) from error
        except SEGitHostError as error:
            self.logger.warning("The host failed (%s), so the Git user decides.", type(error).__name__)
            return None
        if isinstance(account, Degradation):
            self.logger.warning("The host cannot tell the account, so the Git user decides.")
            return None
        person = self.team.person_of(account.login) if account.kind == GitAccountKind.PERSON else None
        if person is None or not person.active:
            self.logger.error("The approval is refused: the identity is no active person of the team.")
            raise self._not_in_team("The verified account is the account of no active person.")
        self.logger.info("The verified account is the person %s.", person.id)
        return person, account.login

    async def _git_user(self) -> Tuple[TeamPerson, str]:
        """Find the person from the email of the Git user.

        Returns:
            Tuple[TeamPerson, str]: The person and ``GIT_CONFIG_ACCOUNT``.

        Raises:
            SEApprovalNotInTeam: When there is no email or no active person holds it.
        """
        try:
            email = (await self.git.call(["config", "user.email"], self.root)).strip().lower()
        except SEGitError as error:
            self.logger.warning("Git holds no user email (%s).", type(error).__name__)
            email = ""
        if not email:
            self.logger.error("The approval is refused: the identity is no active person of the team.")
            raise self._not_in_team("Git holds no user email.")
        for person in self.team.people:
            if person.active and person.email is not None and person.email.lower() == email:
                self.logger.info("The Git user is the person %s.", person.id)
                return person, self.GIT_CONFIG_ACCOUNT
        self.logger.error("The approval is refused: the identity is no active person of the team.")
        raise self._not_in_team("The Git user email is the email of no active person.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def by_agent(self) -> bool:
        """Tell whether an agent asks.

        Returns:
            bool: ``True`` when the agent variable is set and not empty.
        """
        return bool(self.environment.get(self.AGENT_VARIABLE))

    def refuse_agent(self) -> None:
        """Refuse an agent.

        Raises:
            SEApprovalByAgent: When ``by_agent()``.
        """
        if self.by_agent():
            self.logger.error("An approval is asked by an agent, which is refused.")
            raise SEApprovalByAgent(
                "An approval is the act of a person, never of an agent.",
                "Ask the person to approve it from their own terminal.",
            )

    async def find(self) -> Tuple[TeamPerson, str]:
        """Find the active person who approves.

        Returns:
            Tuple[TeamPerson, str]: The person and the account they were found by.

        Raises:
            SEApprovalByAgent: When an agent asks.
            SEApprovalCredentialMissing: When the host credential is missing or refused.
            SEApprovalNotInTeam: When the identity is no active person.
        """
        self.refuse_agent()
        self.logger.debug("Looking for the person who approves.")
        if GitHostCapability.ACCOUNTS in self.adapter.CAPABILITIES:
            found = await self._verified()
            if found is not None:
                return found
        return await self._git_user()
