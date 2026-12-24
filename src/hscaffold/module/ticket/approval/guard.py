from __future__ import annotations

# Standard library imports
import hashlib
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.model.module.ticket.approval.holder.holder import RoleHolders
from hscaffold.model.module.ticket.approval.record.record import ApprovalRecord
from hscaffold.module.ticket.approval.approver.approver import Approver
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent, SEApprovalNotNamed
from hscaffold.module.ticket.approval.file.file import ApprovalFile


class ApprovalGuard:
    """Accept an approval of a plan, a push or a release only from a person named for it (BR-F9-02, BR-F9-03).

    Attributes:
        EVENT (ClassVar[str]): The text of an approval written as an event.
        LINE (ClassVar[str]): The text of an approval written as a line.
        root (Path): The project folder.
        config (HarnessConfig): The configuration of the project.
        console (TerminalConsole): The console, whose probe holds the environment.
        adapter (Optional[GitHostAdapter]): The Git host adapter, built when ``approve`` needs it.
        git (GitProcess): The Git process runner.
        logger (Logger): The logger of the guard.

    Notes:
        - Without a ``team`` section nothing changes from F5: no check and no record.
        - **The refusals name people by id, never a token, an email or a login.**
    """

    EVENT: ClassVar[str] = "{kind} approved by {person} ({role}) at {at}"
    LINE: ClassVar[str] = "{kind} approved by {person} ({role})"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[GitHostAdapter] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the guard.

        Args:
            root (Path): The project folder.
            config (HarnessConfig): The configuration of the project.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            adapter (Optional[GitHostAdapter]): The Git host adapter, built on first need when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.config = config
        self.console = console if console else TerminalConsole()
        self.adapter = adapter
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _host(self) -> GitHostAdapter:
        """Return the Git host adapter, building it on first need.

        Returns:
            GitHostAdapter: The adapter of the person.
        """
        if self.adapter is None:
            self.logger.debug("Building the Git host adapter of the person.")
            self.adapter = AdapterLookup().git_host(self.config, GitCaller.PERSON)
        return self.adapter

    def _team(self) -> Optional[TeamConfig]:
        """Return the team of the project.

        Returns:
            Optional[TeamConfig]: The team, ``None`` without a ``team`` section.
        """
        return self.config.team

    ############################
    # Publicly Exposed Methods #
    ############################

    def active(self) -> bool:
        """Tell whether the project has a team.

        Returns:
            bool: ``True`` when ``config.team`` is not ``None``.
        """
        return self.config.team is not None

    def refuse_agent(self) -> None:
        """Refuse an agent, with or without a team.

        Raises:
            SEApprovalByAgent: When ``HSCAFFOLD_AGENT`` is set and not empty.
        """
        if self.console.probe.environment.get(Approver.AGENT_VARIABLE, ""):
            self.logger.error("An approval is asked by an agent, which is refused.")
            raise SEApprovalByAgent(
                "An approval is the act of a person, never of an agent.",
                "Ask the person to approve it from their own terminal.",
            )

    def roles(self, kind: ApprovalKind) -> List[str]:
        """List the roles that approve a kind.

        Args:
            kind (ApprovalKind): The kind of approval.

        Returns:
            List[str]: The roles of ``team.approvers`` for the kind, empty without a team.
        """
        team = self._team()
        if team is None:
            self.logger.debug("No team, so no role approves a %s.", kind.value)
            return []
        named = [role for step in team.approvers.by_kind() if step.kind == kind.value for role in step.roles]
        self.logger.debug("%d roles approve a %s.", len(named), kind.value)
        return named

    def holders(self, kind: ApprovalKind) -> List[RoleHolders]:
        """List who holds each role that approves a kind.

        Args:
            kind (ApprovalKind): The kind of approval.

        Returns:
            List[RoleHolders]: Each role, in the order of ``roles``, with the ids of the active people who hold it.
        """
        team = self._team()
        people = team.people if team else []
        found = [
            RoleHolders.model_validate(
                {"role": role, "people": [person.id for person in people if person.active and role in person.roles]}
            )
            for role in self.roles(kind)
        ]
        self.logger.debug("Found the holders of %d roles.", len(found))
        return found

    def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]:
        """Find the last record that still covers a subject.

        Args:
            kind (ApprovalKind): The kind of approval.
            subject (str): The subject, such as a ticket ID.
            subject_hash (str): The hash the approval covers.
            folder (Path): The folder of ``approvals.json``.

        Returns:
            Optional[ApprovalRecord]: The last record whose person is active and still holds a role named for the
                kind, ``None`` when none, and always without a team.

        Raises:
            SEApprovalUnreadable: When the file cannot be read.
        """
        team = self._team()
        if team is None:
            return None
        named = self.roles(kind)
        found: Optional[ApprovalRecord] = None
        for record in ApprovalFile(folder).covering(kind, subject, subject_hash):
            person = team.person(record.person)
            if person and person.active and record.role in person.roles and record.role in named:
                found = record
        self.logger.debug("The approval of %s is %s.", subject, "covered" if found else "not covered")
        return found

    def hash_of(self, text: str) -> str:
        """Hash a text.

        Args:
            text (str): The text.

        Returns:
            str: ``sha256:`` followed by the hexadecimal SHA-256 of the UTF-8 text.
        """
        return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()

    def event(self, record: ApprovalRecord) -> str:
        """Write a record as an event.

        Args:
            record (ApprovalRecord): The record.

        Returns:
            str: The event, such as ``Plan approved by ana (lead) at 2026-12-03T10:42:00Z``.
        """
        return self.EVENT.format(
            kind=record.kind.value.capitalize(),
            person=record.person,
            role=record.role,
            at=record.at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

    def line(self, record: ApprovalRecord) -> str:
        """Write a record as a line.

        Args:
            record (ApprovalRecord): The record.

        Returns:
            str: The line, such as ``plan approved by ana (lead)``.
        """
        return self.LINE.format(kind=record.kind.value, person=record.person, role=record.role)

    async def approve(
        self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path
    ) -> Optional[ApprovalRecord]:
        """Record the approval of the person who gives it, when they are named for the kind.

        Args:
            kind (ApprovalKind): The kind of approval.
            subject (str): The subject, such as a ticket ID.
            subject_hash (str): The hash the approval covers.
            folder (Path): The folder of ``approvals.json``.

        Returns:
            Optional[ApprovalRecord]: The record written, ``None`` without a team.

        Raises:
            SEApprovalByAgent: When an agent asks.
            SEApprovalCredentialMissing: When the host credential is missing or refused.
            SEApprovalNotInTeam: When the identity is no active person.
            SEApprovalNotNamed: When the person holds none of the roles that approve the kind.
            SEApprovalUnreadable: When the file cannot be read.
            SEApprovalUnwritable: When the file cannot be written.
        """
        self.refuse_agent()
        team = self._team()
        if team is None:
            self.logger.debug("No team, so no approval is recorded.")
            return None
        approver = Approver(self.root, team, self._host(), self.console.probe.environment, self.git)
        person, account = await approver.find()
        named = self.roles(kind)
        role = next((name for name in named if name in person.roles), None)
        if role is None:
            holders = self.holders(kind)
            who = ", ".join(f"{one} ({held.role})" for held in holders for one in held.people)
            cause = f"{person.id} holds none of the roles that approve a {kind.value}: {', '.join(named)}."
            self.logger.error("%s holds none of the roles that approve a %s.", person.id, kind.value)
            raise SEApprovalNotNamed(cause, f"Ask one of them: {who}.")
        record = ApprovalRecord.model_validate(
            {
                "kind": kind,
                "subject": subject,
                "person": person.id,
                "role": role,
                "at": datetime.now(UTC).replace(microsecond=0),
                "account": account,
                "subject-hash": subject_hash,
            }
        )
        ApprovalFile(folder).append(record)
        self.logger.info("The %s of %s is approved by %s as %s.", kind.value, subject, person.id, role)
        return record
