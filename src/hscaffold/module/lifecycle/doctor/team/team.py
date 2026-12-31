from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple, Union

# First-party imports
from hscaffold.core.config.people.people import People
from hscaffold.core.config.people.settings.exception import SEPersonalSettingsError
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.module.lifecycle.doctor.section.section import DoctorSection
from hscaffold.module.lifecycle.identity.identity import Identity


class TeamCheck(DoctorSection):
    """The Team section of the doctor: the people of the project and the user of the machine.

    Attributes:
        ACCOUNT_FIX (ClassVar[str]): The fix of an account the host refuses.
        APPROVER_FIX (ClassVar[str]): The fix of an approver role nobody holds.
        path (Path): The harness.yaml the team comes from.
        team (TeamConfig): The team of the project.
        adapter (GitHostAdapter): The Git host adapter, reached through its interface only.
        settings (PersonalSettingsFile): The personal settings of the machine.
        people (People): The people of harness.yaml, for the lines of its locations.
        identity (Identity): The resolution of the user of the machine.
        person (Optional[TeamPerson]): The person ``checks()`` resolved, ``None`` before and when there is none.
        logger (Logger): Logger instance.

    Notes:
        - **No token, email or file content is logged or printed.**
        - ``checks()`` writes nothing, and ``record()`` writes ``team.me`` only.
    """

    ACCOUNT_FIX: ClassVar[str] = "Correct git-account in team.people of harness.yaml through a pull request."
    APPROVER_FIX: ClassVar[str] = "Give the role to a person, or name another role, through a pull request."

    def __init__(
        self,
        path: Path,
        team: TeamConfig,
        adapter: GitHostAdapter,
        settings: PersonalSettingsFile,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            path (Path): The harness.yaml the team comes from.
            team (TeamConfig): The team of the project.
            adapter (GitHostAdapter): The Git host adapter.
            settings (PersonalSettingsFile): The personal settings of the machine.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.path = path
        self.team = team
        self.adapter = adapter
        self.settings = settings
        self.people = People(path)
        self.identity = Identity(team, adapter, settings)
        self.person: Optional[TeamPerson] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, location: Tuple[Union[str, int], ...]) -> str:
        """Name the file and the line of a location.

        Args:
            location (Tuple[Union[str, int], ...]): The keys and item indexes from the root.

        Returns:
            str: ``<file>, line <n>``, or the file alone when the line is not found.
        """
        number = self.people.line_of(location)
        self.logger.debug("Found the line %s of a location.", number)
        return f"{self.path.name}, line {number}" if number is not None else self.path.name

    def _check(self, status: CheckStatus, subject: str, detail: str, fix: Optional[str] = None) -> DoctorCheck:
        """Build one line of the section.

        Args:
            status (CheckStatus): The status.
            subject (str): What the line is about.
            detail (str): What was found.
            fix (Optional[str]): The fix, if any.

        Returns:
            DoctorCheck: The line.
        """
        return DoctorCheck(section=CheckSection.TEAM, status=status, subject=subject, detail=detail, fix=fix)

    def _roles(self, person: TeamPerson) -> str:
        """List the roles of a person.

        Args:
            person (TeamPerson): The person.

        Returns:
            str: The roles, comma separated.
        """
        return ", ".join(person.roles)

    def _approver_checks(self) -> List[DoctorCheck]:
        """Report the approver roles no active person holds.

        Returns:
            List[DoctorCheck]: One failure per unheld role.
        """
        lines: List[DoctorCheck] = []
        for kind, role in self.team.unheld_approvers():
            self.logger.warning("No active person holds the approver role of the kind %s.", kind)
            where = self._line(("team", "approvers", kind))
            detail = f"no active person holds the role {role} ({where})"
            lines.append(self._check(CheckStatus.FAIL, f"team.approvers.{kind}", detail, self.APPROVER_FIX))
        return lines

    def _stated_line(self, person: Optional[TeamPerson]) -> List[DoctorCheck]:
        """Tell who the user said they are, on a host with no accounts.

        Args:
            person (Optional[TeamPerson]): The person stated, if any.

        Returns:
            List[DoctorCheck]: The line.
        """
        if person is None:
            self.logger.warning("Nobody is stated, and the host has no account.")
            return [
                self._check(
                    CheckStatus.WARN,
                    "you",
                    "not stated: the Git host has no account",
                    "Run: hscaffold whoami --set <handle>, an id of team.people.",
                )
            ]
        self.person = person
        return [self._check(CheckStatus.OK, "you", f"you said you are {person.id}, roles {self._roles(person)}")]

    def _account_line(self, account: GitAccount, person: Optional[TeamPerson]) -> List[DoctorCheck]:
        """Tell who the verified account is.

        Args:
            account (GitAccount): The account of the credential.
            person (Optional[TeamPerson]): The active person of the account, if any.

        Returns:
            List[DoctorCheck]: The lines, with a warning when ``team.me`` names another person.

        Raises:
            SEPersonalSettingsError: If the personal settings cannot be read.
        """
        if person is None:
            if account.kind == GitAccountKind.AUTOMATION:
                self.logger.info("The verified account is an automation.")
                detail = f"the account {account.login} is an automation, never an assignee"
                return [self._check(CheckStatus.INFO, "you", detail)]
            self.logger.warning("The verified account is in no active entry of the team.")
            return [
                self._check(
                    CheckStatus.FAIL,
                    "you",
                    f"the account {account.login} is in no active entry of team.people",
                    "Ask the team lead to add it to team.people of harness.yaml through a pull request.",
                )
            ]
        self.person = person
        lines = [
            self._check(CheckStatus.OK, "you", f"account {account.login} is {person.id}, roles {self._roles(person)}")
        ]
        stated = self.settings.read().team.me
        if stated is not None and stated != person.id:
            self.logger.warning("The stated person differs from the person of the account.")
            lines.append(
                self._check(
                    CheckStatus.WARN,
                    "you",
                    f"team.me is {stated}, but the account {account.login} is {person.id}",
                    f"Run: hscaffold whoami --set {person.id}",
                )
            )
        return lines

    async def _person_line(self, index: int, person: TeamPerson, blocked: bool) -> Tuple[DoctorCheck, bool]:
        """Check one person against the host.

        Args:
            index (int): The position of the person in the file.
            person (TeamPerson): The person.
            blocked (bool): Whether the host already failed, so that it is not called again.

        Returns:
            Tuple[DoctorCheck, bool]: The line and whether the host is now blocked.
        """
        if not person.active:
            self.logger.debug("The person %s left the project.", person.id)
            return self._check(CheckStatus.INFO, person.id, f"{person.name}, left the project"), blocked
        base = f"{person.name}, roles {self._roles(person)}, account {person.git_account}"
        if blocked:
            return self._check(CheckStatus.INFO, person.id, f"{base}, account not checked"), True
        try:
            found = await self.adapter.find_account(person.git_account)
        except SEGitHostError as error:
            self.logger.warning("The account of the person %s is not checked: %s.", person.id, type(error).__name__)
            return self._check(CheckStatus.INFO, person.id, f"{base}, account not checked"), True
        if isinstance(found, Degradation):
            self.logger.info("The host cannot look up the account of the person %s.", person.id)
            return self._check(CheckStatus.INFO, person.id, f"{base}, account not checked"), blocked
        where = self._line(("team", "people", index, "git-account"))
        if found is None:
            self.logger.warning("The host does not know the account of the person %s.", person.id)
            detail = f"{base}, unknown to the host ({where})"
            return self._check(CheckStatus.WARN, person.id, detail, self.ACCOUNT_FIX), blocked
        if found.kind == GitAccountKind.AUTOMATION:
            self.logger.warning("The account of the person %s is an automation.", person.id)
            detail = f"{base}, an automation and not a person ({where})"
            return self._check(CheckStatus.WARN, person.id, detail, self.ACCOUNT_FIX), blocked
        self.logger.debug("The account of the person %s is known.", person.id)
        return self._check(CheckStatus.OK, person.id, base), blocked

    async def _people_checks(self) -> List[DoctorCheck]:
        """Check each person, in the order of the file.

        Returns:
            List[DoctorCheck]: One line per person.
        """
        lines: List[DoctorCheck] = []
        blocked = False
        for index, person in enumerate(self.team.people):
            line, blocked = await self._person_line(index, person, blocked)
            lines.append(line)
        self.logger.debug("Checked %d people.", len(lines))
        return lines

    async def _user_checks(self) -> List[DoctorCheck]:
        """Tell who the user of the machine is.

        Returns:
            List[DoctorCheck]: The lines of the user, with the subject ``you``.
        """
        lines: List[DoctorCheck] = []
        try:
            account, person = await self.identity.resolve()
            if self.identity.self_stated():
                return self._stated_line(person)
            if account is None:
                self.logger.info("The host cannot tell the account of the credential.")
                return [self._check(CheckStatus.INFO, "you", "account not read")]
            lines.extend(self._account_line(account, person))
        except SEGitHostError as error:
            self.logger.warning("The account of the credential is not read: %s.", type(error).__name__)
            return [self._check(CheckStatus.INFO, "you", f"account not read: {error.cause}", error.action)]
        except SEPersonalSettingsError as error:
            self.logger.warning("The personal settings cannot be used: %s.", type(error).__name__)
            lines.append(self._check(CheckStatus.WARN, "you", error.cause, error.action))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def record(self) -> bool:
        """Record the resolved person as ``team.me`` when nobody is recorded yet.

        Returns:
            bool: ``True`` when the file was written, ``False`` otherwise, a settings error included.
        """
        if self.person is None:
            self.logger.debug("No person was resolved, so nothing is recorded.")
            return False
        try:
            if self.settings.read().team.me is not None:
                self.logger.debug("The personal settings already name a person.")
                return False
            return self.settings.record_me(self.person.id)
        except SEPersonalSettingsError as error:
            self.logger.warning("The person is not recorded: %s.", type(error).__name__)
            return False

    async def checks(self) -> List[DoctorCheck]:
        """Check the people of the team, their approver roles and the user of the machine.

        Returns:
            List[DoctorCheck]: The lines of the section, people first, then unheld approvers, then the user.

        Notes:
            - Nothing is written, and ``person`` is set when the user is a person of the team.
        """
        self.person = None
        lines = await self._people_checks()
        lines.extend(self._approver_checks())
        lines.extend(await self._user_checks())
        self.logger.info("Checked the team with %d lines.", len(lines))
        return lines
