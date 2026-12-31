from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import (
    SELifecycleAccountMismatch,
    SELifecyclePersonUnknown,
    SELifecycleTeamMissing,
)
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.lifecycle.identity.identity import Identity


class Whoami(LifecycleFlow):
    """Show or record who the user of the machine is in the team.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        QUESTION (ClassVar[str]): The question asked once to a terminal on a host with no accounts.
        SET_STEP (ClassVar[str]): The next step when nobody is stated.
        roots (ScopeRoots): The root folder of each scope.
        lookup (AdapterLookup): The adapters of the configuration.
        settings (PersonalSettingsFile): The personal settings, the only file written.
        console (TerminalConsole): The console everything is printed and asked through.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written but the personal settings**, never ``harness.yaml``, and ``git config`` is never read.
        - **No name, account or typed value is logged**, only the ids of people.
        - On a host with accounts the verified account decides, and a handle only confirms it.
    """

    COMMAND: ClassVar[str] = "whoami"
    QUESTION: ClassVar[str] = "Who are you? Type your id in team.people."
    SET_STEP: ClassVar[str] = "Run hscaffold whoami --set <id> with your id in team.people."

    def __init__(
        self,
        roots: ScopeRoots,
        lookup: Optional[AdapterLookup] = None,
        settings: Optional[PersonalSettingsFile] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            settings (Optional[PersonalSettingsFile]): The personal settings, those of ``roots.home`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, None, console)
        self.logger = logger if logger else getLogger(__name__)
        self.lookup = lookup if lookup else AdapterLookup()
        self.settings = settings if settings else PersonalSettingsFile(home=roots.home)

    ############################
    # Internal Helpers Methods #
    ############################

    def _team(self, config: HarnessConfig) -> TeamConfig:
        """Give the team of ``harness.yaml``.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            TeamConfig: The team section.

        Raises:
            SELifecycleTeamMissing: When the file has no team section.
        """
        team = config.team
        if team is None:
            self.logger.error("The %s has no team section.", self.CONFIG_FILE)
            raise SELifecycleTeamMissing(
                f"The {self.CONFIG_FILE} has no team section.",
                "Add a team section with its people, roles and approvers.",
            )
        return team

    def _active_ids(self, team: TeamConfig) -> str:
        """List the ids of the active people.

        Args:
            team (TeamConfig): The team.

        Returns:
            str: The ids, joined by commas.
        """
        return ", ".join(person.id for person in team.people if person.active)

    def _show(self, person: TeamPerson) -> None:
        """Print the id, the name and the roles of a person.

        Args:
            person (TeamPerson): The person.
        """
        self.logger.info("Showed the person %s.", person.id)
        self.console.line(LineKind.DONE, f"You are {person.id}: {person.name}, roles {', '.join(person.roles)}.")

    def _missing(self, what: str) -> ExitCode:
        """Print what is missing and the next step.

        Args:
            what (str): What is missing.

        Returns:
            ExitCode: ``ExitCode.FAILURE``.
        """
        self.logger.warning("The person at the machine is not known.")
        self.console.line(LineKind.FAILED, what)
        self.console.line(LineKind.NEXT_STEP, self.SET_STEP)
        return ExitCode.FAILURE

    async def _state(self, team: TeamConfig, identity: Identity, handle: str) -> ExitCode:
        """Check a handle, then record and show its person.

        Args:
            team (TeamConfig): The team.
            identity (Identity): The identity of the user.
            handle (str): The id the person stated.

        Returns:
            ExitCode: ``ExitCode.SUCCESS``.

        Raises:
            SELifecyclePersonUnknown: When the handle is the id of no active person.
            SELifecycleAccountMismatch: When the host denies that the person is the user.
        """
        person = team.person(handle)
        if person is None or not person.active:
            self.logger.error("The stated id is of no active person.")
            raise SELifecyclePersonUnknown(
                "The id you gave is of no active person of team.people.",
                f"Use one of these ids: {self._active_ids(team)}.",
            )
        if not identity.self_stated():
            account, verified = await identity.resolve()
            if account is None:
                self.logger.error("The host cannot verify the person %s.", person.id)
                raise SELifecycleAccountMismatch(
                    f"The host cannot verify that you are {person.id}.",
                    "Use a host with accounts, or run it where its credential works.",
                )
            if verified is None or verified.id != person.id:
                self.logger.error("The verified account is not the person %s.", person.id)
                raise SELifecycleAccountMismatch(
                    f"Your account {account.login} is "
                    f"{verified.id if verified is not None else 'of no active person'}, not {person.id}.",
                    "Run hscaffold whoami with no --set to use your account.",
                )
        written = self.settings.record_me(person.id)
        self.logger.info("Recorded the person %s, written: %s.", person.id, written)
        self._show(person)
        return ExitCode.SUCCESS

    async def _show_resolved(self, team: TeamConfig, identity: Identity) -> ExitCode:
        """Show the person the machine resolves to, or ask or explain what is missing.

        Args:
            team (TeamConfig): The team.
            identity (Identity): The identity of the user.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when a person is known, else ``ExitCode.FAILURE``.
        """
        account, person = await identity.resolve()
        if person is not None:
            if self.settings.read().team.me is None:
                self.settings.record_me(person.id)
                self.logger.info("Recorded the person %s.", person.id)
            self._show(person)
            return ExitCode.SUCCESS
        if not identity.self_stated():
            if account is None:
                return self._missing("The host cannot tell which account you use.")
            return self._missing(f"Your account {account.login} is of no active person of team.people.")
        if not self.console.probe.is_interactive():
            return self._missing("Nobody is stated at this machine.")
        answer = self.console.read(self.QUESTION)
        if not answer:
            return self._missing("You gave no answer.")
        return await self._state(team, identity, answer)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def whoami(self, handle: Optional[str] = None) -> ExitCode:
        """Show or record the person at the machine.

        Args:
            handle (Optional[str]): The id the person states, or ``None`` to show it.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` when a person is known, else ``ExitCode.FAILURE``.
        """
        self.logger.debug("Asked who is at the machine, with a handle: %s.", handle is not None)
        config = self._load_config()
        team = self._team(config)
        identity = Identity(team, self.lookup.git_host(config), self.settings)
        if handle is not None:
            return await self._state(team, identity, handle)
        return await self._show_resolved(team, identity)
